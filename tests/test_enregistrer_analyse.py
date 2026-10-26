"""Spécification de enregistrer_analyse, appelée par WF-05 (cahier des charges, section 4, « WF-05 »).

Plan : docs/plans/2026-10-26-wf05-analyse.md. Données entièrement fictives.
"""
import json

import psycopg
import pytest

MARKDOWN = "--- PAGE : https://cabinet.test/ ---\n# Cabinet fictif\n\nNous accompagnons les commerçants et les PME."

ANALYSE = {
    "pertinent": True,
    "raison_non_pertinent": None,
    "activite": "Cabinet qui accompagne commerçants et PME.",
    "opportunite": "Des commerçants facturent depuis leur caisse.",
    "citation": "Nous accompagnons les commerçants et les PME.",
    "citation_verifiee": True,
    "confiance": "haute",
    "modele": "claude-haiku-5-5",
    "prompt_version": "analyse_v1",
    "tokens_entree": 5200,
    "tokens_sortie": 640,
}


def _scrape(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="scrape")
    conn.execute("insert into analyses (prospect_id, markdown_source) values (%s, %s)", (pid, MARKDOWN))
    return pid


def _enregistrer(conn, pid, analyse=ANALYSE, raison=None):
    return conn.execute("select enregistrer_analyse(%s, %s::jsonb, %s)",
                        (pid, json.dumps(analyse), raison)).fetchone()[0]


def _prospect(conn, pid):
    return conn.execute("select statut, raison_ecart, verrou_at from prospects where id = %s", (pid,)).fetchone()


def _analyse(conn, pid):
    return conn.execute(
        "select pertinent, activite, opportunite, citation, citation_verifiee, confiance, modele, prompt_version, "
        "tokens_entree, tokens_sortie, markdown_source from analyses where prospect_id = %s", (pid,)).fetchone()


def test_analyse(conn, ajouter_prospects):
    pid = _scrape(conn, ajouter_prospects)
    conn.execute("select reserver_lot('scrape', 10)")
    assert _enregistrer(conn, pid) == "analyse"
    assert _prospect(conn, pid) == ("analyse", None, None)
    assert _analyse(conn, pid) == (True, ANALYSE["activite"], ANALYSE["opportunite"], ANALYSE["citation"], True,
                                   "haute", "claude-haiku-5-5", "analyse_v1", 5200, 640, MARKDOWN)


@pytest.mark.parametrize("raison, changement", [
    ("hors_cible", {"pertinent": False, "raison_non_pertinent": "Clientèle de particuliers"}),
    ("hors_cible", {"confiance": "basse"}),
    ("citation_non_verifiee", {"citation_verifiee": False}),
])
def test_ecarte_en_gardant_l_analyse(conn, ajouter_prospects, raison, changement):
    """L'analyse d'un cabinet écarté est gardée : elle sert au jeu de test des prompts (cahier, section 5)."""
    pid = _scrape(conn, ajouter_prospects)
    assert _enregistrer(conn, pid, {**ANALYSE, **changement}, raison) == "ecarte"
    assert _prospect(conn, pid)[:2] == ("ecarte", raison)
    ligne = _analyse(conn, pid)
    assert ligne[6:10] == ("claude-haiku-5-5", "analyse_v1", 5200, 640)
    assert ligne[10] == MARKDOWN


@pytest.mark.parametrize("changement", [
    {"pertinent": False},
    {"confiance": "basse"},
    {"citation_verifiee": False},
    {"citation": ""},
    {"citation": None},
    {"activite": "  "},
])
def test_statut_analyse_seulement_si_pertinent_et_cite(conn, ajouter_prospects, changement):
    """Défense en profondeur : le workflow ne doit jamais demander « analyse » pour ces cas."""
    pid = _scrape(conn, ajouter_prospects)
    with pytest.raises(psycopg.errors.RaiseException):
        _enregistrer(conn, pid, {**ANALYSE, **changement})
    assert _prospect(conn, pid)[0] == "scrape"


@pytest.mark.parametrize("raison", ["erreur_technique", "contenu_insuffisant", "rebond"])
def test_raison_hors_de_wf05_refusee(conn, ajouter_prospects, raison):
    pid = _scrape(conn, ajouter_prospects)
    with pytest.raises(psycopg.errors.RaiseException):
        _enregistrer(conn, pid, ANALYSE, raison)


def test_confiance_hors_liste_refusee(conn, ajouter_prospects):
    pid = _scrape(conn, ajouter_prospects)
    with pytest.raises(psycopg.errors.RaiseException):
        _enregistrer(conn, pid, {**ANALYSE, "confiance": "certaine"}, "hors_cible")


@pytest.mark.parametrize("statut", ["email_ok", "analyse", "desinscrit", "ecarte"])
def test_seul_un_prospect_scrape_est_modifie(conn, ajouter_prospects, statut):
    (pid,) = ajouter_prospects(1, statut=statut)
    conn.execute("insert into analyses (prospect_id, markdown_source) values (%s, %s)", (pid, MARKDOWN))
    assert _enregistrer(conn, pid) is None
    assert _prospect(conn, pid)[0] == statut
    assert _analyse(conn, pid)[0] is None


def test_derniere_erreur_effacee(conn, ajouter_prospects):
    pid = _scrape(conn, ajouter_prospects)
    conn.execute("select echec_prospect(%s, 'WF-05', 'Claude 529')", (pid,))
    _enregistrer(conn, pid)
    assert conn.execute("select derniere_erreur from prospects where id = %s", (pid,)).fetchone()[0] is None


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_non_executable_par_l_api(conn, role):
    assert conn.execute(
        "select has_function_privilege(%s, 'enregistrer_analyse(uuid, jsonb, text)', 'execute')",
        (role,)).fetchone()[0] is False
