"""WF-07 Validation et WF-07b Validation d'un brouillon : code des nœuds et branchements.

Plan : docs/plans/2026-10-27-wf07-validation.md. Aucun message Telegram envoyé ici ; données fictives.
"""
import json
import re
import shutil
from pathlib import Path

import pytest

from n8n_code import executer_par_item, executer_pour_tous

RACINE = Path(__file__).resolve().parent.parent
WF07 = RACINE / "n8n" / "workflows" / "wf-07-validation.json"
WF07B = RACINE / "n8n" / "workflows" / "wf-07b-validation-brouillon.json"

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node absent")

MESSAGE = {"message_id": "33333333-3333-4333-8333-333333333333",
           "prospect_id": "44444444-4444-4444-8444-444444444444",
           "objet": "outils de facturation de vos clients", "corps": "Bonjour Prénomfictif,\n\nCorps fictif.\n\nPied fictif.",
           "nom_entreprise": "Cabinet Fictif & Associés", "ville": "Ville-Fictive",
           "site_url": "https://www.cabinet-fictif.example", "dirigeant_prenom": "Prénomfictif",
           "dirigeant_nom": "Nomfictif", "citation": "Nous accompagnons les commerçants en ligne."}


def _wf(fichier):
    return json.loads(fichier.read_text(encoding="utf-8"))


def _noeud(fichier, nom):
    return next(n for n in _wf(fichier)["nodes"] if n["name"] == nom)


def _suivants(fichier, nom, sortie=0):
    sorties = _wf(fichier)["connections"].get(nom, {}).get("main", [])
    return [c["node"] for c in sorties[sortie]] if len(sorties) > sortie else []


# --- Préparer le message ---------------------------------------------------------------------------------------

def _preparer(message=MESSAGE):
    return executer_par_item(_noeud(WF07, "Préparer le message")["parameters"]["jsCode"], message)


def test_message_complet():
    sortie = _preparer()
    assert (sortie["message_id"], sortie["prospect_id"]) == (MESSAGE["message_id"], MESSAGE["prospect_id"])
    texte = sortie["texte"]
    for morceau in ("Cabinet Fictif & Associés", "Ville-Fictive", "Prénomfictif Nomfictif",
                    "Nous accompagnons les commerçants en ligne.", "outils de facturation de vos clients",
                    "Corps fictif.", "Pied fictif."):
        assert morceau in texte, morceau
    assert texte.index("Objet") < texte.index("Bonjour")


def test_pas_d_email_dans_le_message():
    texte = _preparer({**MESSAGE, "email": "prenom@cabinet.example"})["texte"]
    assert "@" not in texte


@pytest.mark.parametrize("champ", ["nom_entreprise", "objet", "corps", "citation", "site_url"])
def test_markdown_echappe(champ):
    """Le nœud envoie en Markdown : un _ ou un * isolé ferait échouer l'envoi (« can't parse entities »)."""
    texte = _preparer({**MESSAGE, champ: "a_b *c* `d` [e]"})["texte"]
    assert r"a\_b \*c\* \`d\` \[e]" in texte
    assert not re.search(r"(?<!\\)[_*`\[]", texte)


def test_message_coupe_sous_la_limite_de_telegram():
    sortie = _preparer({**MESSAGE, "corps": "mot_long " * 1000})
    assert len(sortie["texte"]) <= 3800
    assert sortie["texte"].endswith("(texte tronqué)")
    assert not re.search(r"(?<!\\)[_*`\[]", sortie["texte"])


def test_sans_citation_ni_ville():
    texte = _preparer({**MESSAGE, "citation": None, "ville": None})["texte"]
    assert "Citation" not in texte and "None" not in texte and "null" not in texte


# --- Lire la décision ------------------------------------------------------------------------------------------

DEMANDE = {"message_id": MESSAGE["message_id"], "prospect_id": MESSAGE["prospect_id"], "texte": "…"}


def _lire(reponse):
    return executer_par_item(_noeud(WF07B, "Lire la décision")["parameters"]["jsCode"], reponse,
                             {"Demande de validation": DEMANDE})


@pytest.mark.parametrize("reponse, decision", [
    ({"data": {"approved": True, "responder": {"id": "1"}}}, "valide"),
    ({"data": {"approved": False}}, "rejete"),
    (DEMANDE, "expire"),  # délai dépassé : n8n reprend avec l'élément d'entrée
    ({}, "expire"),
])
def test_decision(reponse, decision):
    sortie = _lire(reponse)
    assert sortie == {"message_id": MESSAGE["message_id"], "decision": decision, "detail": ""}


def test_echec_d_envoi():
    sortie = _lire({"error": "Bad Request: can't parse entities (fictif)"})
    assert sortie["decision"] == "echec"
    assert sortie["detail"].startswith("Telegram : Bad Request")
    assert len(_lire({"error": "x" * 2000})["detail"]) <= 500


def test_lecture_par_le_premier_element():
    """Après la reprise d'une attente, on relit la demande par .first() : un seul brouillon par exécution."""
    assert "$('Demande de validation').first()" in _noeud(WF07B, "Lire la décision")["parameters"]["jsCode"]


# --- WF-07 : branchements et réglages --------------------------------------------------------------------------

def test_chaine_wf07():
    chaine = ["Appel par l'orchestrateur", "Réserver les brouillons", "Préparer le message",
              "Demander la validation (WF-07b)", "Bilan du lot", "Journaliser le bilan"]
    for a, b in zip(chaine, chaine[1:]):
        assert _suivants(WF07, a) == [b], a


def test_declenchement_planifie():
    """Lancé par n8n lui-même : la ligne de commande s'arrête avant la fin des sous-workflows lancés sans attente
    (constaté le 27/10 : l'exécution de WF-07b restait « running »)."""
    n = _noeud(WF07, "Toutes les heures en semaine")
    assert n["type"] == "n8n-nodes-base.scheduleTrigger"
    assert n["parameters"]["rule"]["interval"] == [{"field": "cronExpression", "expression": "0 9-19 * * 1-5"}]
    assert _suivants(WF07, "Toutes les heures en semaine") == ["Réserver les brouillons"]


def test_reservation_parametree():
    p = _noeud(WF07, "Réserver les brouillons")["parameters"]
    assert "reserver_validation($1)" in p["query"]
    assert "lot" in p["options"]["queryReplacement"] and "10" in p["options"]["queryReplacement"]


def test_appel_du_sous_workflow_sans_attendre():
    n = _noeud(WF07, "Demander la validation (WF-07b)")
    assert n["type"] == "n8n-nodes-base.executeWorkflow"
    p = n["parameters"]
    assert p["workflowId"]["value"] == "WF-07b Validation d'un brouillon"
    assert p["mode"] == "each"
    assert p["options"]["waitForSubWorkflow"] is False
    valeurs = p["workflowInputs"]["value"]
    assert valeurs == {"message_id": "={{ $json.message_id }}", "prospect_id": "={{ $json.prospect_id }}",
                       "texte": "={{ $json.texte }}"}


def test_bilan():
    sortie = executer_pour_tous(_noeud(WF07, "Bilan du lot")["parameters"]["jsCode"], [{}, {}, {}])
    assert sortie == [{"proposes": 3}]
    q = _noeud(WF07, "Journaliser le bilan")["parameters"]["query"]
    assert "'WF-07'" in q and "insert into evenements" in q


# --- WF-07b : branchements et réglages -------------------------------------------------------------------------

def test_chaine_wf07b():
    chaine = ["Demande de validation", "Envoyer et attendre (Telegram)", "Lire la décision", "Enregistrer la décision"]
    for a, b in zip(chaine, chaine[1:]):
        assert _suivants(WF07B, a) == [b], a


def test_entrees_wf07b():
    (declencheur,) = [n for n in _wf(WF07B)["nodes"] if n["type"] == "n8n-nodes-base.executeWorkflowTrigger"]
    assert [v["name"] for v in declencheur["parameters"]["workflowInputs"]["values"]] == ["message_id", "prospect_id",
                                                                                           "texte"]


def test_noeud_telegram():
    n = _noeud(WF07B, "Envoyer et attendre (Telegram)")
    assert n["type"] == "n8n-nodes-base.telegram" and n["typeVersion"] == 1.2
    assert n["credentials"]["telegramApi"]["name"] == "Telegram"
    assert n["onError"] == "continueRegularOutput"
    p = n["parameters"]
    assert p["operation"] == "sendAndWait"
    assert p["chatId"] == "={{ $env.TELEGRAM_CHAT_ID }}"
    assert p["message"] == "={{ $json.texte }}"
    assert p["approvalOptions"]["values"] == {"approvalType": "double", "approveLabel": "Valider",
                                              "disapproveLabel": "Rejeter"}
    assert p["chatApproval"] is True and p["approverIds"] == "={{ $env.TELEGRAM_CHAT_ID }}"
    assert p["options"]["appendAttribution"] is False
    assert p["options"]["limitWaitTime"]["values"] == {"limitType": "afterTimeInterval", "resumeAmount": 48,
                                                       "resumeUnit": "hours"}


def test_enregistrement_de_la_decision():
    p = _noeud(WF07B, "Enregistrer la décision")["parameters"]
    assert "enregistrer_decision($1::uuid, $2, nullif($3, ''))" in p["query"]
    for champ in ("message_id", "decision", "detail"):
        assert f"$json.{champ}" in p["options"]["queryReplacement"]


@pytest.mark.parametrize("fichier", [WF07, WF07B], ids=["wf07", "wf07b"])
def test_aucun_envoi_d_email(fichier):
    types = {n["type"] for n in _wf(fichier)["nodes"]}
    assert not {"n8n-nodes-base.emailSend", "n8n-nodes-base.gmail"} & types


def test_en_tete_trop_long_reste_sous_la_limite():
    """Relecture du 27/10 : une citation ou un nom démesuré ne doit pas faire dépasser la limite de Telegram."""
    sortie = _preparer({**MESSAGE, "citation": "c" * 5000, "nom_entreprise": "n" * 1000})
    assert len(sortie["texte"]) <= 3800


def test_coupe_sans_demi_emoji():
    sortie = _preparer({**MESSAGE, "corps": "🙂" * 3000})
    assert len(sortie["texte"]) <= 3800
    sortie["texte"].encode("utf-8")  # un demi-caractère lèverait UnicodeEncodeError
