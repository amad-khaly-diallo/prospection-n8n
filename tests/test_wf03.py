"""WF-03 Email : code des nœuds (exécuté avec Node) et branchements (cahier, section 4, « WF-03 Email »).

Format de l'API Dropcontact vérifié le 22/10 : docs/plans/2026-10-22-wf03-email.md, section 1.
Toutes les personnes et adresses sont fictives (domaines en .test).
"""
import json
import re
import shutil
from pathlib import Path

import pytest

from n8n_code import executer_pour_tous

FICHIER = Path(__file__).resolve().parent.parent / "n8n" / "workflows" / "wf-03-email.json"
URL_API = "https://api.dropcontact.com/v1/enrich/all"

LOT = [
    {"id": "p-1", "nom_entreprise": "Cabinet Fictif - Expert-comptable à Meaux", "site_url": "https://www.fictif.test/",
     "siren": "123456782", "dirigeant_prenom": "Jeanne", "dirigeant_nom": "Martin", "email": None,
     "telephone": "01 00 00 00 00", "code_postal": "77100"},
    {"id": "p-2", "nom_entreprise": "Compta Exemple", "site_url": "https://exemple.test",
     "siren": "111111118", "dirigeant_prenom": "Paul", "dirigeant_nom": "Durand"},
]
PREPARE = {"prospect_ids": ["p-1", "p-2"]}

nodejs = pytest.mark.skipif(shutil.which("node") is None, reason="Node absent")


def _wf():
    return json.loads(FICHIER.read_text(encoding="utf-8"))


def _noeud(nom):
    return next(n for n in _wf()["nodes"] if n["name"] == nom)


def _code(nom):
    return _noeud(nom)["parameters"]["jsCode"]


def _cibles(source, sortie=0):
    sorties = _wf()["connections"].get(source, {}).get("main", [])
    return {c["node"] for c in sorties[sortie]} if len(sorties) > sortie else set()


# --- Préparer la requête ---------------------------------------------------------------------------------------

@nodejs
def test_un_seul_corps_pour_tout_le_lot():
    (sortie,) = executer_pour_tous(_code("Préparer la requête"), LOT)
    assert sortie["prospect_ids"] == ["p-1", "p-2"]
    corps = sortie["corps"]
    # Résultats en anglais : les qualifications documentées (nominative@pro). En français, Dropcontact rend
    # nominatif@pro (lot réel du 25/10).
    assert corps["siren"] is False and corps["language"] == "en"
    assert corps["data"][0] == {"first_name": "Jeanne", "last_name": "Martin", "company": "Cabinet Fictif",
                                "website": "https://www.fictif.test/", "num_siren": "123456782",
                                "custom_fields": {"prospect_id": "p-1"}}
    assert corps["data"][1]["company"] == "Compta Exemple"


@nodejs
def test_minimisation_rien_d_autre_n_est_envoye():
    """Ni téléphone, ni code postal, ni autre colonne du prospect (cahier, section 6, « Minimisation »)."""
    (sortie,) = executer_pour_tous(_code("Préparer la requête"), LOT)
    texte = json.dumps(sortie["corps"])
    assert "01 00 00 00 00" not in texte and "77100" not in texte


@nodejs
def test_lot_vide_arrete_le_workflow():
    """reserver_lot sans ligne : rien n'est envoyé à Dropcontact (aucun crédit, aucun appel)."""
    assert executer_pour_tous(_code("Préparer la requête"), [{"success": True}]) == []


# --- Lire la demande -------------------------------------------------------------------------------------------

@nodejs
def test_demande_acceptee():
    (sortie,) = executer_pour_tous(_code("Lire la demande"),
                                   [{"error": False, "success": True, "request_id": "r-1", "credits_left": 42}])
    assert sortie == {"request_id": "r-1", "credits_left": 42}


@nodejs
@pytest.mark.parametrize("reponse", [{"error": True, "success": False, "reason": "Invalid data"}, {"success": True}])
def test_demande_refusee_part_en_erreur(reponse):
    with pytest.raises(RuntimeError, match="Dropcontact"):
        executer_pour_tous(_code("Lire la demande"), [reponse])


@nodejs
def test_demande_refusee_sans_raison_ne_recopie_pas_la_reponse():
    """Le JSON brut porte la clé credits_left, qui ferait croire à des crédits épuisés (relecture du 22/10)."""
    with pytest.raises(RuntimeError) as erreur:
        executer_pour_tous(_code("Lire la demande"), [{"error": True, "success": False, "credits_left": 42}])
    (message,) = re.findall(r"^Error: (.*)$", str(erreur.value), re.M)
    assert message.startswith("demande Dropcontact refusée") and "credit" not in message.lower()


@nodejs
def test_demande_refusee_faute_de_credit_le_dit():
    with pytest.raises(RuntimeError, match="crédits épuisés"):
        executer_pour_tous(_code("Lire la demande"), [{"error": True, "success": False, "credits_left": 0}])


# --- Résultat prêt ? -------------------------------------------------------------------------------------------

PRET = {"error": False, "success": True, "credits_left": 40, "data": [{"custom_fields": {"prospect_id": "p-1"}}]}
PAS_PRET = {"error": False, "success": False, "reason": "Request not ready yet, try again in 30 seconds"}


@nodejs
def test_resultat_pret():
    (sortie,) = executer_pour_tous(_code("Résultat prêt ?"), [PRET])
    assert sortie == {"pret": True, "credits_left": 40, "data": PRET["data"]}


@nodejs
@pytest.mark.parametrize("passage", [0, 3])
def test_pas_pret_on_attend(passage):
    (sortie,) = executer_pour_tous(_code("Résultat prêt ?"), [PAS_PRET], run_index=passage)
    assert sortie["pret"] is False


@nodejs
def test_cinquieme_lecture_sans_resultat_echoue():
    with pytest.raises(RuntimeError, match="5 lectures"):
        executer_pour_tous(_code("Résultat prêt ?"), [PAS_PRET], run_index=4)


@nodejs
def test_message_des_5_lectures_sans_la_raison_de_l_api():
    """La raison rendue par l'API pourrait parler de crédits et fausser le classement de l'échec."""
    with pytest.raises(RuntimeError) as erreur:
        executer_pour_tous(_code("Résultat prêt ?"), [{**PAS_PRET, "reason": "credits"}], run_index=4)
    assert "credits" not in str(erreur.value).split("non prêt")[1]


@nodejs
def test_refus_definitif_echoue_sans_attendre():
    with pytest.raises(RuntimeError, match="Dropcontact"):
        executer_pour_tous(_code("Résultat prêt ?"), [{"error": True, "success": False, "reason": "Invalid request"}])


# --- Trier les emails ------------------------------------------------------------------------------------------

def _trier(contacts, ids=("p-1",)):
    return executer_pour_tous(_code("Trier les emails"), [{"pret": True, "credits_left": 40, "data": contacts}],
                              {"Préparer la requête": [{"prospect_ids": list(ids)}]})


def _contact(pid, *emails):
    contact = {"first_name": "Jeanne", "custom_fields": {"prospect_id": pid}}
    if emails:
        contact["email"] = [{"email": e, "qualification": q} for e, q in emails]
    return contact


@nodejs
def test_premier_email_nominatif_pro_retenu():
    sortie = _trier([_contact("p-1", ("contact@fictif.test", "generic@pro"), ("jeanne.martin@fictif.test", "nominative@pro"),
                              ("j.martin@fictif.test", "nominative@pro"))])
    assert sortie == [{"prospect_id": "p-1", "email": "jeanne.martin@fictif.test", "raison_ecart": None}]


@nodejs
def test_qualification_en_francais_acceptee():
    """Lot réel du 25/10 : avec language fr, Dropcontact rend « nominatif@pro », et 5 emails valides ont été écartés."""
    sortie = _trier([_contact("p-1", ("jeanne.martin@fictif.test", "nominatif@pro"))])
    assert sortie == [{"prospect_id": "p-1", "email": "jeanne.martin@fictif.test", "raison_ecart": None}]


@nodejs
@pytest.mark.parametrize("emails", [[], None])
def test_aucun_email_introuvable(emails):
    contact = _contact("p-1")
    if emails is not None:
        contact["email"] = emails
    assert _trier([contact]) == [{"prospect_id": "p-1", "email": None, "raison_ecart": "email_introuvable"}]


@nodejs
@pytest.mark.parametrize("qualification", ["generic@pro", "catch_all@pro", "nominative@perso", "random@pro",
                                           "nominative@invalid", "invalid@invalid"])
def test_email_qui_n_est_pas_nominatif_pro_ecarte(qualification):
    sortie = _trier([_contact("p-1", ("x@fictif.test", qualification))])
    assert sortie == [{"prospect_id": "p-1", "email": None, "raison_ecart": "email_non_nominatif"}]


@nodejs
def test_email_mal_forme_ignore():
    sortie = _trier([_contact("p-1", ("pas un email", "nominative@pro"))])
    assert sortie[0]["raison_ecart"] == "email_non_nominatif"


@nodejs
def test_prospect_absent_du_resultat_part_vers_wf98():
    sortie = _trier([_contact("p-1", ("jeanne@fictif.test", "nominative@pro"))], ids=("p-1", "p-2"))
    assert sortie[1]["prospect_id"] == "p-2" and "absent" in sortie[1]["echec"]
    assert "echec" not in sortie[0]


@nodejs
def test_solde_a_zero_les_contacts_sans_email_sont_liberes():
    """Sans crédit, Dropcontact ne cherche pas : « pas d'email » ne veut rien dire, le prospect n'est pas écarté."""
    sortie = executer_pour_tous(
        _code("Trier les emails"),
        [{"pret": True, "credits_left": 0, "data": [_contact("p-1", ("jeanne@fictif.test", "nominative@pro")),
                                                     _contact("p-2"), _contact("p-3", ("c@fictif.test", "generic@pro"))]}],
        {"Préparer la requête": [{"prospect_ids": ["p-1", "p-2", "p-3"]}]})
    assert sortie == [{"prospect_id": "p-1", "email": "jeanne@fictif.test", "raison_ecart": None},
                      {"prospect_id": "p-2", "liberer": True},
                      {"prospect_id": "p-3", "email": None, "raison_ecart": "email_non_nominatif"}]


@nodejs
def test_contact_inconnu_du_lot_ignore():
    sortie = _trier([_contact("p-9", ("x@fictif.test", "nominative@pro")), _contact("p-1")])
    assert [s["prospect_id"] for s in sortie] == ["p-1"]


# --- Classer l'échec et Un échec par prospect -----------------------------------------------------------------

def _classer(erreur):
    (sortie,) = executer_pour_tous(_code("Classer l'échec"), [{"error": erreur}], {"Préparer la requête": [PREPARE]})
    return sortie


@nodejs
@pytest.mark.parametrize("erreur", [
    {"message": "403 - \"Forbidden\"", "httpCode": "403", "description": "Quota exceeded"},
    "demande Dropcontact refusée : crédits épuisés",
    {"message": "Bad request", "description": "Not enough credits"},
    {"message": "Quota exceeded"},
])
def test_credits_epuises_reconnus(erreur):
    sortie = _classer(erreur)
    assert sortie["credits_epuises"] is True and sortie["prospect_ids"] == ["p-1", "p-2"]
    assert sortie["message"]


@nodejs
@pytest.mark.parametrize("erreur", [{"message": "401 - Unauthorized", "httpCode": "401"}, {"message": "500 - erreur"},
                                    {"message": "403 - Forbidden", "httpCode": "403"},
                                    {"message": "400 - Bad request", "description": "{\"credits_left\": 42}"},
                                    "demande Dropcontact refusée : sans raison",
                                    "résultat Dropcontact non prêt après 5 lectures"])
def test_autres_echecs(erreur):
    sortie = _classer(erreur)
    assert sortie["credits_epuises"] is False
    assert sortie["message"].startswith("Dropcontact") or "Dropcontact" in sortie["message"]


@nodejs
def test_message_tronque():
    assert len(_classer({"message": "x" * 5000})["message"]) <= 500


@nodejs
def test_un_echec_par_prospect():
    sortie = executer_pour_tous(_code("Un échec par prospect"),
                                [{"credits_epuises": False, "message": "Dropcontact : 500", "prospect_ids": ["p-1", "p-2"]}])
    assert sortie == [{"prospect_id": "p-1", "echec": "Dropcontact : 500"},
                      {"prospect_id": "p-2", "echec": "Dropcontact : 500"}]


# --- Bilan du lot ----------------------------------------------------------------------------------------------

def _bilan(statuts, credits):
    (sortie,) = executer_pour_tous(_code("Bilan du lot"), [{"statut": s} for s in statuts],
                                   {"Résultat prêt ?": [{"pret": True, "credits_left": credits}]})
    return sortie


@nodejs
def test_bilan_compte_et_credits():
    assert _bilan(["email_ok", "ecarte", "email_ok", None], 30) == {
        "emails_ok": 2, "ecartes": 1, "inchanges": 1, "credits_left": 30, "niveau": "info"}


@nodejs
@pytest.mark.parametrize("credits", [0, 4])
def test_alerte_sous_cinq_credits(credits):
    assert _bilan(["email_ok"], credits)["niveau"] == "alerte"


# --- Branchements ----------------------------------------------------------------------------------------------

def test_reserve_les_prospects_identifies():
    noeud = _noeud("Réserver un lot")
    assert "reserver_lot('identifie', $1)" in noeud["parameters"]["query"]
    assert noeud["credentials"]["postgres"]["name"] == "Supabase"


def test_appels_dropcontact():
    envoi, lecture = _noeud("Envoyer le lot (Dropcontact)"), _noeud("Lire le résultat (Dropcontact)")
    assert (envoi["parameters"]["method"], envoi["parameters"]["url"]) == ("POST", URL_API)
    assert lecture["parameters"].get("method", "GET") == "GET"
    assert lecture["parameters"]["url"].startswith(f"={{{{ '{URL_API}/' + ")
    assert "request_id" in lecture["parameters"]["url"]
    for noeud in (envoi, lecture):
        assert noeud["credentials"]["httpHeaderAuth"]["name"] == "Dropcontact"
        assert noeud["onError"] == "continueErrorOutput"
        assert noeud["parameters"]["genericAuthType"] == "httpHeaderAuth"


def test_attente_de_60_secondes():
    attente = _noeud("Attendre 60 s")
    assert attente["type"] == "n8n-nodes-base.wait"
    assert (attente["parameters"]["amount"], attente["parameters"]["unit"]) == (60, "seconds")


def test_chaine_principale():
    assert _cibles("Appel par l'orchestrateur") == {"Réserver un lot"}
    assert _cibles("Réserver un lot") == {"Écarter les désinscrits"}
    assert _cibles("Écarter les désinscrits") == {"Préparer la requête"}
    assert _cibles("Préparer la requête") == {"Envoyer le lot (Dropcontact)"}
    assert _cibles("Envoyer le lot (Dropcontact)") == {"Lire la demande"}
    assert _cibles("Lire la demande") == {"Attendre 60 s"}
    assert _cibles("Attendre 60 s") == {"Lire le résultat (Dropcontact)"}
    assert _cibles("Lire le résultat (Dropcontact)") == {"Résultat prêt ?"}
    assert _cibles("Résultat prêt ?") == {"Prêt ?"}
    assert _cibles("Prêt ?", 0) == {"Trier les emails"}
    assert _cibles("Prêt ?", 1) == {"Attendre 60 s"}, "boucle d'attente"
    assert _cibles("Trier les emails") == {"À libérer ?"}
    assert _cibles("À libérer ?", 0) == {"Libérer faute de crédit"}
    assert _cibles("À libérer ?", 1) == {"Échec technique ?"}
    assert _cibles("Échec technique ?", 0) == {"Signaler l'échec (WF-98)"}
    assert _cibles("Échec technique ?", 1) == {"Enregistrer l'email"}
    assert _cibles("Enregistrer l'email") == {"Bilan du lot"}
    assert _cibles("Bilan du lot") == {"Journaliser le bilan"}


@pytest.mark.parametrize("source", ["Envoyer le lot (Dropcontact)", "Lire la demande", "Lire le résultat (Dropcontact)",
                                    "Résultat prêt ?"])
def test_toutes_les_erreurs_vont_au_classement(source):
    assert _noeud(source)["onError"] == "continueErrorOutput"
    assert _cibles(source, 1) == {"Classer l'échec"}


def test_credits_epuises_liberent_le_lot_sinon_wf98():
    assert _cibles("Classer l'échec") == {"Crédits épuisés ?"}
    assert _cibles("Crédits épuisés ?", 0) == {"Libérer le lot"}
    assert _cibles("Crédits épuisés ?", 1) == {"Un échec par prospect"}
    assert _cibles("Un échec par prospect") == {"Signaler l'échec (WF-98)"}


def _condition(nom):
    (condition,) = _noeud(nom)["parameters"]["conditions"]["conditions"]
    return condition["leftValue"], condition["operator"]["operation"]


def test_conditions_des_aiguillages():
    assert _condition("Prêt ?") == ("={{ $json.pret }}", "true")
    assert _condition("Crédits épuisés ?") == ("={{ $json.credits_epuises }}", "true")
    assert _condition("Échec technique ?")[1] == "exists"
    assert "$json.echec" in _condition("Échec technique ?")[0]


def test_desinscrits_ecartes_une_fois_pour_le_lot():
    noeud = _noeud("Écarter les désinscrits")
    assert "filtrer_desinscrits($1)" in noeud["parameters"]["query"]
    assert noeud["executeOnce"] is True
    assert "$('Réserver un lot').all()" in noeud["parameters"]["options"]["queryReplacement"]


def test_liberation_faute_de_credit_une_fois_pour_le_lot():
    assert _condition("À libérer ?") == ("={{ $json.liberer }}", "true")
    noeud = _noeud("Libérer faute de crédit")
    assert re.search(r"liberer_prospects\(\$1,\s*'WF-03',\s*\$2\)", noeud["parameters"]["query"])
    assert noeud["executeOnce"] is True
    assert "$('Trier les emails').all()" in noeud["parameters"]["options"]["queryReplacement"]


def test_enregistrement_parametre():
    noeud = _noeud("Enregistrer l'email")
    assert re.search(r"enregistrer_email\(\$1::uuid,\s*nullif\(\$2, ''\),\s*nullif\(\$3, ''\)\)", noeud["parameters"]["query"])
    assert noeud["parameters"]["options"]["queryBatching"] == "independently"
    for champ in ("prospect_id", "email", "raison_ecart"):
        assert f"$json.{champ}" in noeud["parameters"]["options"]["queryReplacement"]


def test_liberation_parametree():
    noeud = _noeud("Libérer le lot")
    assert re.search(r"liberer_prospects\(\$1,\s*'WF-03',\s*\$2\)", noeud["parameters"]["query"])
    assert "prospect_ids" in noeud["parameters"]["options"]["queryReplacement"]


def test_bilan_journalise_avec_son_niveau():
    noeud = _noeud("Journaliser le bilan")
    assert "insert into evenements" in noeud["parameters"]["query"] and "'WF-03'" in noeud["parameters"]["query"]
    for champ in ("emails_ok", "ecartes", "inchanges", "credits_left", "niveau"):
        assert champ in noeud["parameters"]["options"]["queryReplacement"]


def test_solde_passe_en_texte_au_journal():
    """Lot réel du 25/10 : n8n écrit les valeurs dans la requête ; nullif(45, '') plante (integer contre '')."""
    remplacement = _noeud("Journaliser le bilan")["parameters"]["options"]["queryReplacement"]
    assert "String($json.credits_left ?? '')" in remplacement


def test_wf98_recoit_l_id_et_le_message():
    noeud = _noeud("Signaler l'échec (WF-98)")
    assert noeud["parameters"]["workflowId"]["value"] == "WF-98 Échec prospect"
    valeurs = noeud["parameters"]["workflowInputs"]["value"]
    assert valeurs["prospect_id"] == "={{ $json.prospect_id }}"
    assert valeurs["workflow"] == "WF-03"
    assert "$json.echec" in valeurs["message"]
    assert noeud["parameters"]["options"]["waitForSubWorkflow"] is True
