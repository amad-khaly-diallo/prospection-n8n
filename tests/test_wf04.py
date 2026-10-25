"""WF-04 Scraping : code des nœuds (exécuté avec Node) et branchements (plan docs/plans/2026-10-25-wf04-scraping.md)."""
import json
import shutil
from pathlib import Path

import pytest

from n8n_code import executer_par_item, executer_pour_tous

FICHIER = Path(__file__).resolve().parent.parent / "n8n" / "workflows" / "wf-04-scraping.json"
PROSPECT = {"id": "p-1", "domaine": "cabinet.test", "site_url": "https://www.cabinet.test/g-expert-meaux/?utm_source=GMB"}
ACCUEIL = "https://www.cabinet.test/"

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node absent")


def _wf():
    return json.loads(FICHIER.read_text(encoding="utf-8"))


def _noeud(nom):
    return next(n for n in _wf()["nodes"] if n["name"] == nom)


def _code(nom):
    return _noeud(nom)["parameters"]["jsCode"]


# --- Choisir les pages -----------------------------------------------------------------------------------------

def _pages(links, prospect=PROSPECT):
    sortie = executer_par_item(_code("Choisir les pages"), {"success": True, "links": links},
                               {"Réserver un lot": prospect})
    assert sortie["prospect_id"] == prospect["id"]
    assert all(p["prospect_id"] == prospect["id"] for p in sortie["pages"])
    return [(p["ordre"], p["page_url"]) for p in sortie["pages"]]


def test_accueil_services_et_presentation():
    liens = ["https://www.cabinet.test/", "https://www.cabinet.test/nos-services", "https://www.cabinet.test/contact",
             "https://www.cabinet.test/a-propos"]
    assert _pages(liens) == [(0, ACCUEIL), (1, "https://www.cabinet.test/nos-services"),
                             (2, "https://www.cabinet.test/a-propos")]


def test_accueil_seul_a_defaut():
    """L'accueil du domaine, pas la page d'atterrissage Google avec ses paramètres de suivi."""
    assert _pages([]) == [(0, ACCUEIL)]
    assert _pages(None) == [(0, ACCUEIL)]


def test_liens_au_format_objet_de_l_api_v2():
    liens = [{"url": "https://www.cabinet.test/prestations", "title": "Prestations"}]
    assert _pages(liens) == [(0, ACCUEIL), (1, "https://www.cabinet.test/prestations")]


@pytest.mark.parametrize("lien", ["https://www.cabinet.test/qui-sommes-nous", "https://www.cabinet.test/notre-equipe",
                                  "https://www.cabinet.test/l-%C3%A9quipe", "https://www.cabinet.test/cabinet/a-propos/"])
def test_pages_de_presentation_reconnues(lien):
    assert _pages([lien]) == [(0, ACCUEIL), (2, lien)]


@pytest.mark.parametrize("lien", ["https://www.cabinet.test/services/", "https://www.cabinet.test/nos-prestations",
                                  "https://www.cabinet.test/notre-offre"])
def test_pages_de_services_reconnues(lien):
    assert _pages([lien]) == [(0, ACCUEIL), (1, lien)]


def test_services_preferes_aux_offres_d_emploi():
    liens = ["https://www.cabinet.test/offres-emploi", "https://www.cabinet.test/expertise/nos-services-comptables"]
    assert _pages(liens)[1] == (1, "https://www.cabinet.test/expertise/nos-services-comptables")


def test_chemin_le_plus_court_a_motif_egal():
    liens = ["https://www.cabinet.test/blog/2024/nos-services-pour-les-sci", "https://www.cabinet.test/services"]
    assert _pages(liens)[1] == (1, "https://www.cabinet.test/services")


def test_liens_d_un_autre_domaine_ignores():
    liens = ["https://agence-web.test/services", "https://www.facebook.com/cabinet/about"]
    assert _pages(liens) == [(0, ACCUEIL)]


def test_sous_domaine_du_meme_site_accepte():
    assert _pages(["https://cabinet.test/services"]) == [(0, ACCUEIL), (1, "https://cabinet.test/services")]


def test_fichiers_ignores():
    liens = ["https://www.cabinet.test/plaquette-services.pdf", "https://www.cabinet.test/equipe.jpg"]
    assert _pages(liens) == [(0, ACCUEIL)]


def test_pas_de_doublon_ni_de_parametres():
    liens = ["https://www.cabinet.test/", "https://www.cabinet.test/?lang=fr", "https://www.cabinet.test/a-propos#equipe"]
    assert _pages(liens) == [(0, ACCUEIL), (2, "https://www.cabinet.test/a-propos")]


def test_une_meme_page_ne_sert_qu_une_fois():
    """Une page « services-et-equipe » ne compte que pour les services."""
    assert _pages(["https://www.cabinet.test/services-et-equipe"]) == [(0, ACCUEIL),
                                                                    (1, "https://www.cabinet.test/services-et-equipe")]


@pytest.mark.parametrize("liens, services, presentation", [
    # Formes vues sur les sites réels du 25/10 (chemins seuls, noms de cabinet remplacés)
    (["/blog", "/le-cabinet", "/tpe-pme", "/expertise-comptable-a-meaux"], "/expertise-comptable-a-meaux", "/le-cabinet"),
    (["/comptabilite", "/qui-sommes-nous", "/consolidation-et-reporting/loffre-ifrs"], "/comptabilite", "/qui-sommes-nous"),
    (["/contact", "/votre-comptabilit%C3%A9-online"], "/votre-comptabilit%C3%A9-online", None),
    (["/expertises", "/cabinet-fictif", "/secteurs/pme-tpe", "/hello-world"], "/expertises", "/cabinet-fictif"),
    (["/nos-missions", "/notre-histoire"], "/nos-missions", "/notre-histoire"),
])
def test_formes_des_sites_reels(liens, services, presentation):
    attendu = [(0, ACCUEIL)] + [(o, "https://www.cabinet.test" + c) for o, c in ((1, services), (2, presentation)) if c]
    assert _pages(["https://www.cabinet.test" + c for c in liens]) == attendu


def test_rubrique_de_premier_niveau_preferee_a_une_page_profonde():
    liens = ["https://www.cabinet.test/consolidation/loffre-ifrs", "https://www.cabinet.test/comptabilite"]
    assert _pages(liens)[1] == (1, "https://www.cabinet.test/comptabilite")


@pytest.mark.parametrize("piege", [
    "/blog/nos-services-en-2026", "/actualites/mission-sociale", "/category/expertise", "/cat/le-cabinet",
    "/author/cabinet", "/tag/services", "/wp-content/uploads/services", "/blog/page/2/services",
    # article de blog publié à la racine (vu le 25/10) : titre long
    "/quelles-sont-les-missions-de-l-expert-comptable-pour-une-sci-en-2026-et-comment-les-choisir",
])
def test_blog_categories_et_articles_ignores(piege):
    assert _pages(["https://www.cabinet.test" + piege]) == [(0, ACCUEIL)]


def test_trois_pages_au_plus():
    liens = [f"https://www.cabinet.test/{chemin}" for chemin in
             ("services", "prestations", "offre", "a-propos", "equipe", "qui-sommes-nous")]
    assert len(_pages(liens)) == 3


# --- Assembler le site -----------------------------------------------------------------------------------------

TEXTE = "Le cabinet accompagne les artisans et commerçants de Seine-et-Marne depuis vingt ans. " * 8  # ~700 caractères


def _page(pid, url, ordre):
    return {"prospect_id": pid, "page_url": url, "ordre": ordre}


def _reponse(markdown=TEXTE, statut=200):
    return {"success": True, "data": {"markdown": markdown, "metadata": {"statusCode": statut, "sourceURL": "x"}}}


def _assembler(pages, reponses):
    return executer_pour_tous(_code("Assembler le site"), reponses, {"Découper en pages": pages})


def test_pages_assemblees_dans_l_ordre_avec_leur_en_tete():
    pages = [_page("p-1", "https://c.test/", 0), _page("p-1", "https://c.test/services", 1),
             _page("p-1", "https://c.test/equipe", 2)]
    (sortie,) = _assembler(pages, [_reponse("Accueil. " + TEXTE), _reponse("Services."), _reponse("Équipe.")])
    assert sortie["raison_ecart"] is None and "echec" not in sortie
    md = sortie["markdown_source"]
    assert md.startswith("--- PAGE : https://c.test/ ---\n")
    assert md.index("--- PAGE : https://c.test/services ---") < md.index("--- PAGE : https://c.test/equipe ---")
    assert "Services." in md and "Équipe." in md


def test_un_resultat_par_prospect_dans_l_ordre_du_lot():
    pages = [_page("p-1", "https://a.test/", 0), _page("p-1", "https://a.test/equipe", 2),
             _page("p-2", "https://b.test/", 0)]
    sortie = _assembler(pages, [_reponse(), _reponse(), _reponse()])
    assert [s["prospect_id"] for s in sortie] == ["p-1", "p-2"]
    assert "https://b.test/" not in sortie[0]["markdown_source"]


def test_tronque_a_15000_caracteres():
    pages = [_page("p-1", "https://c.test/", 0), _page("p-1", "https://c.test/services", 1)]
    (sortie,) = _assembler(pages, [_reponse("a" * 12000), _reponse("b" * 12000)])
    assert len(sortie["markdown_source"]) == 15000


def test_chaque_page_a_sa_part_des_15000_caracteres():
    """Vu le 25/10 : un accueil de 15 000 caractères effaçait les pages de services et de présentation."""
    pages = [_page("p-1", "https://c.test/", 0), _page("p-1", "https://c.test/services", 1),
             _page("p-1", "https://c.test/equipe", 2)]
    (sortie,) = _assembler(pages, [_reponse("a" * 20000), _reponse("b" * 20000), _reponse("Notre équipe. " + TEXTE)])
    md = sortie["markdown_source"]
    assert len(md) <= 15000
    assert "--- PAGE : https://c.test/services ---" in md and "Notre équipe." in md
    assert md.count("b") > 4000


def test_page_seule_garde_tout_son_budget():
    (sortie,) = _assembler([_page("p-1", "https://c.test/", 0)], [_reponse("a" * 20000)])
    assert len(sortie["markdown_source"]) == 15000


def test_contenu_insuffisant_sous_500_caracteres_utiles():
    """Les liens, images et symboles Markdown ne comptent pas comme texte utile."""
    bruit = "[![logo](https://c.test/logo-tres-long-pour-gonfler-la-taille.png)](https://c.test/) ## ** | --- " * 20
    (sortie,) = _assembler([_page("p-1", "https://c.test/", 0)], [_reponse(bruit + "Bienvenue au cabinet.")])
    assert (sortie["raison_ecart"], sortie["markdown_source"]) == ("contenu_insuffisant", None)


def test_page_4xx_ignoree():
    pages = [_page("p-1", "https://c.test/", 0), _page("p-1", "https://c.test/services", 1)]
    (sortie,) = _assembler(pages, [_reponse(), _reponse("# 404 Page introuvable", 404)])
    assert sortie["raison_ecart"] is None
    assert "https://c.test/services" not in sortie["markdown_source"]


@pytest.mark.parametrize("reponse", [_reponse("# Forbidden", 403), _reponse(""), {"success": True, "data": {}}])
def test_site_inaccessible_sans_aucune_page_lisible(reponse):
    (sortie,) = _assembler([_page("p-1", "https://c.test/", 0)], [reponse])
    assert (sortie["raison_ecart"], sortie["markdown_source"]) == ("site_inaccessible", None)


def test_erreur_serveur_echec_technique():
    pages = [_page("p-1", "https://c.test/", 0), _page("p-1", "https://c.test/equipe", 2)]
    (sortie,) = _assembler(pages, [_reponse(), _reponse("# Site en maintenance", 503)])
    assert sortie["echec"].startswith("page illisible (HTTP 503) : https://c.test/equipe")
    assert sortie["markdown_source"] is None and sortie["raison_ecart"] is None


def test_erreur_firecrawl_echec_technique_sans_la_reponse_brute():
    erreur = {"error": {"message": "401 - Unauthorized", "description": "Invalid token", "credits_left": 0}}
    (sortie,) = _assembler([_page("p-1", "https://c.test/", 0)], [erreur])
    assert sortie["echec"].startswith("Firecrawl : 401 - Unauthorized")
    assert "credits_left" not in sortie["echec"] and "Invalid token" not in sortie["echec"]


def test_plusieurs_pages_en_echec_un_seul_echec_par_prospect():
    """Sinon un seul passage compterait 3 tentatives et écarterait le prospect d'un coup."""
    pages = [_page("p-1", f"https://c.test/{i}", i) for i in range(3)] + [_page("p-2", "https://b.test/", 0)]
    erreur = {"error": {"message": "timeout"}}
    sortie = _assembler(pages, [erreur, erreur, erreur, _reponse()])
    assert [(s["prospect_id"], "echec" in s) for s in sortie] == [("p-1", True), ("p-2", False)]


def test_message_d_echec_tronque():
    erreur = {"error": {"message": "x" * 2000}}
    (sortie,) = _assembler([_page("p-1", "https://c.test/", 0)], [erreur])
    assert len(sortie["echec"]) <= 500


def test_nombre_de_reponses_different_du_nombre_de_pages():
    """Mieux vaut planter (WF-99) que donner à un cabinet le site d'un autre."""
    with pytest.raises(RuntimeError, match="réponses"):
        _assembler([_page("p-1", "https://c.test/", 0)], [_reponse(), _reponse()])


# --- Bilan du lot ----------------------------------------------------------------------------------------------

def test_bilan_compte_scrapes_et_ecartes():
    sortie = executer_pour_tous(_code("Bilan du lot"),
                                [{"statut": "scrape"}, {"statut": "ecarte"}, {"statut": "scrape"}, {"statut": None}])
    assert sortie == [{"scrapes": 2, "ecartes": 1, "inchanges": 1}]


# --- Branchements et réglages ----------------------------------------------------------------------------------

def _suivants(nom, sortie=0):
    sorties = _wf()["connections"].get(nom, {}).get("main", [])
    return [c["node"] for c in sorties[sortie]] if len(sorties) > sortie else []


def test_chaine_principale():
    chaine = ["Appel par l'orchestrateur", "Réserver un lot", "Plan du site (Firecrawl)", "Choisir les pages",
              "Découper en pages", "Lire les pages (Firecrawl)", "Assembler le site", "Échec technique ?"]
    for a, b in zip(chaine, chaine[1:]):
        assert _suivants(a) == [b], a
    assert _suivants("Échec technique ?", 0) == ["Signaler l'échec du site (WF-98)"]
    assert _suivants("Échec technique ?", 1) == ["Enregistrer le scraping"]
    assert _suivants("Enregistrer le scraping") == ["Bilan du lot"]
    assert _suivants("Bilan du lot") == ["Journaliser le bilan"]


def test_lot_reserve_parmi_les_emails_ok():
    p = _noeud("Réserver un lot")["parameters"]
    assert "reserver_lot('email_ok', $1)" in p["query"]
    assert "lot" in p["options"]["queryReplacement"]


def test_plan_du_site_en_erreur_vers_wf98():
    assert _noeud("Plan du site (Firecrawl)")["onError"] == "continueErrorOutput"
    assert _suivants("Plan du site (Firecrawl)", sortie=1) == ["Signaler l'échec (WF-98)"]


def test_lecture_des_pages_garde_l_erreur_dans_le_flux():
    """Écart voulu avec les règles communes : les erreurs de page sont regroupées par prospect (plan, section 2)."""
    assert _noeud("Lire les pages (Firecrawl)")["onError"] == "continueRegularOutput"


def test_decoupage_d_un_item_par_page():
    n = _noeud("Découper en pages")
    assert n["type"] == "n8n-nodes-base.splitOut"
    assert n["parameters"]["fieldToSplitOut"] == "pages"


def test_firecrawl_contenu_principal_seulement():
    corps = _noeud("Lire les pages (Firecrawl)")["parameters"]["jsonBody"]
    assert '"onlyMainContent": true' in corps and "markdown" in corps and "$json.page_url" in corps


def test_plan_du_site_sans_filtre_de_recherche():
    corps = _noeud("Plan du site (Firecrawl)")["parameters"]["jsonBody"]
    assert "search" not in corps and '"limit"' in corps and "$json.site_url" in corps


@pytest.mark.parametrize("noeud", ["Plan du site (Firecrawl)", "Lire les pages (Firecrawl)"])
def test_firecrawl_credential_et_cadence(noeud):
    n = _noeud(noeud)
    assert n["credentials"]["httpHeaderAuth"]["name"] == "Firecrawl"
    assert n["parameters"]["url"].startswith("https://api.firecrawl.dev/v2/")
    lot = n["parameters"]["options"]["batching"]["batch"]
    assert lot["batchSize"] == 1 and lot["batchInterval"] >= 6000  # offre gratuite : 10 requêtes par minute


def test_aiguillage_sur_l_echec():
    condition = _noeud("Échec technique ?")["parameters"]["conditions"]["conditions"][0]
    assert condition["leftValue"] == "={{ $json.echec }}"
    assert condition["operator"]["operation"] == "exists"


def test_enregistrement_parametre():
    p = _noeud("Enregistrer le scraping")["parameters"]
    assert "enregistrer_scraping($1::uuid, nullif($2, ''), nullif($3, ''))" in p["query"]
    assert p["options"]["queryBatching"] == "independently"
    for champ in ("prospect_id", "markdown_source", "raison_ecart"):
        assert f"$json.{champ}" in p["options"]["queryReplacement"]


def test_bilan_journalise():
    p = _noeud("Journaliser le bilan")["parameters"]
    assert "'WF-04'" in p["query"] and "insert into evenements" in p["query"]


@pytest.mark.parametrize("noeud, prospect", [
    ("Signaler l'échec (WF-98)", "={{ $('Réserver un lot').item.json.id }}"),
    ("Signaler l'échec du site (WF-98)", "={{ $json.prospect_id }}"),
])
def test_appels_wf98(noeud, prospect):
    n = _noeud(noeud)
    assert n["type"] == "n8n-nodes-base.executeWorkflow"
    assert n["parameters"]["workflowId"]["value"] == "WF-98 Échec prospect"
    valeurs = n["parameters"]["workflowInputs"]["value"]
    assert valeurs["prospect_id"] == prospect
    assert valeurs["workflow"] == "WF-04"
    assert ".slice(0, 500)" in valeurs["message"]
