"""Spécification de filtrer_desinscrits, appelée par WF-03 avant Dropcontact.

Un cabinet dont le domaine est dans desinscriptions ne part pas chez Dropcontact : on ne traite pas les données
d'une personne qui s'est opposée (cahier, section 6, « Pas de recontact après opposition »), et aucun crédit n'est dépensé.
"""
import pytest


def _filtrer(conn, ids):
    return [r[0] for r in conn.execute("select id from filtrer_desinscrits(%s)", (",".join(map(str, ids)),))]


def _prospect(conn, pid):
    return conn.execute("select statut, raison_ecart, verrou_at from prospects where id = %s", (pid,)).fetchone()


def test_domaine_desinscrit_ecarte_avant_l_appel(conn, ajouter_prospects):
    garde, oppose = ajouter_prospects(2, statut="identifie")
    domaine = conn.execute("select domaine from prospects where id = %s", (oppose,)).fetchone()[0]
    conn.execute("insert into desinscriptions (email, domaine) values ('x@ailleurs.test', upper(%s))", (domaine,))
    conn.execute("select reserver_lot('identifie', 10)")
    assert _filtrer(conn, [garde, oppose]) == [garde]
    assert _prospect(conn, oppose) == ("ecarte", "deja_desinscrit", None)
    assert _prospect(conn, garde)[:2] == ("identifie", None)


def test_ecartes_journalises(conn, ajouter_prospects):
    (oppose,) = ajouter_prospects(1, statut="identifie")
    domaine = conn.execute("select domaine from prospects where id = %s", (oppose,)).fetchone()[0]
    conn.execute("insert into desinscriptions (email, domaine) values ('x@ailleurs.test', %s)", (domaine,))
    _filtrer(conn, [oppose])
    assert conn.execute("select prospect_id, workflow, niveau, message from evenements").fetchall() == [
        (oppose, "WF-03", "info", "domaine désinscrit, écarté avant Dropcontact")]


def test_rien_journalise_sans_ecart(conn, ajouter_prospects):
    _filtrer(conn, ajouter_prospects(2, statut="identifie"))
    assert conn.execute("select count(*) from evenements").fetchone()[0] == 0


def test_rend_les_lignes_completes_dans_l_ordre(conn, ajouter_prospects):
    ids = ajouter_prospects(3, statut="identifie")
    lignes = conn.execute("select id, site_url from filtrer_desinscrits(%s)", (",".join(map(str, ids)),)).fetchall()
    assert [l[0] for l in lignes] == ids and all(l[1] for l in lignes)


def test_seulement_les_identifies(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="email_ok")
    assert _filtrer(conn, [pid]) == []


def test_liste_vide(conn):
    assert _filtrer(conn, []) == []


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_fermee_a_l_api_publique(conn, role):
    assert not conn.execute(
        "select has_function_privilege(%s, 'filtrer_desinscrits(text)', 'execute')", (role,)).fetchone()[0]
