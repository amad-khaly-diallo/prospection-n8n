"""Spécification de remettre_en_redaction : régénérer les brouillons d'une ancienne consigne (ajout du 06/11).

Lancée à la main après un changement de prompt (redaction_v2 : pied de mail RGPD corrigé). Seuls les brouillons
encore sans décision et sans message Telegram en cours d'attente repartent en « analyse » pour WF-06.
Données entièrement fictives.
"""
import psycopg
import pytest


def _brouillon(conn, ajouter_prospects, version="redaction_v1", decision="en_attente", notifie="null",
               statut="brouillon"):
    (pid,) = ajouter_prospects(1, statut=statut)
    conn.execute(f"insert into messages (prospect_id, objet, corps, prompt_version, decision, notifie_at) "
                 f"values (%s, 'objet fictif', 'Corps fictif.', %s, %s, {notifie})", (pid, version, decision))
    return pid


def _remettre(conn, version="redaction_v2"):
    return conn.execute("select remettre_en_redaction(%s)", (version,)).fetchone()[0]


def _statut(conn, pid):
    return conn.execute("select statut from prospects where id = %s", (pid,)).fetchone()[0]


def test_brouillon_ancien_remis_en_analyse(conn, ajouter_prospects):
    pid = _brouillon(conn, ajouter_prospects)
    assert _remettre(conn) == 1
    assert _statut(conn, pid) == "analyse"
    assert conn.execute("select notifie_at from messages where prospect_id = %s", (pid,)).fetchone()[0] is None


def test_attente_expiree_remise_aussi(conn, ajouter_prospects):
    pid = _brouillon(conn, ajouter_prospects, notifie="now() - interval '9 days'")
    assert _remettre(conn) == 1
    assert _statut(conn, pid) == "analyse"


def test_message_telegram_en_cours_garde(conn, ajouter_prospects):
    """Proposé il y a moins de 50 heures : Amad peut encore cliquer, on n'y touche pas."""
    pid = _brouillon(conn, ajouter_prospects, notifie="now() - interval '2 hours'")
    assert _remettre(conn) == 0
    assert _statut(conn, pid) == "brouillon"


def test_brouillon_deja_a_la_bonne_version_garde(conn, ajouter_prospects):
    pid = _brouillon(conn, ajouter_prospects, version="redaction_v2")
    assert _remettre(conn) == 0
    assert _statut(conn, pid) == "brouillon"


@pytest.mark.parametrize("decision,statut", [("valide", "valide"), ("rejete", "ecarte")])
def test_decision_prise_jamais_touchee(conn, ajouter_prospects, decision, statut):
    pid = _brouillon(conn, ajouter_prospects, decision=decision, statut=statut)
    assert _remettre(conn) == 0
    assert _statut(conn, pid) == statut


def test_evenement_par_prospect_sans_texte(conn, ajouter_prospects):
    pid = _brouillon(conn, ajouter_prospects)
    _remettre(conn)
    (message, detail) = conn.execute("select message, detail::text from evenements where prospect_id = %s "
                                     "and workflow = 'WF-06'", (pid,)).fetchone()
    assert message == "brouillon remis en rédaction"
    assert "redaction_v1" in detail and "Corps fictif" not in detail


def test_version_obligatoire(conn):
    with pytest.raises(psycopg.errors.RaiseException):
        _remettre(conn, None)


def test_non_executable_par_l_api(conn):
    for role in ("anon", "authenticated"):
        assert conn.execute("select has_function_privilege(%s, 'remettre_en_redaction(text)', 'execute')",
                            (role,)).fetchone()[0] is False
