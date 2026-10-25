"""Spécification de liberer_prospects : arrêt de WF-03 quand les crédits Dropcontact sont épuisés.

Cahier des charges, section 4, « WF-03 Email » : « Quand le solde est épuisé, WF-03 s'arrête et l'écrit dans
evenements. » Ce n'est pas un échec du prospect : aucune tentative n'est comptée.
"""
import pytest


def _liberer(conn, ids, message="crédits Dropcontact épuisés"):
    return conn.execute("select liberer_prospects(%s, 'WF-03', %s)", (",".join(map(str, ids)), message)).fetchone()[0]


def test_verrous_leves_sans_tentative(conn, ajouter_prospects):
    ids = ajouter_prospects(2, statut="identifie")
    conn.execute("select reserver_lot('identifie', 10)")
    assert _liberer(conn, ids) == 2
    lignes = conn.execute("select statut, tentatives, verrou_at, echec_at from prospects order by created_at").fetchall()
    assert lignes == [("identifie", 0, None, None)] * 2


def test_aussitot_reservables(conn, ajouter_prospects):
    ids = ajouter_prospects(1, statut="identifie")
    conn.execute("select reserver_lot('identifie', 10)")
    _liberer(conn, ids)
    assert len(conn.execute("select * from reserver_lot('identifie', 10)").fetchall()) == 1


def test_alerte_journalisee(conn, ajouter_prospects):
    ids = ajouter_prospects(3, statut="identifie")
    conn.execute("select reserver_lot('identifie', 10)")
    _liberer(conn, ids)
    assert conn.execute("select workflow, niveau, message, detail->>'prospects' from evenements").fetchall() == [
        ("WF-03", "alerte", "crédits Dropcontact épuisés", "3")]


def test_liste_vide_journalise_quand_meme(conn):
    assert _liberer(conn, []) == 0
    assert conn.execute("select count(*) from evenements where niveau = 'alerte'").fetchone()[0] == 1


def test_les_autres_prospects_gardent_leur_verrou(conn, ajouter_prospects):
    libere, garde = ajouter_prospects(2, statut="identifie")
    conn.execute("select reserver_lot('identifie', 10)")
    _liberer(conn, [libere])
    assert conn.execute("select verrou_at is not null from prospects where id = %s", (garde,)).fetchone()[0]


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_fermee_a_l_api_publique(conn, role):
    assert not conn.execute(
        "select has_function_privilege(%s, 'liberer_prospects(text, text, text)', 'execute')", (role,)).fetchone()[0]


def test_ligne_sans_verrou_pas_touchee_ni_comptee(conn, ajouter_prospects):
    """Un id hors du lot en cours (déjà libéré, ou d'un autre statut) n'est pas compté."""
    (pid,) = ajouter_prospects(1, statut="email_ok")
    assert _liberer(conn, [pid]) == 0
