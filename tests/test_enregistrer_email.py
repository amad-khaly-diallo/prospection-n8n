"""Spécification de enregistrer_email, appelée par WF-03 (cahier des charges, section 4, « WF-03 Email »)."""
import psycopg
import pytest


def _enregistrer(conn, pid, email=None, raison=None):
    return conn.execute("select enregistrer_email(%s, %s, %s)", (pid, email, raison)).fetchone()[0]


def _prospect(conn, pid):
    return conn.execute("select statut, raison_ecart, email, verrou_at from prospects where id = %s", (pid,)).fetchone()


def test_email_ok(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="identifie")
    conn.execute("select reserver_lot('identifie', 10)")
    assert _enregistrer(conn, pid, "jeanne.martin@cabinet-0.test") == "email_ok"
    assert _prospect(conn, pid) == ("email_ok", None, "jeanne.martin@cabinet-0.test", None)


def test_email_mis_en_minuscules(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="identifie")
    _enregistrer(conn, pid, "  Jeanne.Martin@Cabinet-0.TEST ")
    assert _prospect(conn, pid)[2] == "jeanne.martin@cabinet-0.test"


@pytest.mark.parametrize("raison", ["email_introuvable", "email_non_nominatif"])
def test_ecarte_avec_sa_raison_sans_garder_d_email(conn, ajouter_prospects, raison):
    (pid,) = ajouter_prospects(1, statut="identifie")
    assert _enregistrer(conn, pid, "contact@cabinet-0.test", raison) == "ecarte"
    assert _prospect(conn, pid) == ("ecarte", raison, None, None)


def test_email_desinscrit(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="identifie")
    conn.execute("insert into desinscriptions (email) values ('jeanne.martin@cabinet-0.test')")
    assert _enregistrer(conn, pid, "Jeanne.Martin@cabinet-0.test") == "ecarte"
    assert _prospect(conn, pid) == ("ecarte", "deja_desinscrit", None, None)


def test_domaine_de_l_email_desinscrit(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="identifie")
    conn.execute("insert into desinscriptions (email, domaine) values ('associe@autre.test', 'Autre.test')")
    assert _enregistrer(conn, pid, "jeanne@autre.test") == "ecarte"
    assert _prospect(conn, pid)[1] == "deja_desinscrit"


def test_domaine_du_prospect_desinscrit(conn, ajouter_prospects):
    """Le cabinet s'est opposé sous une autre adresse : on ne recontacte pas ce cabinet, même ressourcé."""
    (pid,) = ajouter_prospects(1, statut="identifie")
    domaine = conn.execute("select domaine from prospects where id = %s", (pid,)).fetchone()[0]
    conn.execute("insert into desinscriptions (email, domaine) values ('ancien@ailleurs.test', %s)", (domaine,))
    assert _enregistrer(conn, pid, "jeanne@messagerie.test") == "ecarte"
    assert _prospect(conn, pid)[1] == "deja_desinscrit"


def test_autre_email_du_meme_domaine_que_l_email_desinscrit_sans_domaine_passe(conn, ajouter_prospects):
    """Une désinscription sans domaine ne bloque que son adresse."""
    (pid,) = ajouter_prospects(1, statut="identifie")
    conn.execute("insert into desinscriptions (email) values ('associe@cabinet-0.test')")
    assert _enregistrer(conn, pid, "jeanne@cabinet-0.test") == "email_ok"


def test_sans_email_ni_raison_refuse(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="identifie")
    with pytest.raises(psycopg.errors.RaiseException):
        _enregistrer(conn, pid)


@pytest.mark.parametrize("email", ["sans-arobase", "a@b", "deux@@x.test", "a b@x.test"])
def test_email_mal_forme_refuse(conn, ajouter_prospects, email):
    (pid,) = ajouter_prospects(1, statut="identifie")
    with pytest.raises(psycopg.errors.RaiseException):
        _enregistrer(conn, pid, email)


@pytest.mark.parametrize("statut", ["nouveau", "email_ok", "envoye", "ecarte", "desinscrit"])
def test_ne_touche_qu_aux_prospects_identifies(conn, ajouter_prospects, statut):
    (pid,) = ajouter_prospects(1, statut=statut)
    assert _enregistrer(conn, pid, "jeanne@cabinet-0.test") is None
    assert _prospect(conn, pid)[0] == statut


def test_raison_hors_liste_refusee(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="identifie")
    with pytest.raises(psycopg.errors.CheckViolation):
        _enregistrer(conn, pid, raison="inventee")


def test_derniere_erreur_effacee(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="identifie", derniere_erreur="HTTP 500")
    _enregistrer(conn, pid, "jeanne@cabinet-0.test")
    assert conn.execute("select derniere_erreur from prospects where id = %s", (pid,)).fetchone()[0] is None


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_fermee_a_l_api_publique(conn, role):
    assert not conn.execute(
        "select has_function_privilege(%s, 'enregistrer_email(uuid, text, text)', 'execute')", (role,)).fetchone()[0]
