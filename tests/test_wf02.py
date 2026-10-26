"""WF-02 Identification : code des nœuds (exécuté avec Node) et branchements.

SIREN fictifs valides au sens de Luhn : 123456782, 111111118. Invalide : 123456789.
"""
import json
import shutil
from pathlib import Path

import pytest

from n8n_code import executer_par_item, executer_pour_tous

FICHIER = Path(__file__).resolve().parent.parent / "n8n" / "workflows" / "wf-02-identification.json"
PROSPECT = {"id": "p-1", "site_url": "https://www.cabinet.test/", "nom_entreprise": "Cabinet Fictif - Expert-comptable à Meaux",
            "code_postal": "77100"}

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node absent")


def _wf():
    return json.loads(FICHIER.read_text(encoding="utf-8"))


def _noeud(nom):
    return next(n for n in _wf()["nodes"] if n["name"] == nom)


def _code(nom):
    noeud = _noeud(nom)
    return noeud["parameters"]["jsCode"]


# --- Choisir la page légale ------------------------------------------------------------------------------------

def _page(links):
    return executer_par_item(_code("Choisir la page légale"), {"success": True, "links": links},
                             {"Réserver un lot": PROSPECT})


def test_page_mentions_legales_choisie():
    sortie = _page(["https://www.cabinet.test/", "https://www.cabinet.test/mentions-legales", "https://www.cabinet.test/cgv"])
    assert sortie == {"prospect_id": "p-1", "page_url": "https://www.cabinet.test/mentions-legales", "page_legale": True}


@pytest.mark.parametrize("lien", ["https://c.test/legal-notice", "https://c.test/CGV.html", "https://c.test/cgu",
                                  "https://c.test/Mentions-Legales/"])
def test_mots_reconnus(lien):
    assert _page(["https://c.test/equipe", lien])["page_url"] == lien


def test_liens_au_format_objet_de_l_api_v2():
    sortie = _page([{"url": "https://www.cabinet.test/"}, {"url": "https://www.cabinet.test/mentions", "title": "Mentions"}])
    assert sortie["page_url"] == "https://www.cabinet.test/mentions"


@pytest.mark.parametrize("links", [[], None, ["https://www.cabinet.test/equipe"]])
def test_accueil_a_defaut(links):
    sortie = _page(links)
    assert (sortie["page_url"], sortie["page_legale"]) == ("https://www.cabinet.test/", False)


@pytest.mark.parametrize("piege", [
    "https://c.test/blog/fiche-de-paie-mentions-obligatoires",   # vu le 21/10
    "https://c.test/en/our-services/legal-and-consulting",       # vu le 21/10
])
def test_article_ou_service_pas_pris_pour_page_legale(piege):
    assert _page([piege])["page_legale"] is False


def test_mentions_legales_preferees_aux_cgv_quel_que_soit_l_ordre():
    sortie = _page(["https://c.test/cgv", "https://c.test/conditions-generales", "https://c.test/mentions-l%C3%A9gales"])
    assert sortie["page_url"] == "https://c.test/mentions-l%C3%A9gales"


@pytest.mark.parametrize("lien", ["https://c.test/copie-de-cgu", "https://c.test/informations-legales",
                                  "https://c.test/conditions-generales-de-vente", "https://c.test/legal"])
def test_autres_pages_legales_reconnues(lien):
    assert _page(["https://c.test/equipe", lien])["page_url"] == lien


def test_accueil_du_domaine_plutot_que_la_page_google():
    """Essai du 21/10 : la fiche Google pointe vers une page d'atterrissage avec paramètres de suivi."""
    prospect = {**PROSPECT, "site_url": "https://www.cabinet.test/g-expert-comptable-meaux/?utm_source=GMB"}
    sortie = executer_par_item(_code("Choisir la page légale"), {"links": []}, {"Réserver un lot": prospect})
    assert sortie["page_url"] == "https://www.cabinet.test/"


def test_plan_du_site_sans_filtre_de_recherche():
    """Essai du 21/10 : avec « search », Firecrawl ne rendait parfois qu'un lien. On trie nous-mêmes."""
    corps = _noeud("Plan du site (Firecrawl)")["parameters"]["jsonBody"]
    assert "search" not in corps and '"limit"' in corps


# --- Extraire le SIREN -----------------------------------------------------------------------------------------

def _siren(markdown):
    return executer_par_item(_code("Extraire le SIREN"), {"success": True, "data": {"markdown": markdown}},
                             {"Réserver un lot": PROSPECT})


@pytest.mark.parametrize("texte", [
    "SIREN : 123 456 782",
    "Siren 123456782 – capital de 10 000 €",
    "SIRET : 123 456 782 00015",
    "SIRET 12345678200015",
    "Immatriculée au RCS de Meaux sous le numéro B 123 456 782",
    "R.C.S. Meaux 123.456.782",
    "N° TVA intracommunautaire : FR 12 123456782",
    # forme vue le 21/10 (numéro remplacé) : le SIREN avant le mot RCS
    "SAS au capital de 4 000 euros – n°123 456 782 – RCS MEAUX",
    "RCS Meaux 123 456 782",
])
def test_siren_trouve(texte):
    assert _siren(f"# Mentions légales\n\nCabinet Fictif SAS. {texte}. Tél. 01 23 45 67 89")["siren"] == "123456782"


@pytest.mark.parametrize("texte", [
    "SIREN : 123 456 789",          # clé de Luhn fausse
    "Téléphone : 01 64 33 12 12",   # aucun mot clé
    "123456782",                    # nombre seul, sans mot clé
    "",
])
def test_siren_absent(texte):
    assert _siren(texte)["siren"] is None


@pytest.mark.parametrize("texte", [
    "Elle est immatriculée au registre du commerce et des sociétés de Paris sous le numéro 123 456 782.",  # vu le 21/10
    "Registre du Commerce et des Sociétés : 123456782",
])
def test_registre_du_commerce_en_toutes_lettres(texte):
    assert _siren(texte)["siren"] == "123456782"


def test_siren_de_l_agence_web_ignore():
    """Vu le 21/10 : « Site réalisé et hébergé par l'agence … Siret : … » donnait le dirigeant de l'agence."""
    texte = ("# Mentions Légales\n\nSite réalisé et hébergé par l'agence Fictive Web\n\nSARL au capital de 7.500 euros"
             "\n\nSiret : 111 111 118 00027\n\nRCS : Versailles B 111 111 118")
    assert _siren(texte)["siren"] is None


def test_siren_du_cabinet_garde_avant_celui_de_l_hebergeur():
    texte = ("Cabinet Fictif, SIREN 123 456 782.\n\n## Hébergement\n\nHébergeur : Fictif Cloud SAS, RCS Lille 111 111 118")
    assert _siren(texte)["siren"] == "123456782"


def test_premier_siren_valide_retenu():
    assert _siren("SIREN 123 456 789. Notre SIRET : 111 111 118 00011")["siren"] == "111111118"


def test_sortie_prepare_le_plan_b():
    sortie = _siren("rien")
    assert sortie == {"prospect_id": "p-1", "siren": None, "nom_recherche": "Fictif", "code_postal": "77100"}


@pytest.mark.parametrize("nom, attendu", [
    ("Cabinet Fictif - Expert-comptable à Meaux", "Fictif"),
    ("Fictif Conseil, Cabinet Comptable Meaux (77)", "Fictif"),
    ("Fictif Audit | Expertise comptable", "Fictif"),
    ("Cabinet d'Expertise Comptable Fictif", "Fictif"),
    ("SARL Fictif & Associés", "Fictif"),
    ("Expert-Comptable Fictif-Durand", "Fictif Durand"),
    ("Cabinet Comptable", "Cabinet Comptable"),  # rien de distinctif : le nom entier, faute de mieux
])
def test_nom_de_recherche_nettoye(nom, attendu):
    """L'API cherche tous les mots de q (essai du 26/10 : un mot absent du nom légal, et plus aucun résultat).
    On ne garde donc que les mots distinctifs : ni « cabinet », ni « expertise comptable », ni forme juridique."""
    sortie = executer_par_item(_code("Extraire le SIREN"), {"data": {"markdown": ""}},
                               {"Réserver un lot": {**PROSPECT, "nom_entreprise": nom}})
    assert sortie["nom_recherche"] == attendu


def _siren_statut(statut):
    page = {"success": True, "data": {"markdown": "# Site en maintenance", "metadata": {"statusCode": statut}}}
    return executer_par_item(_code("Extraire le SIREN"), page, {"Réserver un lot": PROSPECT})


@pytest.mark.parametrize("statut", [500, 502, 503])
def test_erreur_serveur_part_vers_wf98(statut):
    """Essai du 21/10 : quatre sites « en maintenance » (503) avaient été écartés pour de bon."""
    with pytest.raises(RuntimeError, match=f"page illisible \\(HTTP {statut}\\)"):
        _siren_statut(statut)


@pytest.mark.parametrize("statut", [200, 403, 404, None])
def test_page_refusee_ou_normale_continue(statut):
    """Une page refusée (4xx) ne reviendra pas : on passe au plan B sans attendre."""
    assert _siren_statut(statut)["siren"] is None


def test_page_vide_ou_erreur_firecrawl():
    sortie = executer_par_item(_code("Extraire le SIREN"), {"success": False}, {"Réserver un lot": PROSPECT})
    assert sortie["siren"] is None


# --- Choisir l'entreprise et le dirigeant ----------------------------------------------------------------------

def _entreprise(siren="123456782", etat="A", dirigeants=None, naf="69.20Z", nom="CABINET FICTIF", cp=None,
                etablissements=None):
    return {"siren": siren, "nom_complet": nom, "etat_administratif": etat, "activite_principale": naf,
            "siege": {"code_postal": cp or "75001"}, "matching_etablissements": etablissements or [],
            "dirigeants": dirigeants if dirigeants is not None else [
                {"type_dirigeant": "personne morale", "siren": "111111118", "denomination": "HOLDING FICTIVE"},
                {"type_dirigeant": "personne physique", "nom": "MARTIN-DURAND", "prenoms": "JEANNE MARIE",
                 "qualite": "Président de SAS"},
            ]}


def _choisir(resultats, siren="123456782", nom="Fictif"):
    demande = {"prospect_id": "p-1", "siren": siren, "nom_recherche": nom, "code_postal": "77100"}
    return executer_par_item(_code("Choisir l'entreprise et le dirigeant"), {"results": resultats},
                             {"Extraire le SIREN": demande})


def test_dirigeant_personne_physique():
    assert _choisir([_entreprise()]) == {"prospect_id": "p-1", "siren": "123456782", "dirigeant_prenom": "Jeanne",
                                         "dirigeant_nom": "Martin-Durand", "raison_ecart": None}


def test_siren_exact_parmi_plusieurs_resultats():
    sortie = _choisir([_entreprise("111111118"), _entreprise("123456782")])
    assert sortie["siren"] == "123456782" and sortie["raison_ecart"] is None


def test_siren_absent_des_resultats():
    assert _choisir([_entreprise("111111118")])["raison_ecart"] == "siren_introuvable"


def test_entreprise_fermee():
    sortie = _choisir([_entreprise(etat="C")])
    assert (sortie["raison_ecart"], sortie["siren"]) == ("entreprise_fermee", "123456782")


def test_que_des_personnes_morales():
    sortie = _choisir([_entreprise(dirigeants=[{"type_dirigeant": "personne morale", "denomination": "HOLDING"}])])
    assert sortie["raison_ecart"] == "dirigeant_personne_morale"


def test_personne_physique_sans_prenom_ignoree():
    dirigeants = [{"type_dirigeant": "personne physique", "nom": "MARTIN", "prenoms": None}]
    assert _choisir([_entreprise(dirigeants=dirigeants)])["raison_ecart"] == "dirigeant_personne_morale"


def test_plan_b_resultat_unique_retenu():
    sortie = _choisir([_entreprise()], siren=None)
    assert (sortie["siren"], sortie["raison_ecart"]) == ("123456782", None)


def test_plan_b_plusieurs_resultats_ecarte():
    assert _choisir([_entreprise(), _entreprise("111111118")], siren=None)["raison_ecart"] == "siren_introuvable"


@pytest.mark.parametrize("naf", ["62.02A", "43.21A", "66.19B", None])
def test_entreprise_hors_activite_comptable_ecartee(naf):
    """Vu le 21/10 : une agence web, un électricien et un gestionnaire de patrimoine passaient pour des cabinets."""
    sortie = _choisir([_entreprise(naf=naf)])
    assert (sortie["raison_ecart"], sortie["siren"], sortie["dirigeant_prenom"]) == ("hors_cible", "123456782", None)


def test_plan_b_ne_compte_que_les_cabinets_comptables():
    sortie = _choisir([_entreprise(), _entreprise("111111118", naf="62.02A")], siren=None)
    assert (sortie["siren"], sortie["raison_ecart"]) == ("123456782", None)


def test_aucun_resultat():
    assert _choisir([])["raison_ecart"] == "siren_introuvable"


# Plan B : départage par le nom puis par le code postal ; un seul gagnant net, sinon écart.

def test_plan_b_departage_par_le_nom():
    sortie = _choisir([_entreprise("111111118", nom="AUTRE CABINET COMPTABLE"), _entreprise()], siren=None)
    assert (sortie["siren"], sortie["raison_ecart"]) == ("123456782", None)


def test_plan_b_nom_normalise_casse_accents_forme_juridique():
    sortie = _choisir([_entreprise("111111118", nom="AUTRE"), _entreprise(nom="SARL FICTIF ETUDES (FICTIF ETUDES)")],
                      siren=None, nom="Fictif Études")
    assert sortie["siren"] == "123456782"


def test_plan_b_nom_commercial_de_l_etablissement():
    etablissements = [{"code_postal": "77100", "liste_enseignes": ["FICTIF"], "nom_commercial": None}]
    sortie = _choisir([_entreprise("111111118", nom="AUTRE"), _entreprise(nom="SELARL XYZ", etablissements=etablissements)],
                      siren=None)
    assert sortie["siren"] == "123456782"


def test_plan_b_nom_du_dirigeant():
    """« Cabinet Jeanne Martin-Durand » : l'API trouve aussi par le nom des dirigeants."""
    autre = _entreprise("111111118", nom="AUTRE", dirigeants=[
        {"type_dirigeant": "personne physique", "nom": "MARTIN", "prenoms": "PAUL", "qualite": "Gérant"}])
    sortie = _choisir([autre, _entreprise(nom="SELARL XYZ")], siren=None, nom="Jeanne Martin-Durand")
    assert sortie["siren"] == "123456782"


def test_plan_b_nom_colle():
    sortie = _choisir([_entreprise(nom="WELINKFICTIF"), _entreprise("111111118", nom="AUTRE")], siren=None,
                      nom="We Link Fictif")
    assert sortie["siren"] == "123456782"


def test_plan_b_deux_noms_concordants_departages_par_code_postal():
    sortie = _choisir([_entreprise("111111118", nom="FICTIF CONSEIL", cp="94000"), _entreprise(nom="FICTIF", cp="77100")],
                      siren=None)
    assert (sortie["siren"], sortie["raison_ecart"]) == ("123456782", None)


def test_plan_b_code_postal_d_un_etablissement_secondaire():
    etablissements = [{"code_postal": "77100", "liste_enseignes": None}]
    sortie = _choisir([_entreprise("111111118", nom="FICTIF AUDIT"), _entreprise(nom="FICTIF", etablissements=etablissements)],
                      siren=None)
    assert sortie["siren"] == "123456782"


def test_plan_b_deux_homonymes_dans_le_meme_code_postal_ecartes():
    sortie = _choisir([_entreprise("111111118", nom="FICTIF CONSEIL", cp="77100"), _entreprise(nom="FICTIF", cp="77100")],
                      siren=None)
    assert (sortie["siren"], sortie["raison_ecart"]) == (None, "siren_introuvable")


def test_plan_b_nom_partiel_ne_suffit_pas():
    sortie = _choisir([_entreprise("111111118", nom="FICTIF"), _entreprise(nom="DURAND CONSEIL")], siren=None,
                      nom="Fictif Durand")
    assert sortie["raison_ecart"] == "siren_introuvable"


def test_plan_b_resultat_unique_sans_nom_concordant_ecarte():
    """Résultat unique mais d'un autre nom (vu le 21/10 : un site rapproché d'un cabinet au nom sans rapport)."""
    sortie = _choisir([_entreprise(nom="AUTRE CABINET")], siren=None)
    assert (sortie["siren"], sortie["raison_ecart"]) == (None, "siren_introuvable")


def test_plan_b_mot_contenu_dans_un_autre_ne_compte_pas():
    assert _choisir([_entreprise(nom="FICTIFOR")], siren=None)["raison_ecart"] == "siren_introuvable"


# Forme réelle d'un résultat de l'API Recherche d'entreprises (champs relevés le 26/10, valeurs fictives).
def _resultat_api(siren="123456782", nom="FICTIF CONSEIL", sigle=None, enseignes=None, etat="A"):
    etablissement = {"siret": siren + "00011", "code_postal": "77100", "libelle_commune": "MEAUX",
                     "adresse": "1 RUE DE LA GARE 77100 MEAUX", "nom_commercial": None, "liste_enseignes": enseignes,
                     "etat_administratif": etat, "est_siege": True, "activite_principale": "69.20Z"}
    return {"siren": siren, "nom_complet": f"{nom} ({sigle})" if sigle else nom, "nom_raison_sociale": nom,
            "sigle": sigle, "etat_administratif": etat, "activite_principale": "69.20Z", "siege": etablissement,
            "matching_etablissements": [etablissement], "nombre_etablissements": 1,
            "dirigeants": [{"type_dirigeant": "personne physique", "nom": "MARTIN", "prenoms": "JEANNE",
                            "qualite": "Gérant"}]}


def test_plan_b_ville_du_nom_google_trouvee_dans_l_adresse():
    """Essai du 26/10 : « Fictif Meaux » sur Google Maps. L'API trouve le cabinet parce que « Meaux » est dans son
    adresse, mais le nom légal ne contient que « FICTIF » : le cabinet était écarté (3 fiches sur 14)."""
    sortie = _choisir([_resultat_api()], siren=None, nom="Fictif Meaux")
    assert (sortie["siren"], sortie["raison_ecart"]) == ("123456782", None)


def test_plan_b_ville_seule_ne_suffit_pas():
    sortie = _choisir([_resultat_api(nom="AUTRE CABINET")], siren=None, nom="Fictif Meaux")
    assert (sortie["siren"], sortie["raison_ecart"]) == (None, "siren_introuvable")


def test_plan_b_mots_repartis_entre_sigle_et_enseigne():
    """Essai du 26/10 : un mot dans le sigle, l'autre dans l'enseigne ; aucun nom seul ne les avait tous."""
    sortie = _choisir([_resultat_api(nom="SOCIETE XYZ", sigle="FICTIF", enseignes=["DURAND EXPERTISE"])],
                      siren=None, nom="Durand Fictif")
    assert (sortie["siren"], sortie["raison_ecart"]) == ("123456782", None)


def test_plan_b_homonymes_fermes_ignores():
    """Essai du 26/10 : un cabinet actif et deux anciennes sociétés fermées du même nom, au même code postal."""
    resultats = [_resultat_api("111111118", etat="C"), _resultat_api(), _resultat_api("222222226", etat="C")]
    sortie = _choisir(resultats, siren=None)
    assert (sortie["siren"], sortie["raison_ecart"]) == ("123456782", None)


# --- Bilan du lot ----------------------------------------------------------------------------------------------

def test_bilan_compte_identifies_et_ecartes():
    sortie = executer_pour_tous(_code("Bilan du lot"),
                                [{"statut": "identifie"}, {"statut": "ecarte"}, {"statut": "identifie"}, {"statut": None}])
    assert sortie == [{"identifies": 2, "ecartes": 1, "inchanges": 1}]


# --- Branchements et réglages ----------------------------------------------------------------------------------

def _suivants(nom, sortie=0):
    sorties = _wf()["connections"].get(nom, {}).get("main", [])
    return [c["node"] for c in sorties[sortie]] if len(sorties) > sortie else []


def test_chaine_principale():
    chaine = ["Appel par l'orchestrateur", "Réserver un lot", "Plan du site (Firecrawl)", "Choisir la page légale",
              "Lire la page (Firecrawl)", "Extraire le SIREN", "Recherche d'entreprises",
              "Choisir l'entreprise et le dirigeant", "Enregistrer l'identification", "Bilan du lot",
              "Journaliser le bilan"]
    for a, b in zip(chaine, chaine[1:]):
        assert _suivants(a) == [b], a


@pytest.mark.parametrize("noeud", ["Plan du site (Firecrawl)", "Lire la page (Firecrawl)", "Extraire le SIREN",
                                   "Recherche d'entreprises"])
def test_erreur_http_vers_wf98(noeud):
    assert _noeud(noeud)["onError"] == "continueErrorOutput"
    assert _suivants(noeud, sortie=1) == ["Signaler l'échec (WF-98)"]


def test_appel_wf98_par_nom_avec_le_prospect():
    noeud = _noeud("Signaler l'échec (WF-98)")
    assert noeud["type"] == "n8n-nodes-base.executeWorkflow"
    assert noeud["parameters"]["workflowId"]["value"] == "WF-98 Échec prospect"
    valeurs = noeud["parameters"]["workflowInputs"]["value"]
    assert valeurs["prospect_id"] == "={{ $('Réserver un lot').item.json.id }}"
    assert valeurs["workflow"] == "WF-02"
    assert "error" in valeurs["message"]


def test_lot_reserve_parmi_les_nouveaux():
    p = _noeud("Réserver un lot")["parameters"]
    assert "reserver_lot('nouveau', $1)" in p["query"]
    assert "lot" in p["options"]["queryReplacement"]


def test_firecrawl_pied_de_page_compris():
    corps = _noeud("Lire la page (Firecrawl)")["parameters"]["jsonBody"]
    assert '"onlyMainContent": false' in corps and "markdown" in corps


@pytest.mark.parametrize("noeud", ["Plan du site (Firecrawl)", "Lire la page (Firecrawl)"])
def test_firecrawl_credential_et_cadence(noeud):
    n = _noeud(noeud)
    assert n["credentials"]["httpHeaderAuth"]["name"] == "Firecrawl"
    assert n["parameters"]["url"].startswith("https://api.firecrawl.dev/")
    lot = n["parameters"]["options"]["batching"]["batch"]
    assert lot["batchSize"] == 1 and lot["batchInterval"] >= 6000  # offre gratuite : 10 requêtes par minute


def test_recherche_entreprises_siren_ou_nom_et_code_postal():
    n = _noeud("Recherche d'entreprises")
    url = n["parameters"]["url"]
    assert url.startswith("={{ 'https://recherche-entreprises.api.gouv.fr/search?")
    assert "encodeURIComponent" in url and "code_postal" in url and "$json.siren" in url
    # plan B : seuls les cabinets comptables, pour qu'un homonyme d'un autre métier n'occupe pas la page de résultats
    assert "activite_principale=69.20Z" in url
    assert "credentials" not in n  # API publique, sans clé
    assert n["parameters"]["options"]["batching"]["batch"]["batchInterval"] >= 150  # 7 requêtes par seconde au plus


def test_enregistrement_par_enregistrer_identification():
    p = _noeud("Enregistrer l'identification")["parameters"]
    assert "enregistrer_identification($1::uuid" in p["query"]
    assert p["options"]["queryBatching"] == "independently"
