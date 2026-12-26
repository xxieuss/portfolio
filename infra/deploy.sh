#!/usr/bin/env bash
# Puts the given commit from main into production.
set -euo pipefail

cd ~/portfolio

git fetch --quiet origin main
version=$(git rev-parse --verify --end-of-options "${SSH_ORIGINAL_COMMAND:-$1}^{commit}")
git merge-base --is-ancestor "$version" origin/main || {
  echo "$version is not in main" >&2
  exit 1
}

git checkout --quiet --force --detach "$version"
sed -i "s/^TAG=.*/TAG=$version/" .env

docker compose up -d --wait --wait-timeout 120
docker compose exec -T caddy caddy reload --config /etc/caddy/Caddyfile
docker image prune --all --force --filter until=168h
echo "Deployed $version"