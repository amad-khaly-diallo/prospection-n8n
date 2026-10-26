"""WF-01 Sourcing : nœud Code de normalisation (exécuté avec Node) et branchements."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

FICHIER = Path(__file__).resolve().parent.parent / "n8n" / "workflows" / "wf-01-sourcing.json"
CAMPAGNE = {"id": "11111111-1111-1111-1111-111111111111", "requete_maps": "expert-comptable"}

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node absent")


def _wf():
    return json.loads(FICHIER.read_text(encoding="utf-8"))


def _noeud(nom):
    return next(n for n in _wf()["nodes"] if n["name"] == nom)


def _normaliser(fiches_apify):
    """Exécute le code du nœud comme n8n : $input.all() et $('nœud').first()."""
    code = _noeud("Normaliser les fiches")["parameters"]["jsCode"]
    programme = (
        f"const items = {json.dumps([{'json': f} for f in fiches_apify])};\n"
        f"const refs = {{'Lire la campagne active': {json.dumps(CAMPAGNE)}}};\n"
        "const $input = { all: () => items };\n"
        # Le bac à sable des nœuds Code de n8n 2.44 n'expose pas URL (essai du 21/10 : tout finissait en sans_site)
        "const URL = undefined, URLSearchParams = undefined;\n"
        "const $ = (nom) => ({ first: () => ({ json: refs[nom] }) });\n"
        f"const sortie = (function () {{\n{code}\n}})();\n"
        "console.log(JSON.stringify(sortie));\n"
    )
    resultat = subprocess.run(["node", "-e", programme], capture_output=True, text=True, check=True)
    (item,) = json.loads(resultat.stdout)
    return item["json"]


def _apify(n, **champs):
    return {"title": f"Cabinet fictif {n}", "placeId": f"place-{n}", "website": f"https://www.cabinet-{n}.test/",
            "phone": "01 00 00 00 00", "postalCode": "77100", "city": "Meaux", **champs}


def test_sortie_un_seul_item_avec_campagne_et_fiches():
    sortie = _normaliser([_apify(1), _apify(2)])
    assert sortie["campagne_id"] == CAMPAGNE["id"]
    assert len(sortie["fiches"]) == 2


def test_fiche_complete():
    (fiche,) = _normaliser([_apify(1)])["fiches"]
    assert fiche == {
        "place_id": "place-1", "nom_entreprise": "Cabinet fictif 1", "domaine": "cabinet-1.test",
        "site_url": "https://www.cabinet-1.test/", "telephone": "01 00 00 00 00", "code_postal": "77100",
        "ville": "Meaux", "raison_ecart": None,
    }


@pytest.mark.parametrize("site, domaine", [
    ("https://www.Cabinet-Dupont.FR/mentions-legales?x=1", "cabinet-dupont.fr"),
    ("http://cabinet.test:8080/a/b", "cabinet.test"),
    ("cabinet-sans-protocole.fr", "cabinet-sans-protocole.fr"),
    ("  https://www2.cabinet.test  ", "cabinet.test"),
    ("https://expert.cabinet.test.", "expert.cabinet.test"),
    # forme vue le 21/10 sur une fiche Google réelle (domaine remplacé)
    ("https://www.cabinet.test/g-expert-comptable-meaux-77100/?utm_source=GMB&utm_medium=organic", "cabinet.test"),
    ("https://utilisateur@cabinet.test/", "cabinet.test"),
])
def test_domaine_normalise(site, domaine):
    (fiche,) = _normaliser([_apify(1, website=site)])["fiches"]
    assert fiche["domaine"] == domaine and fiche["raison_ecart"] is None


@pytest.mark.parametrize("site", [None, "", "   ", "pas une adresse", "https://localhost/"])
def test_sans_site(site):
    (fiche,) = _normaliser([_apify(1, website=site)])["fiches"]
    assert (fiche["domaine"], fiche["site_url"], fiche["raison_ecart"]) == (None, None, "sans_site")


@pytest.mark.parametrize("site", [
    "https://www.facebook.com/cabinet.dupont", "https://fr-fr.facebook.com/x", "https://www.pagesjaunes.fr/pros/1",
    "https://www.linkedin.com/company/x", "https://cabinet-dupont.business.site/", "https://sites.google.com/view/x",
])
def test_reseau_social_ou_annuaire_compte_comme_sans_site(site):
    """Ni mentions légales ni contenu propre : WF-02 et WF-04 n'auraient rien à lire, et le domaine serait partagé."""
    (fiche,) = _normaliser([_apify(1, website=site)])["fiches"]
    assert fiche["raison_ecart"] == "sans_site" and fiche["domaine"] is None


def test_etablissement_ferme_ecarte():
    (fiche,) = _normaliser([_apify(1, permanentlyClosed=True)])["fiches"]
    assert fiche["raison_ecart"] == "entreprise_fermee"


def test_item_vide_ignore():
    """Apify sans résultat : le nœud HTTP rend un item vide (alwaysOutputData) qu'on ne transforme pas en fiche."""
    assert _normaliser([{}])["fiches"] == []


def test_champs_absents_mis_a_null():
    (fiche,) = _normaliser([{"title": "  Cabinet  ", "placeId": "p", "website": "https://c.test"}])["fiches"]
    assert (fiche["nom_entreprise"], fiche["telephone"], fiche["code_postal"], fiche["ville"]) == ("Cabinet", None, None, None)


# --- Zone : 77, 93 et 94 (la commune du formulaire n'est qu'une indication pour Google Maps) --------------------

def test_prefixes_de_zone_en_constante():
    """La zone se règle en tête du nœud, sans toucher au reste du code."""
    assert "const PREFIXES_ZONE = ['77', '93', '94'];" in _noeud("Normaliser les fiches")["parameters"]["jsCode"]


@pytest.mark.parametrize("code_postal", ["77100", "77000", "93100", "94300", "77105"])
def test_dans_la_zone_garde(code_postal):
    (fiche,) = _normaliser([_apify(1, postalCode=code_postal, city="Ville fictive")])["fiches"]
    assert (fiche["code_postal"], fiche["raison_ecart"]) == (code_postal, None)


@pytest.mark.parametrize("code_postal", ["75011", "75001", "91300", "60100"])
def test_hors_zone_ecarte(code_postal):
    """Essai du 23/10 : 28 fiches sur 71 à Paris pour une recherche sur une commune du 77."""
    (fiche,) = _normaliser([_apify(1, postalCode=code_postal, city="Ville fictive")])["fiches"]
    assert (fiche["code_postal"], fiche["raison_ecart"]) == (code_postal, "hors_zone")


def test_hors_zone_prime_sur_sans_site_et_fermee():
    """Hors zone, on ne le reprendra jamais : c'est la raison la plus forte."""
    (fiche,) = _normaliser([_apify(1, postalCode="75011", website=None, permanentlyClosed=True)])["fiches"]
    assert fiche["raison_ecart"] == "hors_zone"


@pytest.mark.parametrize("adresse, code_postal, raison", [
    ("3 Rue Fictive, 93100 Ville Fictive, France", "93100", None),
    ("12 Avenue Imaginaire, 75011 Paris, France", "75011", "hors_zone"),
    ("10000 Route Fictive, 77100 Ville Fictive", "77100", None),  # le dernier nombre de 5 chiffres est le code postal
])
def test_code_postal_lu_dans_l_adresse_quand_il_manque(adresse, code_postal, raison):
    (fiche,) = _normaliser([_apify(1, postalCode=None, address=adresse)])["fiches"]
    assert (fiche["code_postal"], fiche["raison_ecart"]) == (code_postal, raison)


@pytest.mark.parametrize("champs", [{"postalCode": None}, {"postalCode": "", "address": "Rue sans code, France"}])
def test_code_postal_introuvable_fiche_gardee(champs):
    """Sans code postal, on ne sait pas : la fiche passe, WF-02 la lira comme les autres."""
    (fiche,) = _normaliser([_apify(1, **champs)])["fiches"]
    assert (fiche["code_postal"], fiche["raison_ecart"]) == (None, None)


def test_code_postal_numerique_accepte():
    (fiche,) = _normaliser([_apify(1, postalCode=94300)])["fiches"]
    assert (fiche["code_postal"], fiche["raison_ecart"]) == ("94300", None)


# --- Branchements et réglages ----------------------------------------------------------------------------------

def _suivants(nom):
    wf = _wf()
    return [c["node"] for sortie in wf["connections"].get(nom, {}).get("main", []) for c in sortie]


def test_chaine_complete():
    assert _suivants("Formulaire") == ["Lire la campagne active"]
    assert _suivants("Lire la campagne active") == ["Recherche Google Maps (Apify)"]
    assert _suivants("Recherche Google Maps (Apify)") == ["Normaliser les fiches"]
    assert _suivants("Normaliser les fiches") == ["Insérer les fiches"]
    assert _suivants("Insérer les fiches") == ["Résumé Telegram"]


def test_formulaire_commune_et_nombre():
    champs = _noeud("Formulaire")["parameters"]["formFields"]["values"]
    assert [(c["fieldLabel"], c.get("fieldType", "text"), c["requiredField"]) for c in champs] == [
        ("Commune", "text", True), ("Nombre de fiches", "number", True)]


def test_campagne_active_seulement():
    requete = _noeud("Lire la campagne active")["parameters"]["query"]
    assert "where active" in requete and "limit 1" in requete


def test_appel_apify():
    noeud = _noeud("Recherche Google Maps (Apify)")
    p = noeud["parameters"]
    assert p["url"] == "https://api.apify.com/v2/acts/compass~crawler-google-places/run-sync-get-dataset-items"
    assert p["method"] == "POST"
    assert noeud["credentials"]["httpHeaderAuth"]["name"] == "Apify"
    corps = p["jsonBody"]
    for morceau in ("searchStringsArray", "requete_maps", "locationQuery", "Commune", "maxCrawledPlacesPerSearch",
                    "Nombre de fiches", '"language": "fr"'):
        assert morceau in corps
    assert noeud["alwaysOutputData"] is True


def test_nombre_de_fiches_plafonne():
    """Protège le crédit Apify d'une faute de frappe (3000 au lieu de 30)."""
    assert "Math.min" in _noeud("Recherche Google Maps (Apify)")["parameters"]["jsonBody"]


def test_insertion_par_inserer_fiches():
    p = _noeud("Insérer les fiches")["parameters"]
    assert "inserer_fiches($1::uuid, $2::jsonb)" in p["query"]
    assert "JSON.stringify($json.fiches)" in p["options"]["queryReplacement"]


def test_resume_explique_un_resultat_vide():
    """Essai du 21/10 : « maux » au lieu de « Meaux », Apify ne trouve rien, le message doit le dire."""
    texte = _noeud("Résumé Telegram")["parameters"]["text"]
    assert "$json.recues === 0" in texte and "orthographe" in texte
