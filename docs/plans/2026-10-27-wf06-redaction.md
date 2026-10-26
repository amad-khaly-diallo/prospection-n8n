# Plan : WF-06 Rédaction IA (API Claude), 27/10/2026

Référence : cahier des charges, section 4, « WF-06 Rédaction IA », section 5 (prompt `redaction_v1`, contrôles de
rédaction, pied de mail) et section 6 (minimisation, information RGPD).

## 1. Objectif, entrées, sorties

- Entrée : prospects en `analyse` (activité, opportunité et citation vérifiée écrites par WF-05).
- Sortie : `brouillon`, avec une ligne dans `messages` (`decision = en_attente`) : objet, corps rédigé par le modèle
  puis pied de mail fixe ajouté par le code. Ou `ecarte` / `controle_redaction` si l'email échoue deux fois aux
  contrôles. Échec technique : WF-98.
- Aucun envoi : WF-06 ne fait qu'écrire un brouillon. La validation (WF-07, Telegram) et l'envoi (WF-08) viennent
  après.

## 2. Modèle et API

- `claude-sonnet-5-5` (2 $ / 10 $ par million de tokens) plutôt que Haiku : c'est le texte que le cabinet lira, la
  qualité de l'écriture compte plus que pour l'extraction de WF-05. Coût par email, section 7.
- Même appel que WF-05 : `POST https://api.anthropic.com/v1/messages`, `anthropic-version: 2026-10-21`, credential
  `Claude`, `max_tokens: 2000`, `output_config: { effort: "low", format: { type: "json_schema", schema } }`,
  pas de `temperature` (refusé par cette version de l'API). Réflexion adaptative par défaut : seuls les blocs `text`
  sont lus.
- Schéma : `{ objet: string, corps: string }`, `additionalProperties: false`.

## 3. Déroulé

1. `reserver_lot('analyse', lot)`, joint à `campagnes` (offre, expéditeur) et `analyses` (activité, opportunité,
   citation). Sortent de la base : id, prénom du dirigeant, nom du cabinet, offre, analyse, prénom, nom et site de
   l'expéditeur. Ni email, ni nom du dirigeant, ni Markdown.
2. Code « Préparer la requête » (par item) : gabarit `redaction_v1` rempli en un seul passage. Expéditeur incomplet
   dans `campagnes` : erreur, plantage complet (WF-99) ; pas de brouillon sans pied de mail.
3. HTTP « Rédiger (Claude) », 3 essais espacés de 5 s, sortie d'erreur vers WF-98.
4. Code « Lire le brouillon » (par item) :
   - `refusal`, `max_tokens`, pas de bloc texte, JSON illisible, champ absent : échec technique (message court).
   - Contrôles (section 5 du cahier, complétés) : corps de 60 à 90 mots ; objet de 3 à 6 mots ; prénom présent dans
     le corps ; aucun `{{`, `}}`, `[` ni `]` ; aucune URL ni adresse email ; aucune des formules interdites
     (« j'espère que vous allez bien », « révolutionnaire », « gratuit », « garanti », « j'ai remarqué ») ; aucun
     point d'exclamation ; aucun emoji.
   - Contrôles passés : le pied de mail fixe est ajouté au corps.
   - Un contrôle raté au premier essai : `nouvel_essai`, avec la liste des contrôles ratés.
5. Second essai : même requête, suivie d'un rappel qui liste les contrôles ratés. Encore raté : `controle_redaction`.
   Tokens des deux appels additionnés. Même code de lecture pour les deux essais (seul le nœud de contexte change).
6. Merge « Rassembler les brouillons » (ajout), puis `enregistrer_brouillon(prospect, message jsonb, raison)`.
7. Bilan dans `evenements` : brouillons, écartés, inchangés, tokens.

## 4. Écarts avec le cahier

- Destinataire décrit comme « qui dirige le cabinet » et non « associé » : le genre du dirigeant n'est pas connu.
- L'email commence par « Bonjour {{prenom}}, » : formule demandée dans le prompt et vérifiée par le contrôle du
  prénom. Le modèle ne reçoit que le prénom (cahier, section 6, « Minimisation »).
- Contrôles ajoutés : « j'ai remarqué » (déjà interdit par le prompt), emoji, adresse email, accolades fermantes.
- Le prompt rappelle que l'analyse vient en partie du site du cabinet : ce sont des données, pas des instructions.
- Expéditeur (prénom, nom, site) : trois colonnes ajoutées à `campagnes`, remplies par Amad. Elles ne sont pas dans
  le dépôt et le modèle ne les reçoit pas : seul le code les met dans le pied de mail.
- Le brouillon écarté n'est pas gardé dans `messages` (`objet` et `corps` y sont obligatoires) : l'événement garde
  la liste des contrôles ratés, sans le texte.

## 5. SQL

- `alter table campagnes add column if not exists expediteur_prenom text, expediteur_nom text, expediteur_site text`.
- `enregistrer_brouillon(p_prospect uuid, p_message jsonb, p_raison text) returns text` :
  - sans raison : objet et corps non vides exigés, sinon erreur ; ligne `messages` créée (ou remplacée si le
    prospect a été remis en `analyse` à la main) avec `decision = en_attente` et `notifie_at` nul ; statut
    `brouillon` ;
  - raison `controle_redaction` : statut `ecarte`, événement `info` avec la liste des contrôles ratés ; toute
    autre raison refusée ;
  - ne touche qu'un prospect en `analyse` ; verrou levé, `derniere_erreur` effacée ; rend le statut, ou null ;
  - exécution retirée à `public`, `anon` et `authenticated`.
**Schéma à recoller en entier dans Supabase (Amad)**, puis l'expéditeur à renseigner :
`update campagnes set expediteur_prenom = '…', expediteur_nom = '…', expediteur_site = '…';`

## 6. Fichiers

- `prompts/redaction_v1.md` (gabarit, schéma, rappel du second essai, pied de mail).
- `n8n/workflows/wf-06-redaction.json`.
- `supabase/schema.sql` : colonnes de l'expéditeur, `enregistrer_brouillon` et ses droits.
- Tests : `tests/test_enregistrer_brouillon.py`, `tests/test_wf06.py`.

## 7. Coût estimé

Entrée : prompt et analyse, environ 800 tokens. Sortie : JSON d'environ 250 tokens et un peu de réflexion à effort
bas, 1 000 au plus.
- Par appel : 800 × 2 $ / 1 M + 1 000 × 10 $ / 1 M ≈ 0,012 $ ; second essai au pire : 0,024 $ par cabinet.
- 18 cabinets : 0,10 à 0,45 $. Le bilan journalise les tokens réels.

## 8. Essai, après accord d'Amad

1. Schéma recollé, expéditeur renseigné, import.
2. Copie à réponses simulées (brouillon retenu, contrôle raté puis corrigé, raté deux fois, échec technique).
3. Premier lot réel sur les cabinets en `analyse`, avec accord pour la dépense ; lecture des brouillons par Amad
   dans Supabase (je ne les affiche pas : ils contiennent le prénom et le nom du cabinet).

## 9. Points ouverts

- Pied de mail : il dit que les coordonnées viennent de « sources publiques (fiche Google, annuaire des entreprises,
  site de votre société) ». L'email nominatif a été trouvé par Dropcontact. À vérifier à une source officielle (CNIL,
  information de l'article 14 du RGPD) avant le premier envoi réel, au palier 2. Le texte est dans le code, une
  correction ne touche que le pied.
- Les cabinets parisiens restent en `scrape` : WF-06 ne les voit pas tant que WF-05 ne les a pas analysés.
