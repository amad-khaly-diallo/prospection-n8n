"""Spécification de enregistrer_scraping, appelée par WF-04 (cahier des charges, section 4, « WF-04 »)."""
import psycopg
import pytest

MARKDOWN = "--- PAGE : https://cabinet.test/ ---\n# Cabinet fictif\n\nExpertise comptable à Meaux."


def _enregistrer(conn, pid, markdown=None, raison=None):
    return conn.execute("select enregistrer_scraping(%s, %s, %s)", (pid, markdown, raison)).fetchone()[0]


def _prospect(conn, pid):
    return conn.execute("select statut, raison_ecart, verrou_at from prospects where id = %s", (pid,)).fetchone()


def _markdown(conn, pid):
    ligne = conn.execute("select markdown_source from analyses where prospect_id = %s", (pid,)).fetchone()
    return ligne[0] if ligne else None


def test_scrape(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="email_ok")
    conn.execute("select reserver_lot('email_ok', 10)")
    assert _enregistrer(conn, pid, MARKDOWN) == "scrape"
    assert _prospect(conn, pid) == ("scrape", None, None)
    assert _markdown(conn, pid) == MARKDOWN


@pytest.mark.parametrize("raison", ["site_inaccessible", "contenu_insuffisant"])
def test_ecarte_sans_rien_garder(conn, ajouter_prospects, raison):
    (pid,) = ajouter_prospects(1, statut="email_ok")
    assert _enregistrer(conn, pid, MARKDOWN, raison) == "ecarte"
    assert _prospect(conn, pid)[:2] == ("ecarte", raison)
    assert _markdown(conn, pid) is None


def test_markdown_remplace_s_il_existe_deja(conn, ajouter_prospects):
    """Une ligne d'analyse restée d'un passage précédent ne bloque pas l'enregistrement."""
    (pid,) = ajouter_prospects(1, statut="email_ok")
    conn.execute("insert into analyses (prospect_id, markdown_source) values (%s, 'ancien')", (pid,))
    assert _enregistrer(conn, pid, MARKDOWN) == "scrape"
    assert _markdown(conn, pid) == MARKDOWN


@pytest.mark.parametrize("statut", ["identifie", "scrape", "desinscrit", "ecarte"])
def test_seul_un_prospect_email_ok_est_modifie(conn, ajouter_prospects, statut):
    (pid,) = ajouter_prospects(1, statut=statut)
    assert _enregistrer(conn, pid, MARKDOWN) is None
    assert _prospect(conn, pid)[0] == statut
    assert _markdown(conn, pid) is None


@pytest.mark.parametrize("markdown", [None, "", "   "])
def test_markdown_absent_refuse(conn, ajouter_prospects, markdown):
    (pid,) = ajouter_prospects(1, statut="email_ok")
    with pytest.raises(psycopg.errors.RaiseException):
        _enregistrer(conn, pid, markdown)


def test_markdown_trop_long_refuse(conn, ajouter_prospects):
    """WF-04 tronque à 15 000 caractères : au-delà, c'est une erreur du workflow."""
    (pid,) = ajouter_prospects(1, statut="email_ok")
    with pytest.raises(psycopg.errors.RaiseException):
        _enregistrer(conn, pid, "x" * 15001)


def test_derniere_erreur_effacee(conn, ajouter_prospects):
    (pid,) = ajouter_prospects(1, statut="email_ok")
    conn.execute("select echec_prospect(%s, 'WF-04', 'Firecrawl 500')", (pid,))
    _enregistrer(conn, pid, MARKDOWN)
    assert conn.execute("select derniere_erreur from prospects where id = %s", (pid,)).fetchone()[0] is None


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_non_executable_par_l_api(conn, role):
    assert conn.execute(
        "select has_function_privilege(%s, 'enregistrer_scraping(uuid, text, text)', 'execute')",
        (role,)).fetchone()[0] is False
