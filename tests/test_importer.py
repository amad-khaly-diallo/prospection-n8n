"""Préparation d'un workflow du dépôt avant import dans le n8n local (scripts/importer_workflows.py)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from importer_workflows import CredentialManquant, WorkflowManquant, a_publier, preparer  # noqa: E402

CREDENTIALS = {("Supabase", "postgres"): "idPg", ("Telegram", "telegramApi"): "idTg"}


def _wf(nom="WF-99 Erreurs globales"):
    return {
        "name": nom,
        "nodes": [
            {"name": "A", "type": "n8n-nodes-base.postgres", "credentials": {"postgres": {"name": "Supabase"}}},
            {"name": "B", "type": "n8n-nodes-base.telegram", "credentials": {"telegramApi": {"name": "Telegram"}}},
            {"name": "C", "type": "n8n-nodes-base.errorTrigger"},
        ],
        "connections": {},
    }


def test_ajoute_l_id_des_credentials_par_nom_et_type():
    wf = preparer(_wf(), {}, CREDENTIALS)
    assert wf["nodes"][0]["credentials"]["postgres"] == {"id": "idPg", "name": "Supabase"}
    assert wf["nodes"][1]["credentials"]["telegramApi"] == {"id": "idTg", "name": "Telegram"}


def test_reprend_l_id_du_workflow_existant_pour_le_remplacer():
    assert preparer(_wf(), {"WF-99 Erreurs globales": "abc"}, CREDENTIALS)["id"] == "abc"


def test_nouveau_workflow_sans_id():
    assert "id" not in preparer(_wf(), {"Autre": "abc"}, CREDENTIALS)


def test_credential_absent_signale():
    with pytest.raises(CredentialManquant, match="Telegram"):
        preparer(_wf(), {}, {("Supabase", "postgres"): "idPg"})


def test_meme_nom_mauvais_type_refuse():
    """Le credential « Supabase » de type supabaseApi ne doit pas être pris pour celui de type postgres."""
    with pytest.raises(CredentialManquant, match="Supabase"):
        preparer(_wf(), {}, {("Supabase", "supabaseApi"): "x", ("Telegram", "telegramApi"): "idTg"})


def test_ne_modifie_pas_l_original():
    original = _wf()
    preparer(original, {"WF-99 Erreurs globales": "abc"}, CREDENTIALS)
    assert original == _wf()


def test_workflow_d_erreur_designe_par_nom_remplace_par_id():
    wf = _wf("WF-01 Sourcing")
    wf["settings"] = {"errorWorkflow": "WF-99 Erreurs globales"}
    prepare = preparer(wf, {"WF-99 Erreurs globales": "idWf99"}, CREDENTIALS)
    assert prepare["settings"]["errorWorkflow"] == "idWf99"


def test_workflow_d_erreur_absent_signale():
    wf = _wf("WF-01 Sourcing")
    wf["settings"] = {"errorWorkflow": "WF-99 Erreurs globales"}
    with pytest.raises(WorkflowManquant, match="WF-99"):
        preparer(wf, {}, CREDENTIALS)


def test_republie_ce_qui_etait_publie():
    assert a_publier("WF-99 Erreurs globales", {"WF-99 Erreurs globales"}, publier_nouveaux=False)


def test_ne_publie_pas_un_brouillon_sans_option():
    assert not a_publier("WF-01 Sourcing", {"WF-99 Erreurs globales"}, publier_nouveaux=False)


def test_option_publier():
    assert a_publier("WF-01 Sourcing", set(), publier_nouveaux=True)


def test_sous_workflow_designe_par_nom_remplace_par_id():
    wf = _wf("WF-02 Identification")
    wf["nodes"].append({"name": "Signaler", "type": "n8n-nodes-base.executeWorkflow",
                        "parameters": {"workflowId": {"__rl": True, "mode": "id", "value": "WF-98 Échec prospect"}}})
    prepare = preparer(wf, {"WF-98 Échec prospect": "idWf98"}, CREDENTIALS)
    assert prepare["nodes"][-1]["parameters"]["workflowId"]["value"] == "idWf98"


def test_sous_workflow_absent_signale():
    wf = _wf("WF-02 Identification")
    wf["nodes"].append({"name": "Signaler", "type": "n8n-nodes-base.executeWorkflow",
                        "parameters": {"workflowId": {"__rl": True, "mode": "id", "value": "WF-98 Échec prospect"}}})
    with pytest.raises(WorkflowManquant, match="WF-98"):
        preparer(wf, {}, CREDENTIALS)
