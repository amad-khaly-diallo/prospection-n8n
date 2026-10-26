"""Spécification de reserver_validation et enregistrer_decision, appelées par WF-07 (cahier, section 4).

Plan : docs/plans/2026-10-27-wf07-validation.md. Données entièrement fictives.
"""
import psycopg
import pytest


def _brouillon(conn, ajouter_prospects, **colonnes):
    (pid,) = ajouter_prospects(1, statut=colonnes.pop("statut", "brouillon"), dirigeant_prenom="Prénomfictif",
                               dirigeant_nom="Nomfictif", ville="Ville-Fictive", email="prenom@cabinet.example",
                               **colonnes)
    conn.execute("insert into analyses (prospect_id, markdown_source, citation) values (%s, 'site', 'citation fictive')",
                 (pid,))
    (mid,) = conn.execute("insert into messages (prospect_id, objet, corps) values (%s, 'objet fictif', 'corps fictif') "
                          "returning id", (pid,)).fetchone()
    return pid, mid


def _reserver(conn, limite=10):
    return conn.execute("select * from reserver_validation(%s)", (limite,)).fetchall()


def _decider(conn, mid, decision, detail=None):
    return conn.execute("select enregistrer_decision(%s, %s, %s)", (mid, decision, detail)).fetchone()[0]


def _message(conn, mid):
    return conn.execute("select decision, notifie_at is not null, decide_at is not null from messages where id = %s",
                        (mid,)).fetchone()


def _prospect(conn, pid):
    return conn.execute("select statut, raison_ecart, tentatives from prospects where id = %s", (pid,)).fetchone()


# --- reserver_validation ---------------------------------------------------------------------------------------

def test_reserve_et_marque_notifie(conn, ajouter_prospects):
    pid, mid = _brouillon(conn, ajouter_prospects)
    (ligne,) = _reserver(conn)
    assert ligne[:2] == (mid, pid)
    assert ligne[2:] == ("objet fictif", "corps fictif", ligne[4], "Ville-Fictive", ligne[6], "Prénomfictif",
                         "Nomfictif", "citation fictive")
    assert _message(conn, mid)[1] is True


def test_pas_d_email_dans_la_reservation(conn, ajouter_prospects):
    _brouillon(conn, ajouter_prospects)
    colonnes = [c.name for c in conn.execute("select * from reserver_validation(10)").description]
    assert "email" not in colonnes


def test_pas_reproposé_tant_que_notifie(conn, ajouter_prospects):
    _brouillon(conn, ajouter_prospects)
    assert len(_reserver(conn)) == 1
    assert _reserver(conn) == []


def test_reproposé_apres_50_heures(conn, ajouter_prospects):
    _, mid = _brouillon(conn, ajouter_prospects)
    conn.execute("update messages set notifie_at = now() - interval '51 hours' where id = %s", (mid,))
    assert len(_reserver(conn)) == 1


def test_limite(conn, ajouter_prospects):
    for _ in range(4):
        _brouillon(conn, ajouter_prospects)
    assert len(_reserver(conn, 3)) == 3
    assert len(_reserver(conn, 3)) == 1


@pytest.mark.parametrize("cas", ["decide", "pas_brouillon", "trois_echecs"])
def test_ignore(conn, ajouter_prospects, cas):
    if cas == "pas_brouillon":
        _brouillon(conn, ajouter_prospects, statut="ecarte")
    elif cas == "trois_echecs":
        _brouillon(conn, ajouter_prospects, tentatives=3)
    else:
        _, mid = _brouillon(conn, ajouter_prospects)
        conn.execute("update messages set decision = 'rejete' where id = %s", (mid,))
    assert _reserver(conn) == []


# --- enregistrer_decision --------------------------------------------------------------------------------------

def test_valide(conn, ajouter_prospects):
    pid, mid = _brouillon(conn, ajouter_prospects)
    _reserver(conn)
    assert _decider(conn, mid, "valide") == "valide"
    assert _message(conn, mid) == ("valide", True, True)
    assert _prospect(conn, pid) == ("valide", None, 0)
    assert conn.execute("select count(*) from evenements where prospect_id = %s and workflow = 'WF-07'",
                        (pid,)).fetchone()[0] == 1


def test_rejete(conn, ajouter_prospects):
    pid, mid = _brouillon(conn, ajouter_prospects)
    _reserver(conn)
    assert _decider(conn, mid, "rejete") == "ecarte"
    assert _message(conn, mid) == ("rejete", True, True)
    assert _prospect(conn, pid) == ("ecarte", "rejete_humain", 0)


def test_expire_le_brouillon_sera_repropose(conn, ajouter_prospects):
    pid, mid = _brouillon(conn, ajouter_prospects)
    _reserver(conn)
    assert _decider(conn, mid, "expire") == "en_attente"
    assert _message(conn, mid) == ("en_attente", False, False)
    assert _prospect(conn, pid)[0] == "brouillon"
    assert len(_reserver(conn)) == 1


def test_echec_compte_une_tentative(conn, ajouter_prospects):
    pid, mid = _brouillon(conn, ajouter_prospects)
    _reserver(conn)
    assert _decider(conn, mid, "echec", "Telegram : Bad Request (fictif)") == "en_attente"
    assert _message(conn, mid)[1] is False
    assert _prospect(conn, pid) == ("brouillon", None, 1)
    (erreur,) = conn.execute("select derniere_erreur from prospects where id = %s", (pid,)).fetchone()
    assert erreur == "Telegram : Bad Request (fictif)"


def test_troisieme_echec_ecarte(conn, ajouter_prospects):
    pid, mid = _brouillon(conn, ajouter_prospects, tentatives=2)
    assert _decider(conn, mid, "echec", "x") == "ecarte"
    assert _prospect(conn, pid) == ("ecarte", "erreur_technique", 3)


@pytest.mark.parametrize("premiere, seconde", [("valide", "rejete"), ("rejete", "valide"), ("valide", "valide")])
def test_second_clic_sans_effet(conn, ajouter_prospects, premiere, seconde):
    pid, mid = _brouillon(conn, ajouter_prospects)
    _decider(conn, mid, premiere)
    avant = (_message(conn, mid), _prospect(conn, pid))
    assert _decider(conn, mid, seconde) is None
    assert (_message(conn, mid), _prospect(conn, pid)) == avant


def test_decision_inconnue_refusee(conn, ajouter_prospects):
    _, mid = _brouillon(conn, ajouter_prospects)
    with pytest.raises(psycopg.errors.RaiseException):
        _decider(conn, mid, "envoye")


@pytest.mark.parametrize("fonction", ["reserver_validation(int)", "enregistrer_decision(uuid, text, text)"])
@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_non_executable_par_l_api(conn, fonction, role):
    assert conn.execute("select has_function_privilege(%s, %s, 'execute')", (role, fonction)).fetchone()[0] is False


@pytest.mark.parametrize("statut", ["desinscrit", "ecarte", "valide"])
@pytest.mark.parametrize("decision", ["valide", "rejete"])
def test_decision_ignoree_si_le_prospect_n_est_plus_brouillon(conn, ajouter_prospects, statut, decision):
    """Relecture du 27/10 : un clic sur un vieux message ne valide pas un prospect désinscrit ou écarté entre-temps."""
    pid, mid = _brouillon(conn, ajouter_prospects)
    conn.execute("update prospects set statut = %s where id = %s", (statut, pid))
    assert _decider(conn, mid, decision) is None
    assert _message(conn, mid)[0] == "en_attente"
    assert _prospect(conn, pid)[0] == statut
    assert conn.execute("select count(*) from evenements where prospect_id = %s and workflow = 'WF-07'",
                        (pid,)).fetchone()[0] == 0
