"""Pages de l'interface de consultation, contre le Postgres de test (plan docs/plans/2026-10-27-interface.md).

L'application lit avec le rôle interface_lecture. Données entièrement fictives.
"""
import json
import uuid

import pytest
from fastapi.testclient import TestClient

from interface.app import creer_app

MARKDOWN = ("--- PAGE : https://alpha.example/ ---\n# Cabinet Alpha\n\n"
            "Nous accompagnons les commerçants et les boutiques en ligne de Seine-et-Marne.\n\nTenue comptable.")
CITATION = "les commerçants et les boutiques en ligne"
CORPS = "Bonjour Prénomalpha,\n\nCorps fictif du brouillon.\n\nPrénomexp Nomexp\nPour ne plus recevoir, répondez « stop »."


@pytest.fixture
def donnees(conn, campagne, ajouter_prospects):
    conn.execute("update campagnes set nom = 'Campagne fictive', offre = 'Offre fictive.' where id = %s", (campagne,))
    (alpha,) = ajouter_prospects(1, statut="brouillon", nom_entreprise="Cabinet Alpha", code_postal="77100",
                                 ville="Meaux", dirigeant_prenom="Prénomalpha", dirigeant_nom="Nomalpha",
                                 email="prenom@alpha.example", siren="000000001")
    (beta,) = ajouter_prospects(1, statut="ecarte", raison_ecart="hors_zone", nom_entreprise="Cabinet Bêta",
                                code_postal="75011", ville="Paris")
    (gamma,) = ajouter_prospects(1, statut="scrape", nom_entreprise="<script>alert('x')</script> Gamma",
                                 code_postal="93100", ville="Montreuil")
    conn.execute("insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, "
                 "citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values "
                 "(%s, %s, true, 'Activité fictive du cabinet.', 'Opportunité fictive.', %s, true, 'haute', "
                 "'claude-haiku-5-5', 'analyse_v1', 5000, 300)", (alpha, MARKDOWN, CITATION))
    (message,) = conn.execute("insert into messages (prospect_id, objet, corps, prompt_version) values "
                              "(%s, 'objet fictif du brouillon', %s, 'redaction_v1') returning id",
                              (alpha, CORPS)).fetchone()
    conn.execute("insert into evenements (workflow, niveau, message, detail) values "
                 "('WF-05', 'info', 'lot analysé', %s), ('WF-06', 'info', 'lot rédigé', %s)",
                 (json.dumps({"tokens_entree": 100000, "tokens_sortie": 10000}),
                  json.dumps({"tokens_entree": 20000, "tokens_sortie": 5000})))
    conn.execute("insert into evenements (prospect_id, workflow, niveau, message) values "
                 "(%s, 'WF-04', 'erreur', 'Firecrawl injoignable (fictif)')", (gamma,))
    return {"alpha": alpha, "beta": beta, "gamma": gamma, "message": message}


@pytest.fixture
def client(base):
    dsn = base + "?options=-c%20role%3Dinterface_lecture"
    return TestClient(creer_app(dsn))


def _page(client, url, statut=200):
    reponse = client.get(url)
    assert reponse.status_code == statut, reponse.text[:500]
    return reponse.text


# --- Vue d'ensemble --------------------------------------------------------------------------------------------

def test_vue_d_ensemble(client, donnees):
    html = _page(client, "/")
    assert "Campagne fictive" in html and "Offre fictive." in html
    for etape in ("Repérés", "Identifiés", "Email trouvé", "Site lu", "Analysés", "Rédigés", "Validés", "Envoyés"):
        assert etape in html
    assert "Hors zone" in html  # raison d'écart en clair
    assert "WF-05" in html and "WF-06" in html  # dépense IA par workflow
    assert "Firecrawl injoignable (fictif)" in html  # dernière activité


def test_vue_d_ensemble_base_vide(client):
    assert "Aucun cabinet" in _page(client, "/")


# --- Entreprises -----------------------------------------------------------------------------------------------

def test_liste_des_entreprises(client, donnees):
    html = _page(client, "/entreprises")
    assert "Cabinet Alpha" in html and "Cabinet Bêta" in html and "Gamma" in html
    assert f'/entreprises/{donnees["alpha"]}' in html


@pytest.mark.parametrize("requete, present, absent", [
    ("?statut=ecarte", "Cabinet Bêta", "Cabinet Alpha"),
    ("?statut=brouillon", "Cabinet Alpha", "Cabinet Bêta"),
    ("?q=meaux", "Cabinet Alpha", "Cabinet Bêta"),
    ("?q=BÊTA", "Cabinet Bêta", "Cabinet Alpha"),
    ("?zone=hors", "Cabinet Bêta", "Cabinet Alpha"),
    ("?zone=dans", "Cabinet Alpha", "Cabinet Bêta"),
])
def test_filtres(client, donnees, requete, present, absent):
    html = _page(client, "/entreprises" + requete)
    assert present in html and f">{absent}<" not in html


def test_filtre_inconnu_ignore(client, donnees):
    assert "Cabinet Alpha" in _page(client, "/entreprises?statut=n_importe_quoi&zone=xyz")


def test_recherche_sans_resultat(client, donnees):
    assert "Aucun cabinet ne correspond" in _page(client, "/entreprises?q=introuvable")


def test_nom_echappe(client, donnees):
    html = _page(client, "/entreprises")
    assert "<script>alert" not in html and "&lt;script&gt;" in html


# --- Fiche -----------------------------------------------------------------------------------------------------

def test_fiche_complete(client, donnees):
    html = _page(client, f'/entreprises/{donnees["alpha"]}')
    for texte in ("Cabinet Alpha", "Meaux", "Prénomalpha", "Nomalpha", "prenom@alpha.example", "000000001",
                  "Activité fictive du cabinet.", "Opportunité fictive.", "objet fictif du brouillon",
                  "Corps fictif du brouillon.", "analyse_v1", "redaction_v1"):
        assert texte in html, texte
    assert f"<mark>{CITATION}</mark>" in html  # citation surlignée dans le texte du site


def test_fiche_sans_analyse(client, donnees):
    html = _page(client, f'/entreprises/{donnees["beta"]}')
    assert "Cabinet Bêta" in html and "Hors zone" in html
    assert "Pas encore analysé" in html


def test_fiche_evenements(client, donnees):
    assert "Firecrawl injoignable (fictif)" in _page(client, f'/entreprises/{donnees["gamma"]}')


@pytest.mark.parametrize("ident", [str(uuid.uuid4()), "pas-un-uuid"])
def test_fiche_introuvable(client, donnees, ident):
    assert "introuvable" in _page(client, f"/entreprises/{ident}", 404)


# --- Messages --------------------------------------------------------------------------------------------------

def test_boite_de_lecture(client, donnees):
    html = _page(client, "/messages")
    assert "objet fictif du brouillon" in html
    assert "Corps fictif du brouillon." in html  # le premier brouillon est ouvert
    assert "prenom@alpha.example" in html


def test_message_choisi(client, donnees):
    html = _page(client, f'/messages?id={donnees["message"]}')
    assert "Corps fictif du brouillon." in html and CITATION in html


def test_messages_filtre_vide(client, donnees):
    assert "Aucun brouillon" in _page(client, "/messages?decision=valide")


def test_message_inconnu(client, donnees):
    html = _page(client, f"/messages?id={uuid.uuid4()}")
    assert "objet fictif du brouillon" in html  # retombe sur la liste, sans erreur


# --- Journal ---------------------------------------------------------------------------------------------------

def test_journal(client, donnees):
    html = _page(client, "/journal")
    assert "Firecrawl injoignable (fictif)" in html and "lot rédigé" in html


def test_journal_filtre(client, donnees):
    html = _page(client, "/journal?niveau=erreur")
    assert "Firecrawl injoignable (fictif)" in html and "lot rédigé" not in html


# --- Robustesse et sécurité ------------------------------------------------------------------------------------

def test_base_injoignable():
    client = TestClient(creer_app("postgresql://interface_lecture@127.0.0.1:1/aucune?connect_timeout=1"))
    assert "Base injoignable" in _page(client, "/", 503)


def test_url_absente():
    client = TestClient(creer_app(None))
    assert "INTERFACE_DATABASE_URL" in _page(client, "/entreprises", 503)


def test_en_tetes_de_securite(client):
    entetes = client.get("/static/style.css").headers
    assert "default-src 'self'" in entetes["content-security-policy"]
    assert "frame-ancestors 'none'" in entetes["content-security-policy"]
    assert entetes["x-content-type-options"] == "nosniff"
    assert entetes["referrer-policy"] == "no-referrer"


def test_aucune_route_d_ecriture(client):
    app = client.app
    for route in app.routes:
        assert set(getattr(route, "methods", None) or {"GET"}) <= {"GET", "HEAD"}, route.path
    assert client.post("/entreprises").status_code == 405


def test_feuille_de_style(client):
    assert client.get("/static/style.css").status_code == 200


def test_url_mal_formee_sans_fuite_du_mot_de_passe():
    """Relecture du 27/10 : psycopg lève ProgrammingError avec l'URL entière, mot de passe compris."""
    client = TestClient(creer_app("postgresql//interface_lecture:motdepassesecret@hote/base"))
    html = _page(client, "/", 503)
    assert "motdepassesecret" not in html


def test_message_d_un_prospect_ecarte_n_est_plus_a_relire(client, donnees, conn):
    """Relecture du 27/10 : au 3e échec d'envoi, le prospect est écarté mais son message reste en_attente."""
    conn.execute("update prospects set statut = 'ecarte', raison_ecart = 'erreur_technique' where id = %s",
                 (donnees["alpha"],))
    assert "objet fictif du brouillon" not in _page(client, "/")
    assert "Aucun brouillon" in _page(client, "/messages")
