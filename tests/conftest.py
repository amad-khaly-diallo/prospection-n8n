"""Postgres jetable pour tester supabase/schema.sql.

Le conteneur est lancé une fois par session de tests, puis supprimé.
Chaque test repart d'un schéma public vide sur lequel on applique schema.sql.
"""
import subprocess
import time
from pathlib import Path

import psycopg
import pytest

RACINE = Path(__file__).resolve().parent.parent
SCHEMA = RACINE / "supabase" / "schema.sql"

NOM_CONTENEUR = "prospection-n8n-test-pg"
PORT = 54329
DSN = f"postgresql://postgres:test@127.0.0.1:{PORT}/postgres"

# Rôles que Supabase crée d'office : on les reproduit pour tester les droits.
ROLES_SUPABASE = ("anon", "authenticated", "service_role")


def _attendre_postgres(delai=60):
    fin = time.monotonic() + delai
    while time.monotonic() < fin:
        try:
            with psycopg.connect(DSN, connect_timeout=2):
                return
        except psycopg.OperationalError:
            time.sleep(0.5)
    raise RuntimeError("Postgres de test injoignable : Docker Desktop est-il lancé ?")


@pytest.fixture(scope="session")
def postgres():
    subprocess.run(["docker", "rm", "-f", NOM_CONTENEUR], capture_output=True)
    subprocess.run(
        ["docker", "run", "-d", "--rm", "--name", NOM_CONTENEUR,
         "-e", "POSTGRES_PASSWORD=test", "-p", f"127.0.0.1:{PORT}:5432", "postgres:17-alpine"],
        check=True, capture_output=True,
    )
    try:
        _attendre_postgres()
        with psycopg.connect(DSN, autocommit=True) as conn:
            for role in ROLES_SUPABASE:
                conn.execute(f"create role {role} nologin")
        yield DSN
    finally:
        subprocess.run(["docker", "rm", "-f", NOM_CONTENEUR], capture_output=True)


@pytest.fixture
def base(postgres):
    """Schéma public neuf avec schema.sql appliqué ; rend le DSN."""
    with psycopg.connect(postgres, autocommit=True) as conn:
        conn.execute("drop schema if exists public cascade")
        conn.execute("create schema public")
        conn.execute("grant usage on schema public to anon, authenticated, service_role")
        # Supabase donne par défaut tous les droits aux rôles de l'API sur ce qui est créé dans public.
        conn.execute("alter default privileges in schema public grant all on tables to anon, authenticated, service_role")
        conn.execute("alter default privileges in schema public grant all on functions to anon, authenticated, service_role")
        conn.execute(SCHEMA.read_text(encoding="utf-8"))
    return postgres


@pytest.fixture
def conn(base):
    with psycopg.connect(base, autocommit=True) as connexion:
        yield connexion


@pytest.fixture
def campagne(conn):
    return conn.execute(
        "insert into campagnes (nom, secteur, zone, requete_maps, offre) "
        "values ('test', 'expert-comptable', 'Seine-et-Marne', 'expert-comptable Meaux', 'offre de test') "
        "returning id"
    ).fetchone()[0]


@pytest.fixture
def ajouter_prospects(conn, campagne):
    """Insère n prospects fictifs (domaines en .test) et rend leurs id dans l'ordre de création."""
    def _ajouter(n, statut="nouveau", **colonnes):
        ids = []
        for i in range(n):
            suffixe = conn.execute("select count(*) from prospects").fetchone()[0]
            valeurs = {
                "campagne_id": campagne,
                "nom_entreprise": f"Cabinet fictif {suffixe}",
                "domaine": f"cabinet-{suffixe}.test",
                "site_url": f"https://cabinet-{suffixe}.test",
                "statut": statut,
                **colonnes,
            }
            noms = ", ".join(valeurs)
            marques = ", ".join(["%s"] * len(valeurs))
            ids.append(conn.execute(
                f"insert into prospects ({noms}) values ({marques}) returning id", list(valeurs.values())
            ).fetchone()[0])
            # created_at distinct pour un ordre de réservation déterministe
            conn.execute("update prospects set created_at = now() - make_interval(secs => %s) where id = %s",
                         (1000 - suffixe, ids[-1]))
        return ids
    return _ajouter
