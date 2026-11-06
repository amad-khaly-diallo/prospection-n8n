"""WF-06 Rédaction IA : code des nœuds (exécuté avec Node) et branchements (plan docs/plans/2026-10-27-wf06-redaction.md).

Aucun appel réel à l'API Claude : les réponses sont fabriquées ici, avec des données fictives.
"""
import json
import re
import shutil
from pathlib import Path

import pytest

from n8n_code import executer_par_item, executer_pour_tous

RACINE = Path(__file__).resolve().parent.parent
FICHIER = RACINE / "n8n" / "workflows" / "wf-06-redaction.json"
PROMPT_MD = RACINE / "prompts" / "redaction_v2.md"

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node absent")

PROSPECT = {"id": "22222222-2222-4222-8222-222222222222", "prenom": "Prénomfictif",
            "nom_entreprise": "Cabinet Fictif & Associés",
            "offre": "Raccorder les outils de facturation de vos clients PME.",
            "activite": "Cabinet pour commerçants, artisans et PME.",
            "opportunite": "Des clients vendent en ligne et exportent leurs factures.",
            "citation": "Accompagnement des boutiques en ligne : vos ventes Shopify et la TVA.",
            "expediteur_prenom": "Prénomexp", "expediteur_nom": "Nomexp",
            "expediteur_site": "https://expediteur.test"}
CORPS = ("Bonjour Prénomfictif,\n\nVotre cabinet accompagne les boutiques en ligne sur leurs ventes Shopify et leur TVA. "
         "Je suis développeur et je relie les outils où naissent les factures à une plateforme agréée. "
         "Certains de vos clients PME facturent-ils depuis un outil qu'un logiciel standard ne remplacera pas ? "
         "Je peux vous montrer le principe sur un export anonymisé. Le cabinet reste votre conseil sur la partie "
         "fiscale. Auriez-vous quinze minutes cette semaine ou la suivante pour en parler ?")
EMAIL = {"objet": "outils de facturation de vos clients", "corps": CORPS}


def _wf():
    return json.loads(FICHIER.read_text(encoding="utf-8"))


def _noeud(nom):
    return next(n for n in _wf()["nodes"] if n["name"] == nom)


def _code(nom):
    return _noeud(nom)["parameters"]["jsCode"]


def _blocs(langue):
    return re.findall(rf"```{langue}\n(.*?)\n```", PROMPT_MD.read_text(encoding="utf-8"), re.S)


def _pied(prospect=PROSPECT):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: prospect[m.group(1)], _blocs("text")[2])


def _reponse(email=EMAIL, stop="end_turn", entree=900, sortie=600, texte=None, thinking=True):
    contenu = [{"type": "thinking", "thinking": "", "signature": "sig-fictive"}] if thinking else []
    contenu.append({"type": "text", "text": texte if texte is not None else json.dumps(email, ensure_ascii=False)})
    return {"id": "msg_fictif", "type": "message", "role": "assistant", "model": "claude-sonnet-5-5",
            "content": contenu, "stop_reason": stop, "usage": {"input_tokens": entree, "output_tokens": sortie}}


def test_corps_de_reference_dans_les_bornes():
    assert 60 <= len(CORPS.split()) <= 90


# --- Préparer la requête ---------------------------------------------------------------------------------------

def _preparer(prospect=PROSPECT):
    return executer_par_item(_code("Préparer la requête"), prospect)


def test_requete_messages_api():
    sortie = _preparer()
    requete = sortie["requete"]
    assert requete["model"] == "claude-sonnet-5-5"
    assert requete["max_tokens"] == 2000
    assert requete["output_config"]["effort"] == "low"
    assert requete["output_config"]["format"]["type"] == "json_schema"
    assert [m["role"] for m in requete["messages"]] == ["user"]
    assert not {"temperature", "top_p", "top_k", "thinking"} & set(requete)
    assert (sortie["prospect_id"], sortie["essai"], sortie["prompt_version"]) == (PROSPECT["id"], 1, "redaction_v2")
    assert (sortie["tokens_entree"], sortie["tokens_sortie"]) == (0, 0)
    assert sortie["prenom"] == "Prénomfictif"


def test_prompt_identique_au_fichier_redaction_v2():
    attendu = re.sub(r"\{\{(\w+)\}\}", lambda m: PROSPECT[m.group(1)], _blocs("text")[0])
    assert _preparer()["requete"]["messages"][0]["content"] == attendu


def test_schema_identique_au_fichier_redaction_v2():
    (schema,) = _blocs("json")
    assert _preparer()["requete"]["output_config"]["format"]["schema"] == json.loads(schema)


def test_pied_de_mail_identique_au_fichier():
    assert _preparer()["pied"] == _pied()
    assert "répondez « stop »" in _pied()


def test_pied_informe_selon_l_article_14():
    """Source de l'email, finalité et base légale, lien vers la page complète (docs/juridique, décision du 06/11)."""
    pied = _preparer()["pied"]
    assert "Dropcontact" in pied
    assert "intérêt légitime" in pied
    assert pied.endswith("https://expediteur.test/donnees")
    assert "sources publiques" in pied


def test_opposition_dans_un_paragraphe_a_part():
    """Article 21.4 du RGPD : le droit d'opposition est présenté clairement et séparément."""
    paragraphes = _preparer()["pied"].split("\n\n")
    (opposition,) = [p for p in paragraphes if "opposer" in p]
    assert opposition == "Vous pouvez vous opposer à tout nouvel envoi : répondez « stop »."


def test_consigne_v2_plus_courte_que_les_controles():
    """Le prompt vise 60 à 80 mots et 3 à 5 mots d'objet ; les contrôles gardent les bornes du cahier (90 et 6)."""
    contenu = _preparer()["requete"]["messages"][0]["content"]
    assert "entre 60 et 80 mots" in contenu and "Objet de 3 à 5 mots" in contenu
    corps_85 = "Bonjour Prénomfictif, " + " ".join(["mot"] * 83)
    assert _lire(_reponse({"objet": "six mots pour un objet ici", "corps": corps_85}))["controles_rates"] == []


def test_valeurs_inserees_telles_quelles():
    """Un $& ou un {{…}} venu de l'analyse ne déclenche aucun remplacement."""
    citation = "Honoraires : 100 $& plus {{offre}} et $1."
    contenu = _preparer({**PROSPECT, "citation": citation})["requete"]["messages"][0]["content"]
    assert citation in contenu


def test_minimisation():
    """Ni email ni nom de famille du dirigeant ; l'identité de l'expéditeur ne part pas chez le modèle."""
    prospect = {**PROSPECT, "email": "prenom.nom@cabinet-fictif.test", "dirigeant_nom": "Nomfictif"}
    texte = json.dumps(_preparer(prospect)["requete"], ensure_ascii=False)
    for valeur in ("prenom.nom@", "Nomfictif", "Prénomexp", "Nomexp", "expediteur.test"):
        assert valeur not in texte


@pytest.mark.parametrize("champ", ["expediteur_prenom", "expediteur_nom", "expediteur_site", "prenom"])
@pytest.mark.parametrize("valeur", [None, "", "  "])
def test_donnee_obligatoire_absente_plante(champ, valeur):
    with pytest.raises(RuntimeError, match="absent"):
        _preparer({**PROSPECT, champ: valeur})


# --- Lire le brouillon -----------------------------------------------------------------------------------------

def _lire(reponse, contexte=None, noeud="Lire le brouillon"):
    contexte = contexte or _preparer()
    ref = "Préparer la requête" if noeud == "Lire le brouillon" else "Préparer le second essai"
    return executer_par_item(_code(noeud), reponse, {ref: contexte})


def test_brouillon_retenu_avec_le_pied():
    sortie = _lire(_reponse())
    assert sortie["raison_ecart"] is None and sortie["nouvel_essai"] is False and "echec" not in sortie
    assert sortie["controles_rates"] == []
    assert sortie["objet"] == EMAIL["objet"]
    assert sortie["corps"] == CORPS + "\n\n" + _pied()
    assert sortie["prospect_id"] == PROSPECT["id"]
    assert (sortie["modele"], sortie["prompt_version"]) == ("claude-sonnet-5-5", "redaction_v2")
    assert (sortie["tokens_entree"], sortie["tokens_sortie"]) == (900, 600)
    assert "requete" not in sortie and "pied" not in sortie


def test_espaces_autour_du_corps_retires_avant_le_pied():
    sortie = _lire(_reponse({**EMAIL, "corps": "\n  " + CORPS + "  \n\n"}))
    assert sortie["corps"] == CORPS + "\n\n" + _pied()


def test_reponse_sans_bloc_de_reflexion():
    assert _lire(_reponse(thinking=False))["raison_ecart"] is None


TROP_COURT = "Bonjour Prénomfictif, auriez-vous quinze minutes pour parler de facturation ?"


@pytest.mark.parametrize("email, motif", [
    ({**EMAIL, "corps": TROP_COURT}, "corps de 9 mots"),
    ({**EMAIL, "corps": CORPS + " Encore" * 40}, "corps de"),
    ({**EMAIL, "objet": "facturation"}, "objet de 1 mot"),
    ({**EMAIL, "objet": "une question sur les outils de facturation de vos clients"}, "objet de 10 mots"),
    ({**EMAIL, "corps": CORPS.replace("Prénomfictif", "Madame")}, "prénom"),
    ({**EMAIL, "corps": CORPS.replace("Bonjour", "Bonjour {{prenom}}")}, "variable"),
    ({**EMAIL, "corps": CORPS.replace("Shopify", "[Shopify]")}, "variable"),
    ({**EMAIL, "corps": CORPS.replace("agréée.", "agréée (https://exemple.test).")}, "lien"),
    ({**EMAIL, "corps": CORPS.replace("agréée.", "agréée, voir www.exemple.fr.")}, "lien"),
    ({**EMAIL, "corps": CORPS.replace("agréée.", "agréée, écrivez à moi@exemple.test.")}, "lien"),
    ({**EMAIL, "corps": CORPS.replace("Je suis", "J'espère que vous allez bien. Je suis")}, "formule interdite"),
    ({**EMAIL, "corps": CORPS.replace("principe", "principe gratuitement")}, "formule interdite"),
    ({**EMAIL, "corps": CORPS.replace("principe", "principe, résultat garanti")}, "formule interdite"),
    ({**EMAIL, "corps": CORPS.replace("Votre cabinet", "J’ai remarqué que votre cabinet")}, "formule interdite"),
    ({**EMAIL, "objet": "outil révolutionnaire pour vos clients"}, "formule interdite"),
    ({**EMAIL, "corps": CORPS.replace("suivante pour en parler ?", "suivante !")}, "point d'exclamation"),
    ({**EMAIL, "objet": "vos clients et leurs factures !"}, "point d'exclamation"),
    ({**EMAIL, "corps": CORPS.replace("agréée.", "agréée 🚀.")}, "emoji"),
])
def test_controle_rate_au_premier_essai_demande_un_second(email, motif):
    sortie = _lire(_reponse(email))
    assert (sortie["nouvel_essai"], sortie["raison_ecart"]) == (True, None)
    assert any(motif in c for c in sortie["controles_rates"]), sortie["controles_rates"]
    assert _pied() not in sortie["corps"]


def test_prenom_retrouve_malgre_la_casse():
    sortie = _lire(_reponse({**EMAIL, "corps": CORPS.replace("Prénomfictif", "PRÉNOMFICTIF")}))
    assert sortie["controles_rates"] == []


def test_ponctuation_seule_ne_compte_pas_comme_un_mot():
    corps = CORPS.replace("agréée.", "agréée — sans changer leurs habitudes :")
    sortie = _lire(_reponse({**EMAIL, "corps": corps}))
    assert sortie["controles_rates"] == []


def test_plusieurs_controles_rates_tous_listes():
    sortie = _lire(_reponse({"objet": "facturation !", "corps": TROP_COURT}))
    assert len(sortie["controles_rates"]) >= 3


@pytest.mark.parametrize("reponse, motif", [
    (_reponse(stop="refusal"), "refus"),
    (_reponse(stop="max_tokens"), "max_tokens"),
    (_reponse(texte="Voici l'email : Bonjour"), "JSON"),
    (_reponse({"objet": "outils de facturation de vos clients"}), "corps"),
    (_reponse({"objet": 3, "corps": CORPS}), "objet"),
    ({"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}, "réponse"),
])
def test_echec_technique(reponse, motif):
    sortie = _lire(reponse)
    assert motif in sortie["echec"]
    assert len(sortie["echec"]) <= 500
    assert sortie["prospect_id"] == PROSPECT["id"]


def test_echec_sans_la_reponse_brute():
    sortie = _lire(_reponse(texte='{"objet": "secret", "corps": "Bonjour Prénomfictif'))
    assert "Prénomfictif" not in sortie["echec"] and "secret" not in sortie["echec"]


# --- Second essai ----------------------------------------------------------------------------------------------

def _premier_essai_rate():
    return _lire(_reponse({**EMAIL, "corps": TROP_COURT}))


def _second(premier=None):
    premier = premier or _premier_essai_rate()
    return executer_par_item(_code("Préparer le second essai"), premier, {"Préparer la requête": _preparer()})


def test_second_essai_ajoute_le_rappel():
    premier = _premier_essai_rate()
    sortie = _second(premier)
    initial = _preparer()["requete"]["messages"][0]["content"]
    rappel = _blocs("text")[1].replace("{{controles}}", " ; ".join(premier["controles_rates"]))
    assert sortie["requete"]["messages"] == [{"role": "user", "content": initial + "\n\n" + rappel}]
    assert sortie["essai"] == 2
    assert (sortie["prospect_id"], sortie["prenom"], sortie["pied"]) == (PROSPECT["id"], "Prénomfictif", _pied())
    assert (sortie["tokens_entree"], sortie["tokens_sortie"]) == (900, 600)
    autres = {k: v for k, v in sortie["requete"].items() if k != "messages"}
    assert autres == {k: v for k, v in _preparer()["requete"].items() if k != "messages"}


def test_second_essai_reussi_cumule_les_tokens():
    sortie = _lire(_reponse(entree=1000, sortie=500), _second(), noeud="Lire le second essai")
    assert (sortie["raison_ecart"], sortie["nouvel_essai"], sortie["controles_rates"]) == (None, False, [])
    assert sortie["corps"] == CORPS + "\n\n" + _pied()
    assert (sortie["tokens_entree"], sortie["tokens_sortie"]) == (1900, 1100)


def test_second_essai_rate_controle_redaction():
    sortie = _lire(_reponse({**EMAIL, "corps": TROP_COURT}), _second(), noeud="Lire le second essai")
    assert (sortie["raison_ecart"], sortie["nouvel_essai"]) == ("controle_redaction", False)
    assert sortie["controles_rates"]


def test_les_deux_lectures_ont_le_meme_code():
    premier = _code("Lire le brouillon")
    second = _code("Lire le second essai")
    assert premier.replace("'Préparer la requête'", "'Préparer le second essai'") == second
    assert premier != second


# --- Bilan du lot ----------------------------------------------------------------------------------------------

def test_bilan_compte_et_additionne_les_tokens():
    rassembles = [{"prospect_id": "a", "tokens_entree": 900, "tokens_sortie": 600},
                  {"prospect_id": "b", "tokens_entree": 1900, "tokens_sortie": 1100},
                  {"prospect_id": "c", "tokens_entree": 800, "tokens_sortie": 500}]
    sortie = executer_pour_tous(_code("Bilan du lot"),
                                [{"statut": "brouillon"}, {"statut": "ecarte"}, {"statut": None}],
                                {"Rassembler les brouillons": rassembles})
    assert sortie == [{"brouillons": 1, "ecartes": 1, "inchanges": 1, "tokens_entree": 3600, "tokens_sortie": 2200}]


# --- Branchements et réglages ----------------------------------------------------------------------------------

def _suivants(nom, sortie=0):
    sorties = _wf()["connections"].get(nom, {}).get("main", [])
    return [c["node"] for c in sorties[sortie]] if len(sorties) > sortie else []


def _entrees(nom):
    return sorted((source, i, c["index"]) for source, s in _wf()["connections"].items()
                  for i, sortie in enumerate(s["main"]) for c in sortie if c["node"] == nom)


def test_chaine_principale():
    chaine = ["Appel par l'orchestrateur", "Réserver un lot", "Préparer la requête", "Rédiger (Claude)",
              "Lire le brouillon", "Échec technique ?"]
    for a, b in zip(chaine, chaine[1:]):
        assert _suivants(a) == [b], a
    assert _suivants("Échec technique ?", 0) == ["Signaler l'échec de la rédaction (WF-98)"]
    assert _suivants("Échec technique ?", 1) == ["Nouvel essai ?"]
    assert _suivants("Nouvel essai ?", 0) == ["Préparer le second essai"]
    assert _suivants("Nouvel essai ?", 1) == ["Rassembler les brouillons"]
    assert _suivants("Préparer le second essai") == ["Rédiger à nouveau (Claude)"]
    assert _suivants("Rédiger à nouveau (Claude)") == ["Lire le second essai"]
    assert _suivants("Lire le second essai") == ["Échec du second essai ?"]
    assert _suivants("Échec du second essai ?", 0) == ["Signaler l'échec de la rédaction (WF-98)"]
    assert _suivants("Échec du second essai ?", 1) == ["Rassembler les brouillons"]
    assert _suivants("Rassembler les brouillons") == ["Enregistrer le brouillon"]
    assert _suivants("Enregistrer le brouillon") == ["Bilan du lot"]
    assert _suivants("Bilan du lot") == ["Journaliser le bilan"]


def test_un_seul_second_essai():
    assert _entrees("Nouvel essai ?") == [("Échec technique ?", 1, 0)]
    assert _entrees("Rassembler les brouillons") == [("Nouvel essai ?", 1, 0), ("Échec du second essai ?", 1, 1)]


def test_rassembler_en_ajout():
    n = _noeud("Rassembler les brouillons")
    assert n["type"] == "n8n-nodes-base.merge" and n["typeVersion"] == 3
    assert n["parameters"].get("mode", "append") == "append"


def test_lot_reserve_parmi_les_analyses_sans_donnee_inutile():
    q = _noeud("Réserver un lot")["parameters"]["query"]
    assert "reserver_lot('analyse', $1)" in q
    for colonne in ("dirigeant_prenom", "offre", "activite", "opportunite", "citation", "expediteur_prenom",
                    "expediteur_nom", "expediteur_site"):
        assert colonne in q
    for colonne in ("email", "dirigeant_nom", "telephone", "markdown", "r.*", "siren"):
        assert colonne not in q
    assert "lot" in _noeud("Réserver un lot")["parameters"]["options"]["queryReplacement"]


@pytest.mark.parametrize("noeud, erreur", [("Rédiger (Claude)", "Signaler l'échec (WF-98)"),
                                           ("Rédiger à nouveau (Claude)", "Signaler l'échec du second essai (WF-98)")])
def test_appels_claude(noeud, erreur):
    n = _noeud(noeud)
    p = n["parameters"]
    assert (p["method"], p["url"]) == ("POST", "https://api.anthropic.com/v1/messages")
    assert n["credentials"]["httpHeaderAuth"]["name"] == "Claude"
    assert (p["authentication"], p["genericAuthType"]) == ("genericCredentialType", "httpHeaderAuth")
    entetes = {h["name"]: h["value"] for h in p["headerParameters"]["parameters"]}
    assert entetes == {"anthropic-version": "2026-10-21"}
    assert p["jsonBody"] == "={{ JSON.stringify($json.requete) }}"
    assert n["onError"] == "continueErrorOutput"
    assert _suivants(noeud, sortie=1) == [erreur]


@pytest.mark.parametrize("noeud", ["Échec technique ?", "Échec du second essai ?"])
def test_aiguillage_sur_l_echec(noeud):
    c = _noeud(noeud)["parameters"]["conditions"]["conditions"][0]
    assert c["leftValue"] == "={{ $json.echec }}" and c["operator"]["operation"] == "exists"


def test_aiguillage_sur_le_nouvel_essai():
    c = _noeud("Nouvel essai ?")["parameters"]["conditions"]["conditions"][0]
    assert c["leftValue"] == "={{ $json.nouvel_essai }}"
    assert (c["operator"]["type"], c["operator"]["operation"]) == ("boolean", "true")


def test_enregistrement_parametre():
    p = _noeud("Enregistrer le brouillon")["parameters"]
    assert "enregistrer_brouillon($1::uuid, $2::jsonb, nullif($3, ''))" in p["query"]
    assert p["options"]["queryBatching"] == "independently"
    remplacement = p["options"]["queryReplacement"]
    assert "$json.prospect_id" in remplacement and "$json.raison_ecart" in remplacement
    for champ in ("objet", "corps", "modele", "prompt_version", "tokens_entree", "tokens_sortie", "controles_rates"):
        assert champ in remplacement


def test_bilan_journalise():
    q = _noeud("Journaliser le bilan")["parameters"]["query"]
    assert "'WF-06'" in q and "insert into evenements" in q and "tokens_entree" in q


@pytest.mark.parametrize("noeud, prospect", [
    ("Signaler l'échec (WF-98)", "={{ $('Préparer la requête').item.json.prospect_id }}"),
    ("Signaler l'échec du second essai (WF-98)", "={{ $('Préparer le second essai').item.json.prospect_id }}"),
    ("Signaler l'échec de la rédaction (WF-98)", "={{ $json.prospect_id }}"),
])
def test_appels_wf98(noeud, prospect):
    n = _noeud(noeud)
    assert n["type"] == "n8n-nodes-base.executeWorkflow"
    assert n["parameters"]["workflowId"]["value"] == "WF-98 Échec prospect"
    valeurs = n["parameters"]["workflowInputs"]["value"]
    assert valeurs["prospect_id"] == prospect
    assert valeurs["workflow"] == "WF-06"
    assert ".slice(0, 500)" in valeurs["message"]


def test_aucun_envoi_dans_wf06():
    types = {n["type"] for n in _wf()["nodes"]}
    assert not {"n8n-nodes-base.emailSend", "n8n-nodes-base.telegram", "n8n-nodes-base.gmail"} & types


def test_cle_d_api_jamais_dans_le_workflow():
    texte = FICHIER.read_text(encoding="utf-8")
    assert "x-api-key" not in texte.lower() and "sk-ant" not in texte
