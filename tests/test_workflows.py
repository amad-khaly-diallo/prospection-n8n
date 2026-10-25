"""Contrôles des workflows exportés dans n8n/workflows (cahier des charges, sections 4 et 7)."""
import json
import re
from pathlib import Path

import pytest

DOSSIER = Path(__file__).resolve().parent.parent / "n8n" / "workflows"
FICHIERS = sorted(DOSSIER.glob("*.json"))


def _charger(nom):
    return json.loads((DOSSIER / nom).read_text(encoding="utf-8"))


def _noeuds(wf, type_):
    return [n for n in wf["nodes"] if n["type"] == type_]


def _cibles(wf, source):
    return {c["node"] for sortie in wf["connections"].get(source, {}).get("main", []) for c in sortie}


# --- Règles communes à tous les workflows ----------------------------------------------------------------------

def test_des_workflows_existent():
    noms = {f.name for f in FICHIERS}
    assert {"wf-01-sourcing.json", "wf-02-identification.json", "wf-98-echec-prospect.json", "wf-99-erreurs.json"} <= noms


@pytest.mark.parametrize("fichier", FICHIERS, ids=lambda f: f.name)
def test_structure_n8n(fichier):
    wf = json.loads(fichier.read_text(encoding="utf-8"))
    assert wf["name"] and wf["nodes"]
    noms = [n["name"] for n in wf["nodes"]]
    assert len(noms) == len(set(noms)), "noms de nœuds en double"
    for source, sorties in wf["connections"].items():
        assert source in noms
        for sortie in sorties["main"]:
            assert all(c["node"] in noms for c in sortie)


@pytest.mark.parametrize("fichier", FICHIERS, ids=lambda f: f.name)
def test_credentials_par_nom_seulement(fichier):
    """Pas d'identifiant interne de credential dans le dépôt : n8n les relie par nom après import."""
    wf = json.loads(fichier.read_text(encoding="utf-8"))
    for noeud in wf["nodes"]:
        for cred in noeud.get("credentials", {}).values():
            assert set(cred) == {"name"}, noeud["name"]


MOTIFS_INTERDITS = [
    r"sk-ant-", r"Bearer\s+\w", r"apify_api_", r"fc-[0-9a-f]{16}", r"\b\d{8,10}:[A-Za-z0-9_-]{30,}",  # jeton Telegram
    r"supabase\.co", r"pooler\.supabase", r"postgres(ql)?://", r"trycloudflare\.com",
]


@pytest.mark.parametrize("fichier", FICHIERS, ids=lambda f: f.name)
def test_aucun_secret_ni_url_privee(fichier):
    texte = fichier.read_text(encoding="utf-8")
    for motif in MOTIFS_INTERDITS:
        assert not re.search(motif, texte), motif


@pytest.mark.parametrize("fichier", FICHIERS, ids=lambda f: f.name)
def test_pas_d_identifiant_d_instance(fichier):
    """Un export brut porte l'id de l'instance et du workflow : on les retire avant de versionner."""
    wf = json.loads(fichier.read_text(encoding="utf-8"))
    assert "id" not in wf and "instanceId" not in wf.get("meta", {})


@pytest.mark.parametrize("fichier", FICHIERS, ids=lambda f: f.name)
def test_aucune_requete_sql_concatenee(fichier):
    """Les valeurs passent en paramètres $1, $2... jamais en expression dans le texte SQL."""
    wf = json.loads(fichier.read_text(encoding="utf-8"))
    for noeud in _noeuds(wf, "n8n-nodes-base.postgres"):
        assert "{{" not in noeud["parameters"]["query"], noeud["name"]


# --- WF-98 -----------------------------------------------------------------------------------------------------

def test_wf98_recoit_prospect_workflow_message():
    wf = _charger("wf-98-echec-prospect.json")
    (declencheur,) = _noeuds(wf, "n8n-nodes-base.executeWorkflowTrigger")
    entrees = [v["name"] for v in declencheur["parameters"]["workflowInputs"]["values"]]
    assert entrees == ["prospect_id", "workflow", "message"]


def test_wf98_appelle_echec_prospect():
    wf = _charger("wf-98-echec-prospect.json")
    (declencheur,) = _noeuds(wf, "n8n-nodes-base.executeWorkflowTrigger")
    (pg,) = _noeuds(wf, "n8n-nodes-base.postgres")
    assert pg["name"] in _cibles(wf, declencheur["name"])
    assert re.search(r"echec_prospect\(\s*nullif\(\$1,\s*''\)::uuid,\s*\$2,\s*\$3\s*\)", pg["parameters"]["query"])
    for champ in ("prospect_id", "workflow", "message"):
        assert f"$json.{champ}" in pg["parameters"]["options"]["queryReplacement"]
    assert pg["credentials"]["postgres"]["name"] == "Supabase"


# --- WF-99 -----------------------------------------------------------------------------------------------------

def test_wf99_journalise_et_alerte_en_parallele():
    """L'alerte Telegram part même si Supabase est injoignable : les deux branches partent du déclencheur."""
    wf = _charger("wf-99-erreurs.json")
    (declencheur,) = _noeuds(wf, "n8n-nodes-base.errorTrigger")
    (pg,) = _noeuds(wf, "n8n-nodes-base.postgres")
    (tg,) = _noeuds(wf, "n8n-nodes-base.telegram")
    assert _cibles(wf, declencheur["name"]) == {pg["name"], tg["name"]}


def test_wf99_enregistre_workflow_noeud_message():
    wf = _charger("wf-99-erreurs.json")
    (pg,) = _noeuds(wf, "n8n-nodes-base.postgres")
    assert "insert into evenements" in pg["parameters"]["query"]
    remplacement = pg["parameters"]["options"]["queryReplacement"]
    for morceau in ("workflow", "lastNodeExecuted", "error", "url"):
        assert morceau in remplacement


def test_wf99_telegram_vers_le_chat_d_amad_avec_lien():
    wf = _charger("wf-99-erreurs.json")
    (tg,) = _noeuds(wf, "n8n-nodes-base.telegram")
    assert tg["parameters"]["chatId"] == "={{ $env.TELEGRAM_CHAT_ID }}"
    assert "execution" in tg["parameters"]["text"] and "url" in tg["parameters"]["text"]
    assert tg["credentials"]["telegramApi"]["name"] == "Telegram"


# --- Règles communes du cahier (section 4) ---------------------------------------------------------------------

@pytest.mark.parametrize("fichier", [f for f in FICHIERS if f.name != "wf-99-erreurs.json"], ids=lambda f: f.name)
def test_wf99_comme_workflow_d_erreur(fichier):
    """Désigné par son nom dans le dépôt ; scripts/importer_workflows.py le remplace par l'id local."""
    wf = json.loads(fichier.read_text(encoding="utf-8"))
    assert wf["settings"]["errorWorkflow"] == "WF-99 Erreurs globales"


@pytest.mark.parametrize("fichier", FICHIERS, ids=lambda f: f.name)
def test_noeuds_http_reessaient_trois_fois(fichier):
    wf = json.loads(fichier.read_text(encoding="utf-8"))
    for noeud in _noeuds(wf, "n8n-nodes-base.httpRequest"):
        assert (noeud.get("retryOnFail"), noeud.get("maxTries"), noeud.get("waitBetweenTries")) == (True, 3, 5000), \
            noeud["name"]
