#!/usr/bin/env bash
# Crée .env à partir de .env.example avec deux secrets aléatoires. N'écrase jamais un .env existant.
# Les secrets ne sont jamais affichés.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -e .env ]; then
  echo ".env existe déjà : rien n'est modifié."
  exit 0
fi
cle=$(openssl rand -hex 32)
mdp=$(openssl rand -hex 24)
sed -e "s/^N8N_ENCRYPTION_KEY=.*/N8N_ENCRYPTION_KEY=${cle}/" \
    -e "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=${mdp}/" \
    .env.example > .env
chmod 600 .env
echo ".env créé. Sauvegarde N8N_ENCRYPTION_KEY hors de cette machine (gestionnaire de mots de passe)."
