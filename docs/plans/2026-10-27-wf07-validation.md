# Plan : WF-07 Validation humaine (Telegram), 27/10/2026

Référence : cahier des charges, section 4, « WF-07 Validation humaine ». Règle absolue 2 : aucun envoi sans
validation d'Amad sur Telegram. WF-07 ne fait que recueillir la décision ; l'envoi est le travail de WF-08 (palier 2).

## 1. Ce que fait n8n 2.44 (lu dans le code du nœud Telegram, 27/10)

- Opération « Send and Wait for Response », type Approval : le nœud envoie un message avec deux boutons, puis met
  l'exécution entière en attente. Il n'envoie qu'au destinataire du premier élément : **un brouillon = une
  exécution**, d'où un sous-workflow par brouillon.
- Clic : l'exécution reprend avec `{ data: { approved: true|false, responder, … } }`.
- Délai dépassé (`limitWaitTime`, 48 h) : l'exécution reprend avec l'élément d'entrée, sans `data.approved`.
- Erreur d'envoi avec « continuer » : un élément `{ error: … }`.
- Boutons : liens vers l'URL d'attente de n8n (`N8N_WEBHOOK_URL`, aujourd'hui `http://localhost:5678/`), donc
  cliquables depuis Telegram sur le Mac d'Amad seulement. L'option « Approve Within Chat » (boutons dans la
  conversation, réservés à l'identifiant d'Amad) est activée : n8n la désactive de lui-même tant que l'URL n'est pas
  en HTTPS public, et elle prendra effet avec le tunnel Cloudflare (étape 18), sans changer le workflow.
- Le texte part toujours en Markdown (ancien format de Telegram) : `_ * [ \`` du contenu sont échappés par le code.

## 2. Déroulé

WF-07 « Validation » (planifié toutes les heures de 9 h à 19 h en semaine, ou appelé par l'orchestrateur) :

Pas de lancement par `n8n execute` : la ligne de commande s'arrête avant que les sous-workflows lancés sans attente
aient envoyé leur message (constaté le 27/10, l'exécution de WF-07b restait « running »). Lancé par n8n, le worker
reste en vie et chaque WF-07b passe en attente normalement. WF-07 n'est publié qu'une fois `reserver_validation` et
`enregistrer_decision` recollés dans Supabase, sinon il tomberait en erreur à chaque heure.

1. `reserver_validation(lot)` : messages `en_attente` d'un prospect `brouillon` (moins de 3 échecs), jamais proposés
   ou proposés il y a plus de 50 h sans décision (attente perdue après un redémarrage). `notifie_at` est écrit dans
   la même requête, avant l'envoi (cahier, étape 3). 10 au plus.
2. Code « Préparer le message » : cabinet, commune, site, destinataire, citation, objet, corps (pied compris :
   Amad valide ce qui partira), texte échappé, coupé à 3 800 caractères (limite Telegram : 4 096).
3. Exécuter « WF-07b Validation d'un brouillon » pour chaque message, sans attendre la fin.
4. Bilan dans `evenements`.

WF-07b « Validation d'un brouillon » :
1. Telegram « envoyer et attendre », boutons « Valider » et « Rejeter », 48 h, destinataire `TELEGRAM_CHAT_ID`.
2. Code « Lire la décision » : `valide`, `rejete`, `expire` (délai) ou `echec` (erreur d'envoi, message court).
3. `enregistrer_decision(message, decision, detail)`.

## 3. SQL

- `reserver_validation(p_limite int)` : rend id du message, prospect, objet, corps, cabinet, commune, site, prénom et
  nom du dirigeant, citation. Pas d'email : inutile pour décider (minimisation).
- `enregistrer_decision(p_message uuid, p_decision text, p_detail text)` :
  - `valide` : message `valide`, `decide_at` ; prospect `valide` ; événement info ;
  - `rejete` : message `rejete`, `decide_at` ; prospect `ecarte` / `rejete_humain` ; événement info ;
  - `expire` : `notifie_at` remis à null, le brouillon sera reproposé ;
  - `echec` : `notifie_at` remis à null et `echec_prospect` (une tentative de plus ; écarté après 3) ;
  - ne touche qu'un message encore `en_attente` (un second clic ne change rien) ; rend le statut, ou null ;
  - toute autre décision refusée ; exécution retirée à `public`, `anon`, `authenticated`.

## 4. Tests

`tests/test_validation.py` (SQL), `tests/test_wf07.py` (texte Telegram, échappement, coupe, lecture de la décision,
branchements, réglages du nœud Telegram, aucun envoi d'email).

## 5. Essai

Copie fictive : un message « TEST, données fictives » envoyé au Telegram d'Amad, décision simulée en appelant
l'URL d'attente depuis le conteneur. Puis premier passage réel (10 brouillons au plus) : Amad décide depuis Telegram
sur son Mac.

## 6. Limite connue (relecture du 27/10)

Si n8n reste arrêté plus de 50 h pendant une attente, le brouillon peut être reproposé alors que l'ancienne
exécution vit encore : un message Telegram en double, sans effet sur la décision (le second clic ne change rien).
Correction possible : passer `notifie_at` à `enregistrer_decision` et ne le remettre à null que s'il n'a pas changé.
