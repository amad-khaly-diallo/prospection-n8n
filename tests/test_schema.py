"""Spécification de supabase/schema.sql (cahier des charges, section 3, et recette, section 9)."""
import threading

import psycopg
import pytest

TABLES = ("campagnes", "prospects", "analyses", "messages", "desinscriptions", "evenements")
VUES = ("v_entonnoir", "v_ecarts")
RAISONS_ECART = (
    "sans_site", "siren_introuvable", "entreprise_fermee", "dirigeant_personne_morale", "email_introuvable",
    "email_non_nominatif", "deja_desinscrit", "site_inaccessible", "contenu_insuffisant", "hors_cible",
    "citation_non_verifiee", "controle_redaction", "rejete_humain", "rebond", "erreur_technique",
    "doublon_siren",  # ajout du 21/10 : une entreprise jamais contactée deux fois
    "hors_zone",  # ajout du 26/10 : code postal hors 77, 93 et 94, écarté par WF-01
)


# --- Structure -------------------------------------------------------------------------------------------------

def test_les_six_tables_existent(conn):
    trouvees = {r[0] for r in conn.execute(
        "select table_name from information_schema.tables where table_schema = 'public' and table_type = 'BASE TABLE'"
    )}
    assert trouvees == set(TABLES)


def test_le_schema_peut_etre_rejoue(conn):
    """Appliquer deux fois le schéma ne doit pas casser : utile pour le relancer dans l'éditeur SQL de Supabase."""
    from conftest import SCHEMA
    conn.execute(SCHEMA.read_text(encoding="utf-8"))


def test_statut_inconnu_refuse(ajouter_prospects):
    with pytest.raises(psycopg.errors.CheckViolation):
        ajouter_prospects(1, statut="perdu")


def test_raison_ecart_hors_liste_refusee(ajouter_prospects):
    with pytest.raises(psycopg.errors.CheckViolation):
        ajouter_prospects(1, statut="ecarte", raison_ecart="autre")


@pytest.mark.parametrize("raison", RAISONS_ECART)
def test_raisons_ecart_de_la_liste_acceptees(ajouter_prospects, raison):
    ajouter_prospects(1, statut="ecarte", raison_ecart=raison)


def test_domaine_unique(conn, ajouter_prospects, campagne):
    """Recette : relancer WF-01 deux fois ne crée aucun doublon (insert ... on conflict do nothing)."""
    ajouter_prospects(1)
    domaine = conn.execute("select domaine from prospects").fetchone()[0]
    conn.execute(
        "insert into prospects (campagne_id, nom_entreprise, domaine, site_url) values (%s, 'x', %s, 'https://x') "
        "on conflict do nothing", (campagne, domaine))
    assert conn.execute("select count(*) from prospects").fetchone()[0] == 1


def test_place_id_unique(conn, ajouter_prospects):
    ajouter_prospects(1, place_id="ChIJ-fictif")
    with pytest.raises(psycopg.errors.UniqueViolation):
        ajouter_prospects(1, place_id="ChIJ-fictif")


def test_updated_at_mis_a_jour(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1)
    conn.execute("update prospects set updated_at = now() - interval '1 day' where id = %s", (pid,))
    conn.execute("update prospects set ville = 'Meaux' where id = %s", (pid,))
    ecart = conn.execute("select now() - updated_at from prospects where id = %s", (pid,)).fetchone()[0]
    assert ecart.total_seconds() < 60


def test_quota_jour_par_defaut_5(conn, campagne):
    """Palier 2 : 5 envois par jour la première semaine (cahier, sections 6 et 8)."""
    assert conn.execute("select quota_jour from campagnes where id = %s", (campagne,)).fetchone()[0] == 5


# --- reserver_lot ----------------------------------------------------------------------------------------------

def _reserver(conn, statut="nouveau", taille=10):
    return [r[0] for r in conn.execute("select id from reserver_lot(%s, %s)", (statut, taille))]


def test_reserver_lot_prend_les_plus_anciens_du_statut(conn, ajouter_prospects):
    anciens = ajouter_prospects(3)
    ajouter_prospects(2, statut="identifie")
    # update ... returning ne garantit pas l'ordre des lignes rendues : on compare des ensembles
    assert set(_reserver(conn, taille=2)) == set(anciens[:2])


def test_reserver_lot_pose_le_verrou(conn, ajouter_prospects):
    ajouter_prospects(2)
    _reserver(conn)
    assert conn.execute("select count(*) from prospects where verrou_at is null").fetchone()[0] == 0


def test_reserver_lot_ignore_les_lignes_verrouillees(conn, ajouter_prospects):
    ajouter_prospects(4)
    premier = _reserver(conn, taille=2)
    second = _reserver(conn, taille=10)
    assert len(second) == 2 and not set(premier) & set(second)


def test_reserver_lot_reprend_un_verrou_de_plus_de_30_minutes(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1)
    conn.execute("update prospects set verrou_at = now() - interval '31 minutes' where id = %s", (pid,))
    assert _reserver(conn) == [pid]


def test_reserver_lot_ignore_apres_trois_tentatives(conn, ajouter_prospects):
    ajouter_prospects(1, tentatives=3)
    assert _reserver(conn) == []


def test_deux_executions_simultanees_ne_partagent_aucun_prospect(base, ajouter_prospects):
    """Recette : deux exécutions de WF-02 en même temps, aucun prospect traité deux fois."""
    ajouter_prospects(20)
    resultats, erreurs = [], []
    depart = threading.Barrier(2)

    def executer():
        try:
            with psycopg.connect(base) as c:  # transaction ouverte : les verrous de ligne tiennent jusqu'au commit
                depart.wait()
                resultats.append(_reserver(c, taille=15))
        except Exception as exc:  # remonté au fil principal
            erreurs.append(exc)

    fils = [threading.Thread(target=executer) for _ in range(2)]
    for f in fils:
        f.start()
    for f in fils:
        f.join()
    assert not erreurs
    a, b = resultats
    assert not set(a) & set(b)
    assert len(a) + len(b) == 20


def test_transaction_ouverte_saute_les_lignes_prises(base, ajouter_prospects):
    """for update skip locked : une exécution ne bloque pas l'autre pendant qu'elle travaille."""
    ajouter_prospects(4)
    with psycopg.connect(base) as c1, psycopg.connect(base) as c2:
        pris = _reserver(c1, taille=2)  # c1 garde sa transaction ouverte
        c2.execute("set lock_timeout = '2s'")
        autres = _reserver(c2, taille=10)
        assert len(autres) == 2 and not set(pris) & set(autres)


# --- Droits : rien n'est exposé à l'API publique de Supabase ---------------------------------------------------

def test_rls_active_sur_toutes_les_tables(conn):
    sans_rls = [r[0] for r in conn.execute(
        "select relname from pg_class where relnamespace = 'public'::regnamespace and relkind = 'r' "
        "and not relrowsecurity")]
    assert sans_rls == []


def test_aucune_politique_rls(conn):
    assert conn.execute("select count(*) from pg_policies where schemaname = 'public'").fetchone()[0] == 0


@pytest.mark.parametrize("role", ["anon", "authenticated"])
@pytest.mark.parametrize("vue", VUES)
def test_vues_illisibles_par_l_api(conn, ajouter_prospects, role, vue):
    """Une vue créée par postgres contourne le RLS : sans précaution, anon lirait l'entonnoir."""
    ajouter_prospects(1)
    conn.execute(f"set role {role}")
    try:
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute(f"select * from {vue}").fetchall()
    finally:
        conn.execute("reset role")


@pytest.mark.parametrize("role", ["anon", "authenticated"])
@pytest.mark.parametrize("fonction", ["reserver_lot(text, int)", "maj_updated_at()"])
def test_fonctions_non_executables_par_l_api(conn, role, fonction):
    assert conn.execute("select has_function_privilege(%s, %s, 'execute')", (role, fonction)).fetchone()[0] is False


@pytest.mark.parametrize("vue", VUES)
def test_vues_en_security_invoker(conn, vue):
    options = conn.execute("select reloptions from pg_class where relname = %s", (vue,)).fetchone()[0] or []
    assert "security_invoker=true" in options


def test_vues_comptent_les_statuts(conn, ajouter_prospects):
    ajouter_prospects(2)
    ajouter_prospects(1, statut="ecarte", raison_ecart="sans_site")
    assert dict(conn.execute("select statut, nb from v_entonnoir").fetchall()) == {"nouveau": 2, "ecarte": 1}
    assert dict(conn.execute("select raison_ecart, nb from v_ecarts").fetchall()) == {"sans_site": 1}


def test_campagne_initiale_rejouable(conn):
    from conftest import RACINE
    sql = (RACINE / "supabase" / "campagne-initiale.sql").read_text(encoding="utf-8")
    conn.execute(sql)
    conn.execute(sql)
    assert conn.execute("select count(*), min(quota_jour), bool_and(active), min(requete_maps) from campagnes"
                        ).fetchone() == (1, 5, True, "expert-comptable")


def test_contrainte_raison_ecart_mise_a_jour_sur_une_base_existante(base):
    """Supabase a déjà la table : rejouer schema.sql doit remplacer la contrainte, pas l'ignorer."""
    import psycopg
    from conftest import SCHEMA
    with psycopg.connect(base, autocommit=True) as c:
        c.execute("alter table prospects drop constraint prospects_raison_ecart_check")
        c.execute("alter table prospects add constraint prospects_raison_ecart_check check (raison_ecart in ('sans_site'))")
        c.execute(SCHEMA.read_text(encoding="utf-8"))
        definition = c.execute("select pg_get_constraintdef(oid) from pg_constraint "
                               "where conname = 'prospects_raison_ecart_check'").fetchone()[0]
    assert "doublon_siren" in definition and "hors_zone" in definition
