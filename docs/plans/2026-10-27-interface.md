# Plan : interface de consultation, 27/10/2026

Demande d'Amad (27/10) : une interface pour voir les entreprises et les messages, au design professionnel. Hors du
cahier des charges ; elle ne remplace pas la validation sur Telegram (WF-07).

## 1. Ce qu'elle fait

Consultation seule, aucune écriture : rien ne part d'ici, aucun statut ne change.

| Page | Contenu |
| --- | --- |
| Vue d'ensemble `/` | Entonnoir (combien de cabinets ont atteint chaque étape, combien y sont encore, combien en sont sortis et pourquoi), brouillons à relire, dépense IA estimée à partir des tokens journalisés, dernière activité |
| Entreprises `/entreprises` | Tableau filtrable : statut, zone, recherche par nom ou commune |
| Fiche `/entreprises/{id}` | Identité, dirigeant, analyse IA (citation surlignée dans le texte du site), brouillon, historique des événements |
| Messages `/messages` | Boîte de lecture : liste à gauche, brouillon à droite mis en page comme une lettre, navigation au clavier |
| Journal `/journal` | Événements des workflows, filtrables par niveau |

## 2. Architecture

- `interface/` : FastAPI, gabarits Jinja2 rendus côté serveur, CSS écrit à la main, un petit script pour le clavier.
  Pas de framework JavaScript : quelques pages, peu de données (une centaine de cabinets), rien à construire.
- Service Docker `interface`, publié sur `127.0.0.1:8090` seulement (même règle que n8n).
- Accès à Supabase : rôle `interface_lecture`, qui ne voit que le schéma `interface` (des vues), en lecture seule.
  Les vues appartiennent au propriétaire des tables : elles lisent sous RLS sans politique publique, et le rôle n'a
  aucun droit sur les tables de `public`. Connexion en transaction `read only` en plus. Le schéma `interface`
  n'est pas exposé par l'API de Supabase et `anon` / `authenticated` n'y ont aucun droit (règle 6).
- Mot de passe du rôle et URL de connexion : choisis par Amad, dans `.env` (`INTERFACE_DATABASE_URL`), jamais dans
  le dépôt. Certificat de Supabase vérifié (`PGSSLMODE=verify-full`, `certs/supabase-ca.crt`).
- Mode démo (`docker compose --profile demo up -d`, `127.0.0.1:8081`) : un Postgres local rempli de cabinets
  fictifs (`interface/demo/demo.sql`, domaines en `.example`). Sert aux captures d'écran et aux essais de design sans
  aucune donnée réelle (règle 3).

## 3. Direction visuelle

Fiche produit `PRODUCT.md`, charte `DESIGN.md`. En bref : lumière de bureau, relecture attentive, comme on relit du
courrier avant de le signer. Fond blanc, neutres légèrement bleutés, un seul bleu cobalt pour les liens, la
sélection et le focus. IBM Plex Sans pour l'interface, Plex Serif pour le texte des emails (on lit une lettre, pas
une ligne de tableau), Plex Mono pour les SIREN, tokens et identifiants.

## 4. Tests

- `tests/test_interface_vues.py` : vues, droits du rôle, rien d'accessible depuis l'API de Supabase.
- `tests/test_interface_app.py` : chaque page contre le Postgres de test et des données fictives, filtres, 404,
  échappement, citation surlignée, base injoignable, en-têtes de sécurité, aucune route d'écriture.
- `tests/test_interface_calculs.py` : entonnoir (étape atteinte par un cabinet écarté, d'après sa raison), coût.

## 5. Ce qu'Amad fait une fois

1. Choisir un mot de passe pour le rôle, dans l'éditeur SQL de Supabase :
   `alter role interface_lecture with login password '…';`
2. Ajouter à `.env` l'URL de connexion du pooler avec ce rôle (Project Settings > Database > Connection string,
   utilisateur `interface_lecture.<ref du projet>`) : `INTERFACE_DATABASE_URL=postgresql://…`
3. `docker compose up -d interface`, puis http://localhost:8090.
