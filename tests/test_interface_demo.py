"""Données du mode démo : elles se chargent sur le schéma, et ne ressemblent à aucune donnée réelle (règle 3)."""
from pathlib import Path

from interface.format import compter_mots, separer_pied

DEMO = Path(__file__).resolve().parent.parent / "interface" / "demo" / "demo.sql"


def test_demo_se_charge_et_reste_fictive(conn):
    conn.execute(DEMO.read_text(encoding="utf-8"))
    assert conn.execute("select count(*) from prospects").fetchone()[0] >= 60
    assert conn.execute("select count(*) from prospects where domaine not like '%.example' "
                        "or site_url not like 'https://www.%.example'").fetchone()[0] == 0
    assert conn.execute("select count(*) from prospects where email is not null and email not like '%@%.example'"
                        ).fetchone()[0] == 0
    assert conn.execute("select count(*) from prospects where siren is not null and siren not like '000%'"
                        ).fetchone()[0] == 0
    assert conn.execute("select count(*) from campagnes where expediteur_site not like '%.example'").fetchone()[0] == 0


def test_brouillons_de_demo_dans_les_bornes_de_wf06(conn):
    conn.execute(DEMO.read_text(encoding="utf-8"))
    campagne = conn.execute("select expediteur_prenom, expediteur_nom from campagnes").fetchone()
    campagne = {"expediteur_prenom": campagne[0], "expediteur_nom": campagne[1]}
    for (corps,) in conn.execute("select corps from messages"):
        texte, pied = separer_pied(corps, campagne)
        assert pied and "stop" in pied
        assert 60 <= compter_mots(texte) <= 90, compter_mots(texte)
