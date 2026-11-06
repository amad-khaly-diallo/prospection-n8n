# Palier 1 : feuille de route

Référence : `../facture-electronique/docs/02-cahier-des-charges-prospection.md` (sections 4 à 9).
Condition de passage au palier 2 : 20 brouillons qu'Amad enverrait sous son nom sans hésiter,
et la démo Factur-X de deux minutes prête. Dépense du palier : moins de 10 € (API Claude).

## Décisions du 21/10/2026 (Amad)

- Dépôt séparé `prospection-n8n`, à côté de `facture-electronique`. Il servira de vitrine.
- Plafond de dépense des paliers 1 et 2 : 35 € au total.
- Hébergement : local jusqu'au palier 3 (choix par défaut du cahier, non remis en cause).
- Zone : la campagne reste Seine-et-Marne et est parisien, avec un argument de proximité, pour ne pas changer
  l'allure. Paris n'est pas ajouté. Les cabinets parisiens déjà en base (recherche WF-01 à Paris pour atteindre
  30 fiches) seront mis à part avant WF-06 : à trancher au moment de rédiger les emails.

## Décisions du 23/10/2026 (Amad)

- Domaine principal : `amaddiallo.dev` (déjà acheté chez OVH, DNS gérés par Vercel). Adresse `khaly@amaddiallo.dev`
  en simple redirection (offre « redirect » gratuite du MX Plan OVH), qui suffit pour l'inscription Dropcontact.
  Une vraie boîte (Zimbra Starter) plus tard si besoin. Jamais de prospection depuis ce domaine.
  MX ajoutés dans Vercel le 23/10 par Claude, avec l'accord d'Amad : `mx1`, `mx2`, `mx3.mail.ovh.net` (priorités 1, 5
  et 100), visibles le jour même sur le DNS public.
- Domaine secondaire, pour la prospection : `amaddiallo.fr`, acheté chez OVH avec sa boîte Zimbra Starter, site
  redirigé vers `amaddiallo.dev`. Achat avancé (prévu le 28/10) pour débloquer WF-03 et lancer le préchauffage.
  `amaddiallo.fr` était libre le 23/10 (RDAP de l'AFNIC : 404). Acheté le 25/10 pour un an (expiration
  25/10/2027), DNS chez OVH. Contrôle du 25/10 : MX OVH et SPF `v=spf1 include:mx.ovh.com -all` posés par OVH ;
  DKIM et DMARC restent à faire. Second contrôle du 25/10, après rattachement à Zimbra et création de
  `khaly@amaddiallo.fr` : MX Zimbra (`mx0` à `mx3.mail.ovh.net`), SPF `v=spf1 include:mx.ovh.com ~all`, DKIM
  `ovhmo-selector-1` et `-2` (CNAME vers OVH, clés publiées), DMARC `v=DMARC1; p=none; rua=mailto:khaly@amaddiallo.fr`.
  Préchauffage manuel à partir du 25/10 : premier envoi réel au plus tôt le 8/11.
  Essai vers Gmail le 25/10 : SPF, DKIM et DMARC à PASS. Le mail est arrivé en spam (domaine du jour, sans
  réputation) : c'est attendu, le préchauffage doit le corriger.
- Prix relevés le 23/10, à revérifier au panier : `.fr` à 4,99 € HT la première année puis 7,79 € HT (articles de
  juillet 2026), Zimbra Starter à 0,36 € TTC par mois et par compte (page OVHcloud). Environ 15 € la première
  année pour les deux boîtes et le domaine.

## Où on s'est arrêté (06/11/2026)

- Pied RGPD tranché par Amad : lien vers `amaddiallo.dev/donnees`, entrepreneur individuel ; contrats Dropcontact
  et Anthropic lus (`docs/juridique/2026-10-27-information-rgpd-premier-email.md`, section 9).
- `redaction_v2` écrit (`prompts/redaction_v2.md`, recopié dans WF-06, 74 tests WF-06 passés) : pied corrigé, corps
  visé 60 à 80 mots, objet 3 à 5 mots. **WF-06 à réimporter dans n8n.**
- Texte de la page : `docs/juridique/page-donnees.md` (SIREN, adresse, quelques lieux de traitement à remplir par
  Amad), à mettre en ligne avant tout envoi réel.
- Fonction `remettre_en_redaction(version)` ajoutée au schéma, testée (vue échouer puis passer ; 805 tests passés)
  et appliquée sur Supabase le 06/11. Identité d'Amad (SIREN, adresse de domiciliation) écrite sur la page.
- Amad n'avait validé aucun brouillon v1 : trop semblables, rien sur l'intérêt du cabinet. **`redaction_v3`**
  (`prompts/redaction_v3.md`) : son message, retravaillé avec lui (demande d'avis d'un expert-comptable, échéance
  PME de septembre 2027 vérifiée sur service-public.gouv.fr). Le corps est un modèle fixe ; le modèle d'IA ne
  donne que la clientèle (« d'artisans »…). 806 tests passés. `redaction_v2` n'a jamais servi.
- Pile relancée et WF-06 v3 importé le 06/11. Au démarrage de Docker, WF-07 a reproposé les 17 brouillons v1 sur
  Telegram (06/11, 14 h et 15 h, heure de Paris) : `remettre_en_redaction('redaction_v3')` a rendu 0, comme prévu
  (attente de moins de 50 h). Amad ne clique pas sur ces messages. **Reprise : à partir du dimanche 08/11 vers 17 h
  (heure de Paris), avant le lundi 9 h**, relancer `select remettre_en_redaction('redaction_v3')` (17 attendus), puis
  lancer WF-06 ; WF-07 propose les brouillons v3 à partir du lundi 9 h.
- Nouveau point : purge des prospects non contactés dans le mois (engagement de la page), avant le 27/11 environ.

## Où on s'est arrêté (28/10/2026, fin de session)

**Reprise rapide.** Chaîne réelle WF-01 à WF-07 en place. 18 cabinets analysés, 17 brouillons (`redaction_v1`)
proposés sur Telegram par WF-07 (publié, toutes les heures de 9 h à 19 h en semaine, 10 par passage) via le tunnel
`n8n.amaddiallo.dev`. Interface de consultation : http://localhost:8090 (démo fictive : `--profile demo`, port 8081).
Rien n'est envoyé : WF-08 n'existe pas (palier 2, pas avant le 8/11). Dernier état vérifié : 793 tests passés.

À faire ensuite, dans l'ordre :
1. Suivre les décisions d'Amad sur Telegram (`interface` > Messages, ou comptages SQL) ; relire avec lui les brouillons.
2. Décision d'Amad sur le pied de mail RGPD (`docs/juridique/2026-10-27-information-rgpd-premier-email.md` : lien
   vers une page d'information ou non, identité et SIREN, rôle de Dropcontact). Puis `redaction_v2` (pied corrigé,
   corps visé autour de 75 mots, objets plus courts) et régénération des brouillons non validés.
3. Palier 2 : WF-08 Envoi (SMTP `khaly@amaddiallo.fr`, quota 5 par jour, envoi test vers Amad d'abord), WF-09
   réponses et « stop », WF-00 orchestrateur. Rien de réel sans accord d'Amad.
4. Points ouverts : copies d'essai inactives à supprimer dans n8n (WF-05, WF-06, WF-07 « essai ») ; doublon possible
   de message Telegram si n8n reste arrêté plus de 50 h (plan WF-07, section 6) ; Postgres 17 pour la base de n8n.

Détail des jours précédents :


- Chaîne réelle passée de bout en bout jusqu'à **WF-05** : 18 cabinets de la zone en `analyse` (3 en confiance
  haute, 15 en confiance moyenne, toutes les citations vérifiées), 1 écarté en `hors_cible`. 2 cabinets parisiens
  restent en `scrape`, à mettre à part. Formulaire Roissy-en-Brie lancé par Amad le 27/10 : 1 fiche retenue sur 10,
  pas encore passée par WF-02 à WF-05.
- WF-05 vérifié avant la dépense : copie à réponses simulées (5 cas), recette d'injection avec le vrai modèle (deux
  pièges ignorés). Coût du premier lot : 115 298 tokens en entrée, 11 141 en sortie, environ 0,02 $.
- **WF-06 Rédaction IA** écrit le 27/10 : plan, prompt `redaction_v1`, `enregistrer_brouillon`, 646 tests passés,
  importé, essai simulé passé (email retenu, corrigé au second essai, écarté après deux essais, réponse coupée vers
  WF-98). Schéma recollé et expéditeur renseigné par Amad le 27/10. **Premier lot réel le 27/10** (deux passages
  de 10) : 17 `brouillon` (messages `en_attente`, pied de mail présent partout, corps de 79 à 92 mots au découpage
  SQL, objets de 5 à 6 mots), 1 écarté en `controle_redaction` (objet de 7 mots aux deux essais). 21 968 tokens en
  entrée, 5 077 en sortie, environ 0,10 $. Brouillons à lire par Amad dans Supabase (table `messages`) ; les corps
  frôlent la limite de 90 mots et les objets celle de 6 : piste pour `redaction_v2` après lecture.
- **Interface de consultation** (demande d'Amad du 27/10, hors cahier ; plan `docs/plans/2026-10-27-interface.md`,
  `PRODUCT.md`, `DESIGN.md`) : vue d'ensemble (entonnoir, sorties, dépense IA, activité), entreprises filtrables,
  fiche avec citation surlignée dans le texte du site, boîte de lecture des brouillons (raccourcis j / k), journal.
  Lecture seule par le rôle `interface_lecture` et les vues du schéma `interface`. 718 tests passés. Mode démo à
  cabinets fictifs sur http://localhost:8081. Pour les vraies données (http://localhost:8090), Amad :
  1. recolle `supabase/schema.sql` (rôle et vues ; l'application directe par Claude a été refusée) ;
  2. `alter role interface_lecture with login password '…';` dans l'éditeur SQL ;
  3. ajoute `INTERFACE_DATABASE_URL=postgresql://interface_lecture.<ref>:<mot de passe>@<hôte du pooler>:5432/postgres`
     à `.env`, puis `docker compose up -d interface`.
- **WF-07 Validation** écrit le 27/10 (plan `docs/plans/2026-10-27-wf07-validation.md`) : WF-07 (planifié toutes les
  heures de 9 h à 19 h en semaine) propose au plus 10 brouillons, un sous-workflow WF-07b par brouillon envoie le
  message Telegram « Valider / Rejeter » et attend 48 h. `reserver_validation` et `enregistrer_decision` dans le
  schéma, 779 tests passés, importés, **non publiés**. Essai fictif par n8n : texte et échappement justes, chemin
  d'erreur juste, mais **Telegram refuse les boutons vers localhost** : il faut le tunnel (étape 18), prêt dans
  `docker-compose.yml` (profil `tunnel`), marche à suivre dans `docs/plans/2026-10-27-tunnel.md`. Leçon : WF-07 ne se
  lance pas par `n8n execute` (la ligne de commande s'arrête avant les sous-workflows).
  Pour l'activer, Amad : recolle `supabase/schema.sql` ; crée le tunnel (compte Cloudflare, DNS du domaine chez
  Cloudflare) ; puis Claude publie WF-07b et WF-07.
- **28/10 : tunnel en place et WF-07 publié.** `amaddiallo.dev` passé chez Cloudflare (DNS d'OVH > Vercel >
  Cloudflare ; site et MX vérifiés, `amaddiallo.fr` intact), tunnel `prospection-n8n` sain, `n8n.amaddiallo.dev`
  limité à `^/(webhook/|webhook-waiting/|webhook-waiting-telegram$)` (éditeur, API et formulaires fermés, vérifié de
  l'extérieur, contournements compris). Les clics « dans la conversation » arrivent sur `/webhook-waiting-telegram`,
  sans barre oblique : premier filtre trop strict, corrigé. Essai fictif de bout en bout réussi (clic « Valider »
  d'Amad, décision `valide` lue). Fonctions SQL appliquées par Claude (autorisation d'Amad du 27/10). WF-07 propose
  10 brouillons par heure, de 9 h à 19 h en semaine : 17 en attente au 28/10.
- **Pied de mail et RGPD** : recherche du 27/10 dans `docs/juridique/2026-10-27-information-rgpd-premier-email.md`
  (sources CNIL, Légifrance, RGPD). Le pied actuel ne suffit pas : l'email vient de Dropcontact et non de « sources
  publiques » (article 14.2 f, page CNIL du 16/10/2026 sur les adresses reconstituées, sanction KASPR). Pied corrigé
  proposé, avec renvoi vers une page d'information sur le site d'Amad. À trancher par Amad avant le premier envoi
  réel (palier 2) : lien dans le premier email ou non (le cahier dit « sans lien »), contenu de la page (identité,
  SIREN, rôle de Dropcontact, transferts éventuels hors UE). `redaction_v2` intégrera le pied retenu.
- Roissy-en-Brie (27/10) : la fiche retenue a un dirigeant personne morale, écartée par WF-02 ; deux fiches de la
  zone aux sites cassés (certificat, connexion) écartées après 3 échecs. Toujours 18 cabinets analysés.
- Copies inactives à supprimer dans n8n : `WF-05 essai fictif`, `WF-05 essai injection`, `WF-06 essai fictif`,
  `WF-07 essai fictif`, `WF-07b essai fictif`.
- Crédits : Dropcontact environ 28 sur 50 (à vérifier sur le compte) ; Firecrawl environ 27 sur 1 000 ce mois-ci.
- Domaines : `amaddiallo.fr` acheté, boîte `khaly@amaddiallo.fr` (SPF, DKIM, DMARC à PASS), préchauffage manuel
  depuis le 25/10, premier envoi réel au plus tôt le 8/11. `khaly@amaddiallo.dev` en redirection.

Points ouverts : pied de mail (« sources publiques » alors que l'email vient de Dropcontact) à vérifier à une source
officielle avant le premier envoi réel ; purge de l'historique des exécutions n8n ; Postgres 17 pour la base interne
de n8n ; plantage 139 de `n8n execute` à surveiller.

Session Claude : les commandes Docker, `.venv/bin/pytest` et `.venv/bin/python scripts/importer_workflows.py`
sont exclues du bac à sable, mais seulement lancées seules, depuis la racine du dépôt (pas de `&&`, pas de `|`).

## État au 21 octobre 2026

| # | Étape | État | Qui |
| --- | --- | --- | --- |
| 1 | Dépôt, `CLAUDE.md`, `.gitignore`, `.env.example` | Fait | Claude |
| 2 | `supabase/schema.sql` et ses 43 tests (dont deux réservations simultanées) | Fait | Claude |
| 3 | Pile Docker locale : n8n 2.44.5 en mode queue, worker, Redis, Postgres | Fait, tourne sur `http://localhost:5678` | Claude |
| 4 | Compte propriétaire n8n (double authentification) | Fait | Amad |
| 5 | Schéma appliqué sur le projet Supabase | Fait (à rejouer : echec_prospect ajoutée) | Amad (éditeur SQL), ou Claude s'il le lui confie |
| 6 | Première campagne : `supabase/campagne-initiale.sql` prêt et testé, à coller après `schema.sql` | En partie | Amad colle |
| 7 | Bot Telegram (BotFather) et identifiant de chat | Fait | Amad |
| 8 | Comptes gratuits Apify et Firecrawl : faits. Dropcontact demande une adresse pro : à faire avec `khaly@amaddiallo.dev` (décision du 23/10) | En partie | Amad |
| 9 | Clé API Claude dans la Console, petit crédit prépayé (dans le plafond de 35 €) | Fait | Amad |
| 10 | Credentials n8n : `Supabase` (Postgres, certificat de Supabase vérifié) et `Telegram` faits ; Apify, Firecrawl, Claude au fil des workflows | En partie | Amad saisit |
| 11 | WF-98 et WF-99 : écrits, testés, publiés. Essai réel du 21/10 : erreur volontaire, WF-99 en succès (Supabase et Telegram) ; WF-98 en succès | Fait | Claude |
| 12 | WF-01 Sourcing : écrit, testé, publié. Recette « aucun doublon » passée le 21/10 (Meaux, 5 fiches, deux fois : les 3 fiches communes ignorées, 2 nouvelles car Google Maps a varié). 7 prospects en base. Reste : atteindre 30 cabinets | En partie | Amad lance le formulaire |
| 13 | WF-02 Identification : passé le 21/10 sur les 30 cabinets. Après les trois séries de corrections, repassé sur les 20 cabinets remis en attente : 5 identifiés de plus (tous en NAF 69.20Z), 9 « SIREN introuvable », 1 hors cible ; 5 sites en maintenance en attente de nouvelle tentative. Rapprochement par nom corrigé le 26/10, réimporté ; les 9 « SIREN introuvable » remis en `nouveau` (événement « reprise après correction » dans `evenements`), à repasser dans WF-02 | En partie | Claude |
| 14 | WF-03 Email : écrit et testé hors ligne le 22/10 (plan `docs/plans/2026-10-22-wf03-email.md`). Compte et credential Dropcontact créés le 25/10. Importé le 25/10 ; essai dans n8n sur une copie à données fictives (base, Dropcontact et WF-98 remplacés), les quatre cas passent. Premier lot réel le 25/10, avec l'accord d'Amad : 10 prospects, 5 crédits consommés (45 restants), 5 sans email, 5 emails nominatifs écartés à tort (qualification en français, voir le plan, section 6). Corrigé, testé, réimporté. Reste : reprendre ces 5 prospects | En partie | Claude ; Amad décide de la reprise |
| 15 | WF-04 Scraping : écrit le 25/10 (plan `docs/plans/2026-10-25-wf04-scraping.md`). 412 tests passés, schéma recollé dans Supabase par Amad. Importé ; essai dans n8n sur une copie à données fictives : site normal, site injoignable, site presque vide, tous conformes. Premier lot réel le 25/10 sur les 5 emails trouvés : 4 `scrape`, 1 `contenu_insuffisant` (domaine repris par un site de spam). Choix des pages et assemblage améliorés après ce lot (plan, section 5), 431 tests passés, réimporté. Les 4 cabinets lus par l'ancienne version, remis en `email_ok` et relus le 26/10 : 4 `scrape`, 2 ou 3 pages chacun, environ 5 000 caractères par page | Fait | Claude |
| 16 | Domaine secondaire `amaddiallo.fr` et boîte, SPF, DKIM, DMARC, début du préchauffage | Avancé au 23/10 | Amad (achat), Claude (valeurs DNS et contrôle) |
| 17 | Jeu de test de 20 sites, WF-05 et WF-06, itérations sur les prompts. WF-05 Analyse IA (plan `docs/plans/2026-10-26-wf05-analyse.md`, prompt `prompts/analyse_v1.md`, `claude-haiku-5-5`) : importé, essais simulé et d'injection passés, premier lot réel le 26/10 (18 `analyse`, 1 `hors_cible`, environ 0,02 $). WF-06 Rédaction IA écrit le 27/10 (plan `docs/plans/2026-10-27-wf06-redaction.md`, prompt `prompts/redaction_v1.md`, `claude-sonnet-5-5`), 646 tests passés, importé, essai simulé passé (4 cas) ; `enregistrer_brouillon` et les colonnes de l'expéditeur à recoller dans Supabase, expéditeur à renseigner, pas encore lancé | En partie | Claude ; Amad (schéma, expéditeur, accord pour la dépense) |
| 18 | Tunnel Cloudflare et WF-07 Validation Telegram | À faire | Claude, Amad pour le compte Cloudflare |
| 19 | Démo filmée de deux minutes (interface Factur-X) | À faire | Amad filme, Claude prépare le déroulé |
| 20 | 20 brouillons validés : condition du palier 1 | À faire | Amad juge |

## Calendrier recalé (glissement de deux jours, voir `facture-electronique/docs/06-reprise.md`)

| Dates | Contenu |
| --- | --- |
| 21 au 27/10 | Étapes 1 à 15 |
| 28/10 au 3/11 | Étapes 16 à 20 ; achat du domaine au début de la période |
| ≈ 11/11 | Premiers envois du palier 2 (après 14 jours de préchauffage) |

## Écarts volontaires avec le cahier des charges

- `quota_jour` vaut 5 par défaut, et non 15 : c'est le rythme du palier 2 (cahier, sections 6 et 8).
- `raison_ecart` est contrainte à la liste fermée du cahier (section 3, « Raisons d'écart »).
- Les vues `v_entonnoir` et `v_ecarts` sont en `security_invoker` et retirées à `anon` et `authenticated`.
  Sans ça, une vue créée par `postgres` dans Supabase contourne le RLS et serait lisible par l'API publique.
  Même chose pour `reserver_lot` : exécution retirée à `anon` et `authenticated`.
- Fonctions avec `search_path` fixé (avertissement habituel du conseiller de sécurité de Supabase).
- Pile locale sans Caddy : il n'arrive qu'au palier 3, sur le VPS (cahier, section 2).

## Credentials n8n attendus par les workflows

Les workflows exportés relient leurs credentials par nom. Il faut les créer dans n8n avec exactement ces noms :

| Nom | Type n8n | Contenu |
| --- | --- | --- |
| `Supabase` | Postgres | Chaîne du pooler Supabase en mode session (port 5432), utilisateur `postgres`, SSL activé |
| `Telegram` | Telegram API | Jeton du bot donné par BotFather |
| `Dropcontact` | Header Auth | Nom `X-Access-Token`, valeur : la clé API Dropcontact |
| `Claude` | Header Auth | Nom `x-api-key`, valeur : la clé API de la Console Claude (WF-05) |

`TELEGRAM_CHAT_ID` se renseigne dans `.env`, puis `docker compose up -d` pour le prendre en compte.

## Changements du schéma

`supabase/schema.sql` peut être rejoué sans erreur. Après chaque modification, on le recolle en entier dans l'éditeur
SQL de Supabase. Le 21/10, la fonction `echec_prospect` (utilisée par WF-98) a été ajoutée après le premier passage.

## Ce qu'on a appris de n8n 2.44 (21/10)

- Un workflow d'erreur doit être **publié**, sinon le worker refuse de l'exécuter
  (« Workflow … is not active and cannot be executed »). Même chose pour un sous-workflow comme WF-98.
- Les exécutions manuelles et celles lancées par `n8n execute` n'appellent pas le workflow d'erreur.
  Pour tester WF-99, il faut une exécution de production (webhook ou planification).
- `n8n publish:workflow` et `unpublish:workflow` remplacent `update:workflow --active`. Après publication en ligne de
  commande, il faut redémarrer n8n.
- `WEBHOOK_URL` est remplacé par `N8N_WEBHOOK_URL`.
- Le bac à sable des nœuds Code n'expose pas l'objet `URL` (essai du 21/10 : les 5 fiches de Meaux, qui ont un site,
  sont toutes sorties « sans site », l'erreur étant avalée par un try/catch). Les tests du code des nœuds tournent donc
  avec `URL` et `URLSearchParams` retirés.
- Import : `scripts/importer_workflows.py` ajoute à la volée l'id du workflow existant, des credentials (par nom et type)
  et du workflow d'erreur (par nom). Un import dépublie le workflow : le script republie ce qui l'était, publie les
  nouveaux avec `--publier`, puis redémarre n8n.

Essais du 25/10 sur WF-03 et WF-04 (copies à données fictives, lancées par `n8n execute`) :
- Sortie d'erreur d'un nœud HTTP : l'item garde le json d'entrée et reçoit une clé `error`
  (`message`, `name`, `stack`, `status`). En « regular output », l'item ne contient que `{ error: … }`.
  Le `message` d'un refus HTTP recopie le corps de la réponse (« 401 - "{…}" »).
- Une erreur levée dans un nœud Code arrive en sortie d'erreur avec le texte suivi de « [line N] ».
- Split Out sur une liste d'objets rend un item par objet, avec ses champs à la racine.
- IF v2.2, opération `exists` : un champ absent part bien sur la branche « faux ».
- Un Wait de moins de 65 secondes s'exécute dans le même processus, y compris avec `n8n execute`.

## Limites connues de la pile locale

- n8n signale que Postgres 16 n'a plus qu'un support de compatibilité et recommande Postgres 17. Passer la base interne
  à 17 demande un export puis une restauration (volume incompatible). À faire avant que la base contienne des
  exécutions utiles.
- Le task runner interne est déprécié au profit d'un lanceur externe. Sans effet en local ; à revoir au palier 3 (VPS).
- Le certificat de Supabase se télécharge dans `certs/supabase-ca.crt` (hors dépôt) : Project Settings > Database >
  SSL Configuration.

## Choix de WF-01 (21/10)

- Formulaire : une commune et un nombre de fiches, plafonné à 100 par appel pour protéger le crédit Apify.
- Apify : acteur `compass~crawler-google-places`, appel synchrone (`run-sync-get-dataset-items`, 5 minutes au plus),
  credential `Apify` de type Header Auth (`Authorization: Bearer <jeton>`).
- Les pages Facebook, LinkedIn, Pages Jaunes, Google Sites et équivalents comptent comme « sans site » : pas de mentions
  légales à lire pour WF-02, et un domaine partagé entre cabinets bloquerait l'unicité.
- Une fiche sans site est gardée en `ecarte` / `sans_site`, avec le domaine fictif `sans-site.<place_id>` (la colonne
  `domaine` est obligatoire et unique). Un établissement fermé définitivement est écarté en `entreprise_fermee`.
- L'appel Apify n'envoie pas son erreur à WF-98 : il ne concerne aucun prospect. Une panne remonte à WF-99.
- Zone (26/10) : code postal (`postalCode` d'Apify, sinon lu dans `address`) commençant par 77, 93 ou 94 (constante `PREFIXES_ZONE` du nœud « Normaliser les fiches ») ; sinon `ecarte` / `hors_zone`, prioritaire sur les autres raisons. Sans code postal, la fiche est gardée.
- Limite connue : un site hébergé sous un sous-chemin (par exemple `x.wixsite.com/cabinet`) est réduit à son hôte.
- Google Maps ne rend pas toujours les mêmes résultats pour une même recherche limitée à N fiches : une relance
  peut ajouter des cabinets nouveaux sans qu'il y ait doublon (constaté le 21/10).

## Choix de WF-02 (21/10)

- Firecrawl API v2 : `map` avec `search: "mentions legales"`, puis `scrape` en Markdown avec `onlyMainContent: false`
  (le SIREN est souvent dans le pied de page). Un appel toutes les 6,5 secondes : l'offre gratuite limite le débit.
- SIREN : cherché dans les 80 caractères qui suivent SIREN, SIRET, RCS ou TVA ; 9 chiffres (SIREN), 14 (SIRET, on garde
  les 9 premiers) ou 11 après TVA (clé puis SIREN) ; retenu seulement si la clé de Luhn est bonne. Un nombre sans mot
  clé n'est jamais pris, pour ne pas confondre avec un téléphone ou un capital.
- Plan B sans SIREN : recherche par nom (sans l'accroche Google, « Cabinet X - Expert-comptable à Meaux » donne
  « Cabinet X ») et code postal ; retenu seulement si le résultat est unique.
  Revu le 26/10 (9 fiches sur 71 en `siren_introuvable`) : l'API exige tous les mots de `q`, on n'envoie donc que les
  mots distinctifs (sans « cabinet », « expertise comptable », forme juridique), filtrés par `activite_principale=69.20Z`
  et code postal ; un cabinet n'est retenu que si son nom (dénomination, enseigne ou dirigeant) contient tous ces mots,
  départagé au besoin par un établissement dans le code postal ; un seul gagnant, sinon écart.
  Corrigé le 26/10 après 14 écarts : un mot du nom Google trouvé dans l'adresse (la ville) compte, les mots peuvent se répartir entre sigle, dénomination et enseignes, et les homonymes fermés ne bloquent plus ; rejoué sur les réponses enregistrées, 5 fiches sur 14 retrouvent leur SIREN.
- Écart avec le cahier : raison `doublon_siren`. Deux sites d'un même SIREN ne donnent qu'un prospect (indicateur
  « Entreprise contactée deux fois : 0 »). La contrainte de `raison_ecart` est recréée à chaque passage du schéma pour
  atteindre aussi la base Supabase existante.
- Les erreurs HTTP de Firecrawl et de l'API Recherche d'entreprises partent vers WF-98, avec l'id du prospect. WF-98 est
  désigné par son nom dans le dépôt ; le script d'import met l'id local.
- Déclencheur : Execute Workflow Trigger (`campagne_id`, `lot`), pour WF-00 plus tard. D'ici là, lancement à la main :
  `docker compose exec n8n n8n execute --id <id de WF-02>`.
- Corrections après le premier essai (21/10) : plan du site demandé sans le paramètre `search` (il réduisait la liste à
  un seul lien) ; à défaut de page légale, lecture de l'accueil du domaine et non de la page d'atterrissage Google ;
  SIREN cherché aussi avant le mot RCS (« n°… – RCS Meaux »).
- Seconde série de corrections (21/10, 30 cabinets) : une page en erreur serveur (5xx, « Site en maintenance » sur
  quatre sites) part vers WF-98 pour être réessayée, au lieu d'écarter le cabinet ; une page refusée (4xx) passe au
  plan B. Choix de la page sur des formes de pages légales (mentions légales, `/mentions`, legal notice, informations
  légales, puis CGV, CGU, conditions générales) : les mots seuls attrapaient un article de blog et une page de services.
- Un numéro affiché comme SIREN peut avoir une clé de Luhn fausse (faute de frappe du site, vu le 21/10) : il est refusé,
  le plan B prend le relais.
- Troisième série (21/10), après contrôle des 16 identifiés : 3 étaient faux (le SIRET de l'agence web qui a fait le
  site ; un électricien et un gestionnaire de patrimoine remontés par Google Maps). Corrections : un mot clé précédé
  de « réalisé », « hébergé », « conception », « agence web »… est ignoré ; l'entreprise retenue doit avoir un code NAF
  69.20 (activités comptables), sinon `hors_cible` ; le plan B ne compte que les cabinets comptables ; « registre du
  commerce et des sociétés » en toutes lettres est reconnu.
- Nouvelles tentatives espacées : colonne `echec_at`, et `reserver_lot` attend n heures après n échecs. Avant, un site
  en maintenance épuisait ses 3 tentatives en quelques minutes. Écart avec le cahier (qui ne prévoyait pas d'attente).
- Repasse du 21/10 après ces corrections (20 cabinets remis en attente par Amad) : Roblette identifié avec son vrai
  dirigeant, l'électricien écarté en `hors_cible`, 5 identifiés de plus, tous contrôlés en NAF 69.20Z. Le plan B a
  rapproché welinkaccountants.fr d'Expertys SARL (même code postal, 75012) : nom commercial probable, à confirmer à la
  main avant tout envoi.
- Limite constatée : certaines pages légales chargées en JavaScript reviennent presque vides de Firecrawl (une page
  de 116 caractères le 21/10). Le plan B prend alors le relais, s'il trouve un résultat unique.
