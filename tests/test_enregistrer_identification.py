"""Spécification de enregistrer_identification, appelée par WF-02 (cahier des charges, section 4, « WF-02 »)."""
import psycopg
import pytest


def _enregistrer(conn, pid, siren=None, prenom=None, nom=None, raison=None):
    return conn.execute("select enregistrer_identification(%s, %s, %s, %s, %s)",
                        (pid, siren, prenom, nom, raison)).fetchone()[0]


def _prospect(conn, pid):
    return conn.execute("select statut, raison_ecart, siren, dirigeant_prenom, dirigeant_nom, verrou_at "
                        "from prospects where id = %s", (pid,)).fetchone()


def test_identifie(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1)
    conn.execute("select reserver_lot('nouveau', 10)")
    assert _enregistrer(conn, pid, "123456782", "Jeanne", "Martin") == "identifie"
    assert _prospect(conn, pid) == ("identifie", None, "123456782", "Jeanne", "Martin", None)


@pytest.mark.parametrize("raison", ["siren_introuvable", "entreprise_fermee", "dirigeant_personne_morale"])
def test_ecarte_avec_sa_raison(conn, ajouter_prospects, raison):
    (pid,) = ajouter_prospects(1)
    assert _enregistrer(conn, pid, raison=raison) == "ecarte"
    assert _prospect(conn, pid)[:2] == ("ecarte", raison)


def test_siren_garde_meme_si_ecarte(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1)
    _enregistrer(conn, pid, "123456782", raison="entreprise_fermee")
    assert _prospect(conn, pid)[2] == "123456782"


def test_meme_siren_qu_un_autre_prospect_ecarte_en_doublon(conn, ajouter_prospects):
    """Deux sites du même cabinet : un seul prospect, pour ne jamais contacter une entreprise deux fois."""
    premier, second = ajouter_prospects(2)
    _enregistrer(conn, premier, "123456782", "Jeanne", "Martin")
    assert _enregistrer(conn, second, "123456782", "Jeanne", "Martin") == "ecarte"
    assert _prospect(conn, second)[:2] == ("ecarte", "doublon_siren")


def test_doublon_d_un_prospect_ecarte_pour_autre_raison_reste_identifiable(conn, ajouter_prospects):
    premier, second = ajouter_prospects(2)
    _enregistrer(conn, premier, "123456782", raison="entreprise_fermee")
    assert _enregistrer(conn, second, "123456782", "Jeanne", "Martin") == "identifie"


def test_seul_un_prospect_nouveau_est_modifie(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="desinscrit")
    assert _enregistrer(conn, pid, "123456782", "Jeanne", "Martin") is None
    assert _prospect(conn, pid)[0] == "desinscrit"


@pytest.mark.parametrize("siren", ["12345678", "1234567890", "12345678A"])
def test_siren_mal_forme_refuse(conn, ajouter_prospects, siren):
    (pid,) = ajouter_prospects(1)
    with pytest.raises(psycopg.errors.RaiseException):
        _enregistrer(conn, pid, siren, "Jeanne", "Martin")


@pytest.mark.parametrize("prenom, nom", [(None, "Martin"), ("Jeanne", None)])
def test_identification_incomplete_refusee(conn, ajouter_prospects, prenom, nom):
    (pid,) = ajouter_prospects(1)
    with pytest.raises(psycopg.errors.RaiseException):
        _enregistrer(conn, pid, "123456782", prenom, nom)


def test_derniere_erreur_effacee(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1)
    conn.execute("select echec_prospect(%s, 'WF-02', 'Firecrawl 500')", (pid,))
    _enregistrer(conn, pid, "123456782", "Jeanne", "Martin")
    assert conn.execute("select derniere_erreur from prospects where id = %s", (pid,)).fetchone()[0] is None


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_non_executable_par_l_api(conn, role):
    assert conn.execute(
        "select has_function_privilege(%s, 'enregistrer_identification(uuid, text, text, text, text)', 'execute')",
        (role,)).fetchone()[0] is False
