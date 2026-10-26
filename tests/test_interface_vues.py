"""Schéma « interface » : vues lues par l'interface de consultation, avec le rôle interface_lecture.

Plan : docs/plans/2026-10-27-interface.md. Données entièrement fictives.
"""
import psycopg
import pytest

VUES = ("campagnes", "entreprises", "analyses", "messages", "evenements")


@pytest.fixture
def lecteur(conn):
    """La même connexion, sous le rôle de l'interface : appeler lecteur() après avoir écrit les données."""
    def _lecteur():
        conn.execute("set role interface_lecture")
        return conn
    yield _lecteur
    conn.execute("reset role")


def _prospect_complet(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="brouillon", code_postal="77000", ville="Ville-Fictive",
                               dirigeant_prenom="Prénomfictif", dirigeant_nom="Nomfictif",
                               email="prenom@cabinet.example")
    conn.execute("insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, "
                 "citation_verifiee, confiance) values (%s, 'Texte du site.', true, 'PME', 'piste', 'Texte du site.', "
                 "true, 'haute')", (pid,))
    conn.execute("insert into messages (prospect_id, objet, corps) values (%s, 'objet fictif', 'corps fictif')", (pid,))
    conn.execute("insert into evenements (prospect_id, workflow, niveau, message) values (%s, 'WF-06', 'info', 'x')",
                 (pid,))
    return pid


@pytest.mark.parametrize("vue", VUES)
def test_vues_lisibles_par_le_role(lecteur, vue):
    lecteur().execute(f"select * from interface.{vue} limit 1")


def test_entreprise_avec_analyse_et_message(conn, ajouter_prospects, lecteur):
    pid = _prospect_complet(conn, ajouter_prospects)
    ligne = lecteur().execute(
        "select nom_entreprise, statut, dans_zone, confiance, citation_verifiee, message_decision, email "
        "from interface.entreprises where id = %s", (pid,)).fetchone()
    assert ligne[1:] == ("brouillon", True, "haute", True, "en_attente", "prenom@cabinet.example")


def test_message_avec_cabinet_et_citation(conn, ajouter_prospects, lecteur):
    pid = _prospect_complet(conn, ajouter_prospects)
    ligne = lecteur().execute("select objet, dirigeant_prenom, email, citation, decision from interface.messages "
                            "where prospect_id = %s", (pid,)).fetchone()
    assert ligne == ("objet fictif", "Prénomfictif", "prenom@cabinet.example", "Texte du site.", "en_attente")


def test_evenement_avec_nom_du_cabinet(conn, ajouter_prospects, lecteur):
    pid = _prospect_complet(conn, ajouter_prospects)
    (nom,) = lecteur().execute("select nom_entreprise from interface.evenements where prospect_id = %s",
                             (pid,)).fetchone()
    assert nom.startswith("Cabinet fictif")


def test_hors_zone(conn, ajouter_prospects, lecteur):
    (pid,) = ajouter_prospects(1, code_postal="75011")
    (zone,) = lecteur().execute("select dans_zone from interface.entreprises where id = %s", (pid,)).fetchone()
    assert zone is False


@pytest.mark.parametrize("table", ["prospects", "analyses", "messages", "campagnes", "evenements", "desinscriptions"])
def test_aucun_acces_aux_tables(lecteur, table):
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        lecteur().execute(f"select 1 from public.{table} limit 1")


@pytest.mark.parametrize("requete", [
    "insert into interface.messages (prospect_id, objet, corps) values (gen_random_uuid(), 'a', 'b')",
    "update interface.entreprises set statut = 'valide'",
    "delete from interface.evenements",
])
def test_aucune_ecriture_par_les_vues(lecteur, requete):
    # Refusé faute de droit, ou parce que la vue (jointure) n'accepte aucune écriture.
    with pytest.raises((psycopg.errors.InsufficientPrivilege, psycopg.errors.ObjectNotInPrerequisiteState)):
        lecteur().execute(requete)


@pytest.mark.parametrize("fonction", ["public.reserver_lot('analyse', 10)",
                                      "public.enregistrer_brouillon(gen_random_uuid(), '{}'::jsonb, null)"])
def test_aucune_fonction_d_ecriture(lecteur, fonction):
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        lecteur().execute(f"select {fonction}")


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_schema_fermé_a_l_api_de_supabase(conn, role):
    assert conn.execute("select has_schema_privilege(%s, 'interface', 'usage')", (role,)).fetchone()[0] is False
    for vue in VUES:
        assert conn.execute("select has_table_privilege(%s, %s, 'select')",
                            (role, f"interface.{vue}")).fetchone()[0] is False


def test_role_sans_connexion_par_defaut(conn):
    """Le mot de passe et le droit de connexion sont donnés par Amad, hors du dépôt."""
    (connexion,) = conn.execute("select rolcanlogin from pg_roles where rolname = 'interface_lecture'").fetchone()
    assert connexion is False
