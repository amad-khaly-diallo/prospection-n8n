# prospection-n8n

Machine de prospection construite avec n8n et Supabase : elle trouve des cabinets d'expertise comptable,
identifie le dirigeant, lit le site, rédige un premier email, et attend une validation humaine sur Telegram
avant tout envoi.

En construction (palier 1). Le README final suivra l'ordre prévu : le problème, l'architecture, les choix
techniques, les chiffres réels de l'entonnoir, les limites connues.

## Démarrer en local

```bash
scripts/creer-env.sh        # crée .env avec deux secrets aléatoires
docker compose up -d        # n8n sur http://localhost:5678
```

Le schéma de la base est dans `supabase/schema.sql`. Il se colle dans l'éditeur SQL de Supabase.

## Interface de consultation

Une interface web locale, en lecture seule, montre l'entonnoir, les cabinets, leur analyse et les brouillons
d'emails (plan : `docs/plans/2026-10-27-interface.md`, charte : `DESIGN.md`).

```bash
docker compose up -d interface               # http://localhost:8090, données réelles (INTERFACE_DATABASE_URL)
docker compose --profile demo up -d          # http://localhost:8081, cabinets fictifs seulement
```

Elle lit Supabase avec le rôle `interface_lecture`, qui ne voit que les vues du schéma `interface`.

## Tests

Les tests du schéma lancent un Postgres jetable dans Docker.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest
```
