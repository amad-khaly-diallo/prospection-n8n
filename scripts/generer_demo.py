"""Génère interface/demo/demo.sql : une campagne et des cabinets entièrement fictifs pour le mode démo.

Aucune donnée réelle (règle 3 de CLAUDE.md) : noms inventés, domaines en .example (réservé, RFC 2606), SIREN
fictifs commençant par 000, emails en .example. Seules les communes sont réelles (géographie publique).
Usage : .venv/bin/python scripts/generer_demo.py
"""
import random
import uuid
from pathlib import Path

SORTIE = Path(__file__).resolve().parent.parent / "interface" / "demo" / "demo.sql"
graine = random.Random(2610)

COMMUNES = [
    ("Meaux", "77100"), ("Chelles", "77500"), ("Melun", "77000"), ("Lagny-sur-Marne", "77400"), ("Torcy", "77200"),
    ("Pontault-Combault", "77340"), ("Savigny-le-Temple", "77176"), ("Bussy-Saint-Georges", "77600"),
    ("Ozoir-la-Ferrière", "77330"), ("Brie-Comte-Robert", "77170"), ("Roissy-en-Brie", "77680"),
    ("Combs-la-Ville", "77380"), ("Fontainebleau", "77300"), ("Coulommiers", "77120"), ("Provins", "77160"),
    ("Montreuil", "93100"), ("Noisy-le-Grand", "93160"), ("Bobigny", "93000"), ("Créteil", "94000"),
    ("Vincennes", "94300"), ("Saint-Maur-des-Fossés", "94100"), ("Nogent-sur-Marne", "94130"),
]
HORS_ZONE = [("Paris", "75011"), ("Paris", "75012"), ("Versailles", "78000"), ("Évry-Courcouronnes", "91000")]
NOMS = ["Aubert", "Brunet", "Carpentier", "Delorme", "Fabre", "Garnier", "Hamon", "Jacquet", "Lebrun", "Marchal",
        "Noël", "Perrin", "Renaud", "Sauvage", "Tessier", "Vasseur", "Charpentier", "Leclerc", "Masson", "Picard",
        "Rolland", "Besnard", "Collin", "Duval", "Guérin", "Lemaire", "Morel", "Poulain", "Royer", "Thibault",
        "Barbier", "Caron", "Dumont", "Gauthier", "Huet", "Langlois", "Mallet", "Paris", "Rey", "Schmitt"]
PRENOMS = ["Claire", "Julien", "Nathalie", "Olivier", "Sophie", "Thomas", "Isabelle", "Laurent", "Céline", "Marc",
           "Émilie", "Nicolas", "Valérie", "Pierre", "Aurélie", "Stéphane", "Hélène", "Christophe", "Sandrine",
           "Vincent", "Delphine", "Arnaud", "Karine", "Benoît"]
FORMES = ["Cabinet {n}", "{n} & Associés", "{n} Expertise Comptable", "Fiduciaire {n}", "{n} Conseil et Audit",
          "Compta {v} {n}", "{n} Gestion", "Atelier comptable {n}"]

# (activité, piste, citation, paragraphe du site contenant la citation)
ANALYSES = [
    ("Cabinet qui accompagne commerçants, artisans et PME de l'est francilien, de la tenue au bilan.",
     "Une partie des clients vend en ligne et exporte ses factures depuis sa boutique.",
     "Nous accompagnons de nombreux commerçants qui vendent en ligne et facturent depuis leur boutique",
     "## Nos clients\n\nNous accompagnons de nombreux commerçants qui vendent en ligne et facturent depuis leur "
     "boutique. Nous prenons en charge leur TVA, leurs déclarations et leur bilan annuel."),
    ("Expertise comptable pour TPE et PME du bâtiment et de l'artisanat.",
     "Les artisans établissent souvent leurs devis et factures dans un logiciel métier du bâtiment.",
     "nos clients artisans du bâtiment éditent leurs devis et factures depuis leur logiciel métier",
     "## Artisans et bâtiment\n\nDepuis vingt ans, nos clients artisans du bâtiment éditent leurs devis et "
     "factures depuis leur logiciel métier ; nous récupérons chaque mois leurs exports."),
    ("Cabinet orienté professions libérales et sociétés de services, avec une offre de conseil en gestion.",
     "Le cabinet prépare déjà ses clients à la réforme de la facture électronique.",
     "Nous préparons nos clients à la généralisation de la facture électronique",
     "## Actualités\n\nRéforme 2026 : nous préparons nos clients à la généralisation de la facture électronique "
     "et au choix de leur plateforme agréée."),
    ("Cabinet généraliste pour PME, restaurateurs et commerces de proximité.",
     "Les restaurateurs facturent depuis leur caisse enregistreuse, ce qui demande un raccordement spécifique.",
     "les restaurateurs que nous suivons facturent directement depuis leur logiciel de caisse",
     "## Restauration\n\nLa plupart des restaurateurs que nous suivons facturent directement depuis leur logiciel "
     "de caisse. Nous les aidons à fiabiliser leurs clôtures."),
    ("Expertise comptable et paie pour PME industrielles et de négoce.",
     "Des clients émettent leurs factures depuis un ERP ou un tableur maison.",
     "certaines PME clientes produisent encore leurs factures sur tableur",
     "## Notre approche\n\nNous savons que certaines PME clientes produisent encore leurs factures sur tableur. "
     "Nous les accompagnons vers des outils plus sûrs, à leur rythme."),
    ("Cabinet qui suit des e-commerçants et des créateurs de boutiques en ligne.",
     "Les ventes passent par Shopify ou WooCommerce, dont les factures devront rejoindre une plateforme agréée.",
     "vos ventes Shopify ou WooCommerce sont intégrées automatiquement dans votre comptabilité",
     "## E-commerce\n\nAvec nous, vos ventes Shopify ou WooCommerce sont intégrées automatiquement dans votre "
     "comptabilité, et votre TVA intracommunautaire est suivie."),
]

OUVERTURES = [
    "Votre site précise : « {cit} ».",
    "Sur votre site, on lit : « {cit} ».",
    "J'ai lu sur votre site : « {cit} ».",
]
CORPS = [
    "{ouv} Je suis développeur et je relie l'outil où naissent les factures "
    "à une plateforme agréée, sans changer leurs habitudes. Certains de vos clients PME facturent-ils "
    "depuis un outil qu'un logiciel de facturation standard ne remplacera pas ? Je peux vous montrer le principe "
    "sur un export anonymisé. Le cabinet reste votre conseil sur la partie fiscale. Auriez-vous quinze minutes "
    "cette semaine ou la suivante ?",
    "{ouv} Je développe des raccordements entre les outils de facturation existants et les plateformes agréées, "
    "pour que vos clients n'aient pas à changer de logiciel avant 2026. J'aimerais savoir si certains d'entre eux "
    "facturent depuis un outil difficile à remplacer. Une démonstration sur un export anonymisé est possible, et "
    "vous restez leur conseil sur le volet fiscal. Pourriez-vous m'accorder quinze minutes d'échange ?",
]
OBJETS = ["facturation de vos clients PME", "vos clients et la facture électronique", "outils de facturation de vos clients",
          "une question sur vos clients", "facture électronique et logiciels métier"]

EXPEDITEUR = ("Alex", "Durand", "https://alex-durand.example")
PIED = ("{p} {n}\nDéveloppeur, raccordement à la facture électronique\n{s}\n\n"
        "Vos coordonnées professionnelles proviennent de sources publiques\n"
        "(fiche Google, annuaire des entreprises, site de votre société).\n"
        "Pour ne plus recevoir de message de ma part, répondez « stop ».").format(
    p=EXPEDITEUR[0], n=EXPEDITEUR[1], s=EXPEDITEUR[2])

# (statut, raison, nombre)
REPARTITION = [
    ("brouillon", None, 17), ("analyse", None, 1), ("scrape", None, 2), ("identifie", None, 4), ("nouveau", None, 3),
    ("valide", None, 2), ("envoye", None, 1),
    ("ecarte", "hors_zone", 12), ("ecarte", "siren_introuvable", 14), ("ecarte", "email_introuvable", 17),
    ("ecarte", "dirigeant_personne_morale", 5), ("ecarte", "doublon_siren", 3), ("ecarte", "contenu_insuffisant", 4),
    ("ecarte", "site_inaccessible", 2), ("ecarte", "hors_cible", 2), ("ecarte", "controle_redaction", 1),
]
AVEC_ANALYSE = {"brouillon", "analyse", "valide", "envoye"}
AVEC_EMAIL = AVEC_ANALYSE | {"scrape"}


def q(valeur):
    if valeur is None:
        return "null"
    if isinstance(valeur, bool):
        return "true" if valeur else "false"
    if isinstance(valeur, (int, float)):
        return str(valeur)
    return "'" + str(valeur).replace("'", "''") + "'"


def slug(texte):
    remplacements = str.maketrans("àâäéèêëîïôöùûüç&", "aaaeeeeiioouuuc-")
    brut = texte.lower().translate(remplacements)
    return "-".join("".join(c if c.isalnum() else " " for c in brut).split())


def main():
    lignes = ["-- Mode démo : données entièrement fictives, générées par scripts/generer_demo.py. Ne pas modifier à la main.",
              "begin;"]
    campagne = str(uuid.UUID(int=graine.getrandbits(128), version=4))
    lignes.append(
        "insert into campagnes (id, nom, secteur, zone, requete_maps, offre, quota_jour, expediteur_prenom, "
        "expediteur_nom, expediteur_site) values "
        f"({q(campagne)}, 'Experts-comptables 77 et est parisien', 'expert-comptable', 'Seine-et-Marne et est parisien', "
        "'expert-comptable', 'Je relie l''outil où naissent les factures de vos clients PME à une plateforme agréée, "
        f"sans changer leurs habitudes.', 5, {q(EXPEDITEUR[0])}, {q(EXPEDITEUR[1])}, {q(EXPEDITEUR[2])});")

    noms_pris = set()
    numero = 0
    for statut, raison, nombre in REPARTITION:
        for _ in range(nombre):
            numero += 1
            pid = str(uuid.UUID(int=graine.getrandbits(128), version=4))
            ville, cp = graine.choice(HORS_ZONE if raison == "hors_zone" else COMMUNES)
            while True:
                nom_famille = graine.choice(NOMS)
                nom = graine.choice(FORMES).format(n=nom_famille, v=ville.split("-")[0])
                if nom not in noms_pris:
                    noms_pris.add(nom)
                    break
            domaine = slug(nom) + ".example"
            age_h = graine.randint(2, 140)
            maj_h = graine.randint(0, min(age_h, 30)) if statut in AVEC_ANALYSE else graine.randint(0, age_h)
            identifie = statut not in ("nouveau",) and raison not in ("hors_zone", "siren_introuvable")
            prenom = graine.choice(PRENOMS) if identifie and raison != "dirigeant_personne_morale" else None
            dirigeant = graine.choice(NOMS) if prenom else None
            email = (f"{slug(prenom)}.{slug(dirigeant)}@{domaine}" if prenom and statut in AVEC_EMAIL
                     or raison in ("contenu_insuffisant", "site_inaccessible", "hors_cible", "controle_redaction")
                     else None)
            if email and not prenom:
                prenom, dirigeant = graine.choice(PRENOMS), graine.choice(NOMS)
                email = f"{slug(prenom)}.{slug(dirigeant)}@{domaine}"
            siren = f"000{numero:06d}" if identifie else None
            telephone = f"01 {graine.randint(40, 79)} {graine.randint(10, 99)} {graine.randint(10, 99)} {graine.randint(10, 99)}"
            tentatives = graine.choice([0, 0, 0, 1]) if statut in ("identifie", "nouveau") else 0
            erreur = "Firecrawl : délai dépassé (fictif)" if tentatives else None
            lignes.append(
                "insert into prospects (id, campagne_id, place_id, nom_entreprise, domaine, site_url, telephone, "
                "code_postal, ville, siren, dirigeant_prenom, dirigeant_nom, email, statut, raison_ecart, tentatives, "
                "derniere_erreur, created_at, updated_at) values "
                f"({q(pid)}, {q(campagne)}, {q('demo-' + str(numero))}, {q(nom)}, {q(domaine)}, "
                f"{q('https://www.' + domaine)}, {q(telephone)}, {q(cp)}, {q(ville)}, {q(siren)}, {q(prenom)}, "
                f"{q(dirigeant)}, {q(email)}, {q(statut)}, {q(raison)}, {tentatives}, {q(erreur)}, "
                f"now() - interval '{age_h} hours', now() - interval '{maj_h} hours' - interval '{graine.randint(0, 59)} minutes');")

            if statut in AVEC_ANALYSE or statut == "scrape" or raison in ("hors_cible", "controle_redaction"):
                activite, piste, citation, paragraphe = graine.choice(ANALYSES)
                markdown = (f"--- PAGE : https://www.{domaine}/ ---\n# {nom}\n\nExpertise comptable à {ville} "
                            f"depuis {graine.randint(1985, 2018)}.\n\n{paragraphe}\n\n--- PAGE : https://www.{domaine}/"
                            "missions ---\n## Missions\n\n- Tenue et révision comptable\n- Bilans et liasses fiscales\n"
                            "- Paie et social\n- Conseil en gestion et prévisionnel")
                if statut == "scrape":
                    lignes.append(f"insert into analyses (prospect_id, markdown_source) values ({q(pid)}, {q(markdown)});")
                else:
                    hors_cible = raison == "hors_cible"
                    lignes.append(
                        "insert into analyses (prospect_id, markdown_source, pertinent, activite, opportunite, citation, "
                        "citation_verifiee, confiance, modele, prompt_version, tokens_entree, tokens_sortie) values "
                        f"({q(pid)}, {q(markdown)}, {q(not hors_cible)}, "
                        f"{q('Cabinet tourné vers une clientèle de particuliers.' if hors_cible else activite)}, "
                        f"{q('Aucune piste : peu de clients PME.' if hors_cible else piste)}, {q(citation)}, true, "
                        f"{q('basse' if hors_cible else graine.choice(['haute', 'moyenne', 'moyenne', 'moyenne']))}, "
                        f"'claude-haiku-5-5', 'analyse_v1', {graine.randint(4800, 7200)}, {graine.randint(420, 760)});")
                if statut in ("brouillon", "valide", "envoye"):
                    ouverture = graine.choice(OUVERTURES).format(cit=citation[0].upper() + citation[1:])
                    corps = f"Bonjour {prenom},\n\n" + graine.choice(CORPS).format(ouv=ouverture) + "\n\n" + PIED
                    decision = {"brouillon": "en_attente", "valide": "valide", "envoye": "valide"}[statut]
                    lignes.append(
                        "insert into messages (prospect_id, objet, corps, prompt_version, decision, decide_at, envoye_at) "
                        f"values ({q(pid)}, {q(graine.choice(OBJETS))}, {q(corps)}, 'redaction_v1', {q(decision)}, "
                        f"{'now() - interval ' + q(str(maj_h) + ' hours') if decision == 'valide' else 'null'}, "
                        f"{'now() - interval ' + q(str(maj_h) + ' hours') if statut == 'envoye' else 'null'});")
            if erreur:
                lignes.append("insert into evenements (prospect_id, workflow, niveau, message, created_at) values "
                              f"({q(pid)}, 'WF-04', 'erreur', {q(erreur)}, now() - interval '{maj_h} hours');")
            if raison == "controle_redaction":
                lignes.append("insert into evenements (prospect_id, workflow, niveau, message, detail, created_at) values "
                              f"({q(pid)}, 'WF-06', 'info', 'email écarté après deux essais', "
                              "'{\"controles_rates\": [\"objet de 7 mots (3 à 6 attendus)\"]}', "
                              f"now() - interval '{maj_h} hours');")

    bilans = [
        ("WF-01", "info", "lot inséré", '{"recues": 10, "inserees": 7, "ecartees": 3}', 130),
        ("WF-02", "info", "lot identifié", '{"identifies": 6, "ecartes": 4}', 100),
        ("WF-03", "alerte", "crédits Dropcontact bas", '{"restants": 28}', 60),
        ("WF-05", "info", "lot analysé", '{"analyses": 10, "ecartes": 0, "inchanges": 0, "tokens_entree": 61240, "tokens_sortie": 5890}', 28),
        ("WF-05", "info", "lot analysé", '{"analyses": 8, "ecartes": 1, "inchanges": 0, "tokens_entree": 54058, "tokens_sortie": 5251}', 27),
        ("WF-06", "info", "lot rédigé", '{"brouillons": 10, "ecartes": 0, "inchanges": 0, "tokens_entree": 12010, "tokens_sortie": 2790}', 3),
        ("WF-06", "info", "lot rédigé", '{"brouillons": 7, "ecartes": 1, "inchanges": 0, "tokens_entree": 9958, "tokens_sortie": 2287}', 2),
    ]
    for workflow, niveau, message, detail, heures in bilans:
        lignes.append("insert into evenements (workflow, niveau, message, detail, created_at) values "
                      f"({q(workflow)}, {q(niveau)}, {q(message)}, {q(detail)}, now() - interval '{heures} hours');")
    lignes.append("commit;")
    SORTIE.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"{SORTIE.name} : {numero} cabinets fictifs")


if __name__ == "__main__":
    main()
