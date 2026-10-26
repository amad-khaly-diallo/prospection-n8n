"""Lecture de la base, par les seules vues du schéma « interface », dans une transaction en lecture seule."""
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row


class BaseIndisponible(Exception):
    """URL absente ou base injoignable : l'interface affiche une page d'aide au lieu d'une erreur 500."""

    def __init__(self, message, url_absente=False):
        super().__init__(message)
        self.url_absente = url_absente


class Donnees:
    def __init__(self, dsn):
        self.dsn = dsn

    @contextmanager
    def connexion(self):
        if not self.dsn:
            raise BaseIndisponible("INTERFACE_DATABASE_URL n'est pas définie.", url_absente=True)
        try:
            conn = psycopg.connect(self.dsn, connect_timeout=5, row_factory=dict_row)
        except psycopg.OperationalError as exc:
            # Le message de libpq ne contient jamais le mot de passe ; on n'en garde que la première ligne.
            message = str(exc).strip().splitlines()[0][:300] if str(exc).strip() else ""
            raise BaseIndisponible(message) from None
        except psycopg.Error:
            # URL mal formée : psycopg recopie l'URL entière, mot de passe compris. Ni message ni trace (relecture du 27/10).
            raise BaseIndisponible("URL de connexion mal formée : vérifier INTERFACE_DATABASE_URL dans .env.") from None
        conn.read_only = True
        try:
            yield conn
        finally:
            conn.rollback()
            conn.close()

    # --- Vue d'ensemble ---------------------------------------------------------------------------------------

    def vue_d_ensemble(self):
        with self.connexion() as c:
            return {
                "campagne": c.execute("select * from interface.campagnes order by active desc, created_at "
                                      "limit 1").fetchone(),
                "comptages": [(r["statut"], r["raison_ecart"], r["n"]) for r in c.execute(
                    "select statut, raison_ecart, count(*) as n from interface.entreprises group by 1, 2")],
                "ecarts": c.execute("select raison_ecart, count(*) as n from interface.entreprises "
                                    "where statut = 'ecarte' group by 1 order by 2 desc, 1").fetchall(),
                "bilans": [(r["workflow"], r["entree"], r["sortie"]) for r in c.execute(
                    "select workflow, (detail->>'tokens_entree')::bigint as entree, "
                    "(detail->>'tokens_sortie')::bigint as sortie from interface.evenements "
                    "where niveau = 'info' and detail ? 'tokens_entree'")],
                "a_relire": c.execute("select id, prospect_id, objet, nom_entreprise, ville, updated_at "
                                      "from interface.messages where decision = 'en_attente' and statut = 'brouillon' "
                                      "order by updated_at desc").fetchall(),
                "evenements": c.execute("select * from interface.evenements order by created_at desc, id desc "
                                        "limit 12").fetchall(),
            }

    # --- Entreprises ------------------------------------------------------------------------------------------

    def entreprises(self):
        with self.connexion() as c:
            return c.execute("select * from interface.entreprises order by updated_at desc").fetchall()

    def fiche(self, prospect_id):
        with self.connexion() as c:
            entreprise = c.execute("select * from interface.entreprises where id = %s", (prospect_id,)).fetchone()
            if entreprise is None:
                return None
            return {
                "entreprise": entreprise,
                "analyse": c.execute("select * from interface.analyses where prospect_id = %s",
                                     (prospect_id,)).fetchone(),
                "message": c.execute("select * from interface.messages where prospect_id = %s",
                                     (prospect_id,)).fetchone(),
                "evenements": c.execute("select * from interface.evenements where prospect_id = %s "
                                        "order by created_at desc, id desc limit 50", (prospect_id,)).fetchall(),
                "campagne": c.execute("select * from interface.campagnes where id = %s",
                                      (entreprise["campagne_id"],)).fetchone(),
            }

    # --- Messages ---------------------------------------------------------------------------------------------

    def messages(self):
        with self.connexion() as c:
            return {
                "messages": c.execute("select * from interface.messages order by updated_at desc, id").fetchall(),
                "campagne": c.execute("select * from interface.campagnes order by active desc, created_at "
                                      "limit 1").fetchone(),
            }

    # --- Journal ----------------------------------------------------------------------------------------------

    def journal(self, niveau=None, limite=300):
        with self.connexion() as c:
            if niveau:
                return c.execute("select * from interface.evenements where niveau = %s "
                                 "order by created_at desc, id desc limit %s", (niveau, limite)).fetchall()
            return c.execute("select * from interface.evenements order by created_at desc, id desc limit %s",
                             (limite,)).fetchall()
