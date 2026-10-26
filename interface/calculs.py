"""Entonnoir et coût de l'IA, calculés à partir des comptages lus dans la base."""
from collections import namedtuple

Etape = namedtuple("Etape", "statut libelle workflow")

# Ordre de la chaîne (cahier des charges, section 3, « Statuts »).
ETAPES = (
    Etape("nouveau", "Repérés", "WF-01"),
    Etape("identifie", "Identifiés", "WF-02"),
    Etape("email_ok", "Email trouvé", "WF-03"),
    Etape("scrape", "Site lu", "WF-04"),
    Etape("analyse", "Analysés", "WF-05"),
    Etape("brouillon", "Rédigés", "WF-06"),
    Etape("valide", "Validés", "WF-07"),
    Etape("envoye", "Envoyés", "WF-08"),
    Etape("repondu", "Réponses", "WF-09"),
)
_INDEX = {e.statut: i for i, e in enumerate(ETAPES)}

# Dernière étape atteinte par un cabinet écarté, d'après la raison : le workflow qui l'écarte travaille sur les
# cabinets de l'étape précédente. Erreur technique ou raison absente : on ne sait pas, on compte le premier stade.
_ETAPE_DE_L_ECART = {
    "sans_site": "nouveau", "hors_zone": "nouveau", "siren_introuvable": "nouveau", "entreprise_fermee": "nouveau",
    "dirigeant_personne_morale": "nouveau", "doublon_siren": "nouveau",
    "email_introuvable": "identifie", "email_non_nominatif": "identifie", "deja_desinscrit": "identifie",
    "site_inaccessible": "email_ok", "contenu_insuffisant": "email_ok",
    "hors_cible": "scrape", "citation_non_verifiee": "scrape",
    "controle_redaction": "analyse",
    "rejete_humain": "brouillon",
    "rebond": "envoye",
}

RAISONS = {
    "sans_site": "Sans site web",
    "hors_zone": "Hors zone",
    "siren_introuvable": "SIREN introuvable",
    "entreprise_fermee": "Entreprise fermée",
    "dirigeant_personne_morale": "Dirigeant personne morale",
    "doublon_siren": "Doublon (même SIREN)",
    "email_introuvable": "Email introuvable",
    "email_non_nominatif": "Email non nominatif",
    "deja_desinscrit": "Déjà désinscrit",
    "site_inaccessible": "Site inaccessible",
    "contenu_insuffisant": "Contenu insuffisant",
    "hors_cible": "Hors cible",
    "citation_non_verifiee": "Citation non vérifiée",
    "controle_redaction": "Échec des contrôles de rédaction",
    "rejete_humain": "Rejeté à la validation",
    "rebond": "Rebond",
    "erreur_technique": "Erreur technique répétée",
}

STATUTS = {e.statut: e.libelle for e in ETAPES} | {"ecarte": "Écartés", "desinscrit": "Désinscrits"}

# Libellé d'un seul cabinet (pastilles de statut) et famille de couleur.
STATUT_SINGULIER = {
    "nouveau": "Repéré", "identifie": "Identifié", "email_ok": "Email trouvé", "scrape": "Site lu",
    "analyse": "Analysé", "brouillon": "À relire", "valide": "Validé", "envoye": "Envoyé", "repondu": "A répondu",
    "ecarte": "Écarté", "desinscrit": "Désinscrit",
}
FAMILLE_STATUT = {
    "nouveau": "cours", "identifie": "cours", "email_ok": "cours", "scrape": "cours", "analyse": "cours",
    "brouillon": "relire", "valide": "ok", "envoye": "ok", "repondu": "ok", "ecarte": "neutre",
    "desinscrit": "alerte",
}

# Prix par million de tokens (entrée, sortie), relevés dans la documentation de l'API le 26/10/2026.
MODELES = {"WF-05": ("claude-haiku-5-5", 0.10, 0.50), "WF-06": ("claude-sonnet-5-5", 2.00, 10.00)}


def etape_atteinte(statut, raison):
    """Index dans ETAPES de l'étape la plus avancée atteinte par un cabinet."""
    if statut in _INDEX:
        return _INDEX[statut]
    if statut == "desinscrit":
        return _INDEX["envoye"]
    return _INDEX[_ETAPE_DE_L_ECART.get(raison, "nouveau")]


def entonnoir(lignes):
    """lignes : (statut, raison_ecart, nombre). Rend une ligne par étape : atteint (au moins cette étape), présents
    (encore à cette étape), sortis (écartés à cette étape), taux (atteint / atteint de l'étape précédente)."""
    atteint = [0] * len(ETAPES)
    presents = [0] * len(ETAPES)
    sortis = [0] * len(ETAPES)
    for statut, raison, nombre in lignes:
        i = etape_atteinte(statut, raison)
        for j in range(i + 1):
            atteint[j] += nombre
        if statut in _INDEX:
            presents[i] += nombre
        elif statut == "ecarte":
            sortis[i] += nombre
    resultat = []
    for i, etape in enumerate(ETAPES):
        precedent = atteint[i - 1] if i else 0
        resultat.append({
            "statut": etape.statut, "libelle": etape.libelle, "workflow": etape.workflow,
            "atteint": atteint[i], "presents": presents[i], "sortis": sortis[i],
            "taux": atteint[i] / precedent if precedent else None,
        })
    return resultat


def cout_ia(bilans):
    """bilans : (workflow, tokens_entree, tokens_sortie) des événements « lot ». Rend le coût estimé en dollars."""
    cumuls = {}
    for workflow, entree, sortie in bilans:
        if workflow not in MODELES:
            continue
        c = cumuls.setdefault(workflow, [0, 0])
        c[0] += entree or 0
        c[1] += sortie or 0
    workflows = []
    for workflow, (entree, sortie) in sorted(cumuls.items()):
        modele, prix_entree, prix_sortie = MODELES[workflow]
        workflows.append({"workflow": workflow, "modele": modele, "tokens_entree": entree, "tokens_sortie": sortie,
                          "dollars": entree * prix_entree / 1e6 + sortie * prix_sortie / 1e6})
    return {"workflows": workflows, "total": sum(w["dollars"] for w in workflows)}
