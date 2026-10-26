"""Spécification de inserer_fiches, appelée par WF-01 (cahier des charges, section 4, « WF-01 Sourcing »)."""
import json

import pytest


def _fiche(n, **champs):
    return {
        "place_id": f"place-{n}",
        "nom_entreprise": f"Cabinet fictif {n}",
        "domaine": f"cabinet-{n}.test",
        "site_url": f"https://www.cabinet-{n}.test/contact",
        "telephone": None,
        "code_postal": "77100",
        "ville": "Meaux",
        "raison_ecart": None,
        **champs,
    }


def _inserer(conn, campagne, fiches):
    return conn.execute("select recues, inserees, ignorees, ecartees from inserer_fiches(%s, %s::jsonb)",
                        (campagne, json.dumps(fiches))).fetchone()


def test_fiches_avec_site_inserees_en_nouveau(conn, campagne):
    assert _inserer(conn, campagne, [_fiche(1), _fiche(2)]) == (2, 2, 0, 0)
    lignes = conn.execute("select domaine, statut, ville, campagne_id from prospects order by domaine").fetchall()
    assert lignes == [("cabinet-1.test", "nouveau", "Meaux", campagne), ("cabinet-2.test", "nouveau", "Meaux", campagne)]


def test_relancer_deux_fois_ne_cree_aucun_doublon(conn, campagne):
    """Recette : relancer WF-01 deux fois sur la même requête, aucun doublon en base."""
    _inserer(conn, campagne, [_fiche(1), _fiche(2)])
    assert _inserer(conn, campagne, [_fiche(1), _fiche(2), _fiche(3)]) == (3, 1, 2, 0)
    assert conn.execute("select count(*) from prospects").fetchone()[0] == 3


def test_meme_domaine_autre_fiche_ignoree(conn, campagne):
    """Deux établissements du même cabinet : un seul prospect par domaine."""
    assert _inserer(conn, campagne, [_fiche(1), _fiche(2, domaine="cabinet-1.test")]) == (2, 1, 1, 0)


def test_doublon_dans_le_meme_lot_ignore(conn, campagne):
    assert _inserer(conn, campagne, [_fiche(1), _fiche(1)]) == (2, 1, 1, 0)


def test_sans_site_garde_en_ecarte_pour_ne_pas_le_ressortir(conn, campagne):
    assert _inserer(conn, campagne, [_fiche(1, domaine=None, site_url=None, raison_ecart="sans_site")]) == (1, 1, 0, 1)
    statut, raison, domaine = conn.execute("select statut, raison_ecart, domaine from prospects").fetchone()
    assert (statut, raison) == ("ecarte", "sans_site")
    assert domaine == "sans-site.place-1"
    # ressourcé plus tard : toujours une seule ligne
    assert _inserer(conn, campagne, [_fiche(1, domaine=None, site_url=None, raison_ecart="sans_site")]) == (1, 0, 1, 0)


def test_entreprise_fermee_ecartee(conn, campagne):
    _inserer(conn, campagne, [_fiche(1, raison_ecart="entreprise_fermee")])
    assert conn.execute("select statut, raison_ecart from prospects").fetchone() == ("ecarte", "entreprise_fermee")


def test_hors_zone_garde_en_ecarte_pour_ne_pas_le_ressortir(conn, campagne):
    fiche = _fiche(1, code_postal="75011", ville="Ville fictive", raison_ecart="hors_zone")
    assert _inserer(conn, campagne, [fiche]) == (1, 1, 0, 1)
    assert conn.execute("select statut, raison_ecart, code_postal from prospects").fetchone() == (
        "ecarte", "hors_zone", "75011")
    assert _inserer(conn, campagne, [fiche]) == (1, 0, 1, 0)


def test_fiche_sans_place_id_ni_domaine_ignoree(conn, campagne):
    assert _inserer(conn, campagne, [_fiche(1, place_id=None, domaine=None, site_url=None,
                                            raison_ecart="sans_site")]) == (1, 0, 1, 0)


def test_lot_vide(conn, campagne):
    assert _inserer(conn, campagne, []) == (0, 0, 0, 0)


def test_evenement_info_avec_les_compteurs(conn, campagne):
    _inserer(conn, campagne, [_fiche(1), _fiche(1), _fiche(2, domaine=None, site_url=None, raison_ecart="sans_site")])
    workflow, niveau, detail = conn.execute("select workflow, niveau, detail from evenements").fetchone()
    assert (workflow, niveau) == ("WF-01", "info")
    assert detail == {"recues": 3, "inserees": 2, "ignorees": 1, "ecartees": 1}


def test_raison_hors_liste_refusee(conn, campagne):
    import psycopg
    with pytest.raises(psycopg.errors.CheckViolation):
        _inserer(conn, campagne, [_fiche(1, raison_ecart="autre")])


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_non_executable_par_l_api(conn, role):
    assert conn.execute(
        "select has_function_privilege(%s, 'inserer_fiches(uuid, jsonb)', 'execute')", (role,)
    ).fetchone()[0] is False
