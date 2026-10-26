# CLAUDE.md : règles du projet prospection-n8n

Ce fichier est lu automatiquement par Claude Code au démarrage. Il fixe le contexte et les règles.
Claude travaille en autonomie (décision d'Amad du 20/10/2026, reprise ici le 21/10/2026) : il planifie, teste,
code et documente. Depuis le 27/10/2026, Claude commite aussi (sans pousser) et lance des agents quand c'est utile ;
il ne demande à Amad que ce qu'il ne doit pas inventer. Aucun agent ne décide seul d'une étape qui touche à
l'argent, à un tiers ou à un envoi réel.

## Contexte en cinq lignes

- Machine de prospection n8n qui obtient des entretiens de 15 minutes avec des cabinets d'expertise comptable
  (Seine-et-Marne et est parisien), pour l'offre de raccordement à la facture électronique.
- Cahier des charges : `../facture-electronique/docs/02-cahier-des-charges-prospection.md` (référence, ne pas le dupliquer).
- Phase actuelle : palier 1, construction en local, 0 € sauf l'API Claude (moins de 10 €). Feuille de route : `docs/palier-1.md`.
- Pile : n8n en Docker Compose (mode queue), Supabase (Postgres) comme base et file d'attente, Telegram pour la validation.
- Plafond de dépense des paliers 1 et 2 : 35 € au total (décision d'Amad du 21/10/2026).

## Règles absolues

1. Jamais de lecture, d'affichage ni de copie du fichier `.env` ni des credentials n8n.
2. Aucun email envoyé à un prospect réel avant le palier 2 et sans validation d'Amad sur Telegram.
   Au palier 1, les envois de test partent uniquement vers une adresse d'Amad.
3. Aucune donnée de prospect réel dans le dépôt : ni dans les tests, ni dans les workflows exportés, ni dans les captures.
4. Pas de code sans test : on écrit le test d'abord, on le voit échouer, puis on code.
5. Clés d'API uniquement dans les credentials n8n ou dans `.env`, jamais dans un nœud Code ni dans un fichier versionné.
   Avant chaque export de workflow, vérifier qu'aucun identifiant ni URL privée n'y reste.
6. Supabase : RLS activé partout, aucune politique publique, la clé `anon` n'est utilisée nulle part.
7. Les règles de droit (RGPD, CNIL, prospection B2B) se vérifient à une source officielle et se notent avec leur source.

## Commandes

```bash
source .venv/bin/activate
pytest                      # tests du schéma SQL, contre un Postgres jetable lancé par Docker
docker compose up -d        # n8n, worker, Redis, Postgres interne de n8n, sur http://localhost:5678
docker compose down
```

## Ce que Claude fait seul

- Planifier (`docs/plans/`), tester, écrire le SQL, les workflows n8n et les prompts, documenter.
- Lancer la pile Docker locale et les tests.

## Ce qui reste à la main d'Amad

- Relire les commits de Claude et pousser.
- Créer ses comptes (Telegram, Apify, Firecrawl, Dropcontact, Console Claude) et saisir les clés dans `.env` ou dans n8n.
- Rien pour le schéma Supabase : depuis le 27/10/2026, Amad confie à Claude son application sur le projet.
- Tout achat (domaine, boîte mail, crédit API), tout envoi réel, tout message à un tiers.
