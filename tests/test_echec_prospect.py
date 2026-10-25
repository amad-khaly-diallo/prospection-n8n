"""Spécification de echec_prospect, appelée par WF-98 (cahier des charges, section 4, « WF-98 Échec prospect »)."""
import pytest


def _echouer(conn, pid, workflow="WF-02", message="HTTP 500"):
    return conn.execute("select statut, tentatives from echec_prospect(%s, %s, %s)", (pid, workflow, message)).fetchone()


def _prospect(conn, pid):
    return conn.execute(
        "select statut, raison_ecart, tentatives, derniere_erreur, verrou_at from prospects where id = %s", (pid,)
    ).fetchone()


def test_premier_echec_incremente_et_libere_le_verrou(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1)
    conn.execute("select reserver_lot('nouveau', 10)")
    assert _echouer(conn, pid, message="Firecrawl : 401") == ("nouveau", 1)
    statut, raison, tentatives, erreur, verrou = _prospect(conn, pid)
    assert (statut, raison, tentatives, erreur, verrou) == ("nouveau", None, 1, "Firecrawl : 401", None)


def _reservables(conn):
    return [r[0] for r in conn.execute("select id from reserver_lot('nouveau', 10)")]


# Règle changée le 21/10 : un essai réel a montré qu'un site en maintenance épuisait ses 3 tentatives en quelques
# minutes. Après n échecs, le prospect attend n heures avant d'être de nouveau réservé.
def test_ligne_pas_reprise_tout_de_suite_apres_un_echec(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1)
    conn.execute("select reserver_lot('nouveau', 10)")
    _echouer(conn, pid)
    assert _reservables(conn) == []


@pytest.mark.parametrize("tentatives, attente_minutes, reservable", [
    (1, 59, False), (1, 61, True), (2, 119, False), (2, 121, True),
])
def test_attente_proportionnelle_aux_echecs(conn, ajouter_prospects, tentatives, attente_minutes, reservable):
    (pid,) = ajouter_prospects(1, tentatives=tentatives)
    conn.execute("update prospects set echec_at = now() - make_interval(mins => %s) where id = %s",
                 (attente_minutes, pid))
    assert (_reservables(conn) == [pid]) is reservable


def test_echec_date(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1)
    _echouer(conn, pid)
    assert conn.execute("select now() - echec_at < interval '1 minute' from prospects where id = %s",
                        (pid,)).fetchone()[0]


def test_troisieme_echec_ecarte_en_erreur_technique(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="identifie")
    _echouer(conn, pid)
    _echouer(conn, pid)
    assert _echouer(conn, pid) == ("ecarte", 3)
    assert _prospect(conn, pid)[:3] == ("ecarte", "erreur_technique", 3)


def test_chaque_echec_journalise_un_evenement_erreur(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1)
    _echouer(conn, pid, workflow="WF-04", message="délai dépassé")
    _echouer(conn, pid, workflow="WF-04", message="délai dépassé")
    lignes = conn.execute(
        "select prospect_id, workflow, niveau, message, detail->>'tentatives' from evenements order by id").fetchall()
    assert lignes == [(pid, "WF-04", "erreur", "délai dépassé", "1"), (pid, "WF-04", "erreur", "délai dépassé", "2")]


def test_mise_a_l_ecart_journalisee_en_alerte(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1)
    for _ in range(3):
        _echouer(conn, pid)
    assert conn.execute("select count(*) from evenements where niveau = 'alerte'").fetchone()[0] == 1


def test_prospect_deja_ecarte_ou_final_inchange(conn, ajouter_prospects):
    """Un échec tardif ne doit pas réécrire un prospect sorti du flux (désinscrit, répondu, écarté)."""
    (pid,) = ajouter_prospects(1, statut="desinscrit")
    assert _echouer(conn, pid) is None
    assert _prospect(conn, pid)[:3] == ("desinscrit", None, 0)


def test_prospect_inconnu_journalise_sans_erreur(conn):
    """L'identifiant peut manquer ou être faux si l'erreur survient avant la lecture du prospect."""
    assert _echouer(conn, "00000000-0000-0000-0000-000000000000") is None
    assert conn.execute("select count(*) from evenements where niveau = 'erreur'").fetchone()[0] == 1


def test_message_tres_long_tronque(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1)
    _echouer(conn, pid, message="x" * 10_000)
    assert len(_prospect(conn, pid)[3]) == 2000


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_non_executable_par_l_api(conn, role):
    assert conn.execute(
        "select has_function_privilege(%s, 'echec_prospect(uuid, text, text)', 'execute')", (role,)
    ).fetchone()[0] is False
