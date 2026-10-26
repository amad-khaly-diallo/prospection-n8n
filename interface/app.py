"""Interface de consultation de la machine de prospection (plan docs/plans/2026-10-27-interface.md).

Lecture seule : aucune route n'écrit, la base est lue par le rôle interface_lecture en transaction read only.
Lancement : uvicorn interface.app:app (service « interface » de docker-compose.yml).
"""
import os
import uuid
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from interface import format as fmt
from interface.calculs import ETAPES, FAMILLE_STATUT, RAISONS, STATUT_SINGULIER, STATUTS, cout_ia, entonnoir
from interface.donnees import BaseIndisponible, Donnees

DOSSIER = Path(__file__).resolve().parent

CSP = ("default-src 'self'; script-src 'self'; style-src 'self' https://fonts.googleapis.com; "
       "font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; base-uri 'none'; "
       "form-action 'self'; frame-ancestors 'none'")

# Onglets de la liste des entreprises : un statut seul, ou un groupe de statuts.
GROUPES = {
    "en_cours": ("En cours", {"nouveau", "identifie", "email_ok", "scrape", "analyse"}),
    "brouillon": ("Rédigés", {"brouillon"}),
    "suivis": ("Validés et envoyés", {"valide", "envoye", "repondu"}),
    "ecarte": ("Écartés", {"ecarte", "desinscrit"}),
}
ZONES = {"dans": "77, 93, 94", "hors": "Hors zone"}
TRIS = {
    "maj": lambda e: e["updated_at"],
    "nom": lambda e: fmt.sans_accents(e["nom_entreprise"]),
    "commune": lambda e: (fmt.sans_accents(e["ville"] or "~"), e["code_postal"] or ""),
    "statut": lambda e: (_rang_statut(e["statut"]), fmt.sans_accents(e["nom_entreprise"])),
}
DECISIONS = {"en_attente": "À relire", "valide": "Validés", "rejete": "Rejetés"}
NIVEAUX = {"info": "Info", "alerte": "Alerte", "erreur": "Erreur"}


def _rang_statut(statut):
    ordre = [e.statut for e in ETAPES] + ["desinscrit", "ecarte"]
    return ordre.index(statut) if statut in ordre else len(ordre)


def _uuid(valeur):
    try:
        return str(uuid.UUID(valeur))
    except (ValueError, TypeError):
        return None


def creer_app(dsn):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    donnees = Donnees(dsn)
    gabarits = Jinja2Templates(directory=DOSSIER / "templates")
    env = gabarits.env
    env.filters.update(relatif=fmt.relatif, date=fmt.date_complete, nombre=fmt.nombre, dollars=fmt.dollars,
                       pourcent=fmt.pourcent, mots=fmt.compter_mots)
    env.globals.update(STATUTS=STATUTS, STATUT_SINGULIER=STATUT_SINGULIER, FAMILLE_STATUT=FAMILLE_STATUT,
                       RAISONS=RAISONS, surligner=fmt.surligner, separer_pied=fmt.separer_pied)
    app.mount("/static", StaticFiles(directory=DOSSIER / "static"), name="static")

    @app.middleware("http")
    async def en_tetes(request, call_next):
        reponse = await call_next(request)
        reponse.headers["Content-Security-Policy"] = CSP
        reponse.headers["X-Content-Type-Options"] = "nosniff"
        reponse.headers["Referrer-Policy"] = "no-referrer"
        reponse.headers["X-Frame-Options"] = "DENY"
        if not request.url.path.startswith("/static/"):
            reponse.headers["Cache-Control"] = "no-store"  # pages avec données personnelles
        return reponse

    def page(request, gabarit, contexte, statut=200):
        return gabarits.TemplateResponse(request, gabarit, {"page": gabarit.split(".")[0], **contexte},
                                         status_code=statut)

    @app.exception_handler(BaseIndisponible)
    async def base_indisponible(request, exc):
        titre = "Connexion à configurer" if exc.url_absente else "Base injoignable"
        return page(request, "erreur.html", {"titre": titre, "exc": exc}, 503)

    @app.get("/", response_class=HTMLResponse)
    def vue_d_ensemble(request: Request):
        d = donnees.vue_d_ensemble()
        etapes = entonnoir(d["comptages"])
        return page(request, "accueil.html", {
            **d,
            "etapes": etapes,
            "maximum": max([e["atteint"] for e in etapes] + [1]),
            "total": etapes[0]["atteint"],
            "cout": cout_ia(d["bilans"]),
        })

    @app.get("/entreprises", response_class=HTMLResponse)
    def entreprises(request: Request, statut: str = "", zone: str = "", q: str = "", tri: str = "maj"):
        toutes = donnees.entreprises()
        statut = statut if statut in GROUPES or statut in STATUTS else ""
        zone = zone if zone in ZONES else ""
        tri = tri if tri in TRIS else "maj"
        q = q.strip()[:100]
        liste = toutes
        if statut:
            garder = GROUPES[statut][1] if statut in GROUPES else {statut}
            liste = [e for e in liste if e["statut"] in garder]
        if zone:
            liste = [e for e in liste if e["dans_zone"] == (zone == "dans")]
        if q:
            cherche = fmt.sans_accents(q)
            liste = [e for e in liste if any(cherche in fmt.sans_accents(e[c] or "") for c in
                                             ("nom_entreprise", "ville", "code_postal", "domaine", "dirigeant_nom"))]
        liste = sorted(liste, key=TRIS[tri], reverse=(tri == "maj"))
        effectifs = {cle: sum(1 for e in toutes if e["statut"] in statuts) for cle, (_, statuts) in GROUPES.items()}
        return page(request, "entreprises.html", {
            "entreprises": liste, "total": len(toutes), "effectifs": effectifs, "groupes": GROUPES,
            "zones": ZONES, "filtre": {"statut": statut, "zone": zone, "q": q, "tri": tri},
        })

    @app.get("/entreprises/{prospect_id}", response_class=HTMLResponse)
    def fiche(request: Request, prospect_id: str):
        ident = _uuid(prospect_id)
        f = donnees.fiche(ident) if ident else None
        if f is None:
            return page(request, "introuvable.html", {"quoi": "Cabinet"}, 404)
        return page(request, "fiche.html", f)

    @app.get("/messages", response_class=HTMLResponse)
    def messages(request: Request, decision: str = "en_attente", id: str = ""):
        d = donnees.messages()
        tous = d["messages"]
        decision = decision if decision in DECISIONS or decision == "tous" else "en_attente"

        def dans(m, cle):
            # « À relire » : seulement les brouillons d'un prospect encore « brouillon » (un prospect écarté après
            # trois échecs d'envoi garde un message en_attente qui ne sera plus jamais proposé).
            return m["decision"] == cle and (cle != "en_attente" or m["statut"] == "brouillon")

        liste = tous if decision == "tous" else [m for m in tous if dans(m, decision)]
        ident = _uuid(id)
        choisi = next((m for m in tous if str(m["id"]) == ident), None) if ident else None
        if choisi is None and liste:
            choisi = liste[0]
        position = next((i for i, m in enumerate(liste) if choisi and m["id"] == choisi["id"]), None)
        return page(request, "messages.html", {
            "messages": liste, "choisi": choisi, "campagne": d["campagne"], "decision": decision,
            "decisions": DECISIONS, "effectifs": {k: sum(1 for m in tous if dans(m, k)) for k in DECISIONS},
            "total": len(tous), "position": position,
            "precedent": liste[position - 1] if position else None,
            "suivant": liste[position + 1] if position is not None and position + 1 < len(liste) else None,
        })

    @app.get("/journal", response_class=HTMLResponse)
    def journal(request: Request, niveau: str = ""):
        niveau = niveau if niveau in NIVEAUX else ""
        return page(request, "journal.html", {"evenements": donnees.journal(niveau or None), "niveau": niveau,
                                              "niveaux": NIVEAUX})

    @app.exception_handler(404)
    async def introuvable(request, exc):
        return page(request, "introuvable.html", {"quoi": "Page"}, 404)

    return app


app = creer_app(os.environ.get("INTERFACE_DATABASE_URL"))
