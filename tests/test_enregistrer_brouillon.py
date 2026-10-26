"""Spécification de enregistrer_brouillon, appelée par WF-06 (cahier des charges, section 4, « WF-06 »).

Plan : docs/plans/2026-10-27-wf06-redaction.md. Données entièrement fictives.
"""
import json

import psycopg
import pytest

MESSAGE = {
    "objet": "outils de facturation de vos clients",
    "corps": "Bonjour Prénomfictif,\n\nCorps fictif de l'email.\n\nPied fictif.",
    "modele": "claude-sonnet-5-5",
    "prompt_version": "redaction_v1",
    "tokens_entree": 900,
    "tokens_sortie": 700,
    "controles_rates": [],
}


def _analyse(ajouter_prospects, statut="analyse"):
    (pid,) = ajouter_prospects(1, statut=statut)
    return pid


def _enregistrer(conn, pid, message=MESSAGE, raison=None):
    return conn.execute("select enregistrer_brouillon(%s, %s::jsonb, %s)",
                        (pid, json.dumps(message), raison)).fetchone()[0]


def _prospect(conn, pid):
    return conn.execute("select statut, raison_ecart, verrou_at from prospects where id = %s", (pid,)).fetchone()


def _message(conn, pid):
    return conn.execute("select objet, corps, prompt_version, decision, notifie_at from messages where prospect_id = %s",
                        (pid,)).fetchone()


def test_colonnes_de_l_expediteur(conn, campagne):
    conn.execute("update campagnes set expediteur_prenom = 'Prénomexp', expediteur_nom = 'Nomexp', "
                 "expediteur_site = 'https://expediteur.test' where id = %s", (campagne,))


def test_brouillon(conn, ajouter_prospects):
    pid = _analyse(ajouter_prospects)
    conn.execute("select reserver_lot('analyse', 10)")
    assert _enregistrer(conn, pid) == "brouillon"
    assert _prospect(conn, pid) == ("brouillon", None, None)
    assert _message(conn, pid) == (MESSAGE["objet"], MESSAGE["corps"], "redaction_v1", "en_attente", None)


def test_brouillon_remplace_un_ancien_message(conn, ajouter_prospects):
    """Prospect remis en « analyse » à la main : le nouveau brouillon remplace l'ancien, à revalider."""
    pid = _analyse(ajouter_prospects)
    conn.execute("insert into messages (prospect_id, objet, corps, decision, notifie_at) "
                 "values (%s, 'ancien objet', 'ancien corps', 'rejete', now())", (pid,))
    assert _enregistrer(conn, pid) == "brouillon"
    assert _message(conn, pid) == (MESSAGE["objet"], MESSAGE["corps"], "redaction_v1", "en_attente", None)
    assert conn.execute("select count(*) from messages where prospect_id = %s", (pid,)).fetchone()[0] == 1


def test_controle_redaction(conn, ajouter_prospects):
    pid = _analyse(ajouter_prospects)
    rates = ["corps de 120 mots (60 à 90 attendus)", "point d'exclamation"]
    assert _enregistrer(conn, pid, {**MESSAGE, "controles_rates": rates}, "controle_redaction") == "ecarte"
    assert _prospect(conn, pid) == ("ecarte", "controle_redaction", None)
    assert _message(conn, pid) is None
    (detail,) = conn.execute("select detail from evenements where prospect_id = %s and workflow = 'WF-06'",
                             (pid,)).fetchone()
    assert detail["controles_rates"] == rates
    assert "corps" not in detail and "objet" not in detail


@pytest.mark.parametrize("changement", [{"objet": ""}, {"objet": None}, {"corps": "  "}, {"corps": None}])
def test_brouillon_vide_refuse(conn, ajouter_prospects, changement):
    pid = _analyse(ajouter_prospects)
    with pytest.raises(psycopg.errors.RaiseException):
        _enregistrer(conn, pid, {**MESSAGE, **changement})
    assert _prospect(conn, pid)[0] == "analyse"


@pytest.mark.parametrize("raison", ["hors_cible", "citation_non_verifiee", "rejete_humain", "erreur_technique"])
def test_raison_hors_de_wf06_refusee(conn, ajouter_prospects, raison):
    pid = _analyse(ajouter_prospects)
    with pytest.raises(psycopg.errors.RaiseException):
        _enregistrer(conn, pid, MESSAGE, raison)


@pytest.mark.parametrize("statut", ["scrape", "brouillon", "valide", "desinscrit", "ecarte"])
def test_seul_un_prospect_analyse_est_modifie(conn, ajouter_prospects, statut):
    pid = _analyse(ajouter_prospects, statut=statut)
    assert _enregistrer(conn, pid) is None
    assert _prospect(conn, pid)[0] == statut
    assert _message(conn, pid) is None


def test_derniere_erreur_effacee(conn, ajouter_prospects):
    pid = _analyse(ajouter_prospects)
    conn.execute("select echec_prospect(%s, 'WF-06', 'Claude 529')", (pid,))
    _enregistrer(conn, pid)
    assert conn.execute("select derniere_erreur from prospects where id = %s", (pid,)).fetchone()[0] is None


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_non_executable_par_l_api(conn, role):
    assert conn.execute(
        "select has_function_privilege(%s, 'enregistrer_brouillon(uuid, jsonb, text)', 'execute')",
        (role,)).fetchone()[0] is False
