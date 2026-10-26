"""Calculs de l'interface : entonnoir et coût de l'IA (plan docs/plans/2026-10-27-interface.md)."""
import pytest

from interface.calculs import ETAPES, cout_ia, entonnoir, etape_atteinte


def test_etapes_dans_l_ordre_de_la_chaine():
    assert [e.statut for e in ETAPES] == ["nouveau", "identifie", "email_ok", "scrape", "analyse", "brouillon",
                                          "valide", "envoye", "repondu"]


@pytest.mark.parametrize("statut, raison, etape", [
    ("nouveau", None, "nouveau"),
    ("brouillon", None, "brouillon"),
    ("desinscrit", None, "envoye"),
    ("ecarte", "hors_zone", "nouveau"),
    ("ecarte", "siren_introuvable", "nouveau"),
    ("ecarte", "email_introuvable", "identifie"),
    ("ecarte", "contenu_insuffisant", "email_ok"),
    ("ecarte", "hors_cible", "scrape"),
    ("ecarte", "citation_non_verifiee", "scrape"),
    ("ecarte", "controle_redaction", "analyse"),
    ("ecarte", "rejete_humain", "brouillon"),
    ("ecarte", "rebond", "envoye"),
    ("ecarte", "erreur_technique", "nouveau"),
    ("ecarte", None, "nouveau"),
])
def test_etape_atteinte(statut, raison, etape):
    assert ETAPES[etape_atteinte(statut, raison)].statut == etape


def test_entonnoir_cumule_presents_et_sortis():
    lignes = [("nouveau", None, 3), ("ecarte", "hors_zone", 5), ("ecarte", "email_introuvable", 2),
              ("scrape", None, 4), ("analyse", None, 1), ("brouillon", None, 6), ("ecarte", "hors_cible", 1)]
    etapes = {e["statut"]: e for e in entonnoir(lignes)}
    assert etapes["nouveau"]["atteint"] == 22
    assert (etapes["nouveau"]["presents"], etapes["nouveau"]["sortis"]) == (3, 5)
    assert etapes["identifie"]["atteint"] == 14
    assert etapes["identifie"]["sortis"] == 2
    assert etapes["email_ok"]["atteint"] == 12
    assert etapes["scrape"]["atteint"] == 12 and etapes["scrape"]["sortis"] == 1
    assert etapes["analyse"]["atteint"] == 7
    assert etapes["brouillon"]["atteint"] == 6 and etapes["brouillon"]["presents"] == 6
    assert etapes["valide"]["atteint"] == 0
    assert etapes["identifie"]["taux"] == pytest.approx(14 / 22)
    assert etapes["nouveau"]["taux"] is None
    assert etapes["envoye"]["taux"] is None  # rien à l'étape précédente : pas de division par zéro


def test_entonnoir_vide():
    assert all(e["atteint"] == 0 for e in entonnoir([]))


def test_cout_ia_par_workflow():
    bilans = [("WF-05", 100_000, 10_000), ("WF-06", 20_000, 5_000), ("WF-06", 2_000, 100)]
    cout = cout_ia(bilans)
    wf05, wf06 = cout["workflows"]
    assert (wf05["workflow"], wf05["tokens_entree"], wf05["tokens_sortie"]) == ("WF-05", 100_000, 10_000)
    assert wf05["dollars"] == pytest.approx(100_000 * 0.10 / 1e6 + 10_000 * 0.50 / 1e6)
    assert (wf06["tokens_entree"], wf06["tokens_sortie"]) == (22_000, 5_100)
    assert wf06["dollars"] == pytest.approx(22_000 * 2 / 1e6 + 5_100 * 10 / 1e6)
    assert cout["total"] == pytest.approx(wf05["dollars"] + wf06["dollars"])


def test_cout_ia_workflow_inconnu_ignore():
    assert cout_ia([("WF-42", 1000, 1000)])["total"] == 0
