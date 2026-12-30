#!/usr/bin/env bash
# Puts the given commit from main into production.
# New migrations run first, while the old version is still working. An older version skips them.
# If anything fails, brings back the version that was there before.
set -euo pipefail

cd ~/portfolio

switch_to() {
  git checkout --quiet --force --detach "$1" &&
    sed -i "s/^TAG=.*/TAG=$1/" .env
}

migrate() {
  if git merge-base --is-ancestor "$previous" "$version"; then
    docker compose run --rm -T api alembic upgrade head
  fi
}

start() {
  docker compose up -d --remove-orphans --wait --wait-timeout 120 &&
    docker compose exec -T caddy caddy reload --config /etc/caddy/Caddyfile &&
    curl --fail --fail-early --silent --show-error --retry 3 \
      https://kondriuk.me https://kondriuk.me/api/healthz > /dev/null
}

go_back() {
  echo "$1, going back to $previous" >&2
  switch_to "$previous"
  start
  echo "$previous is back" >&2
  exit 1
}

git fetch --quiet origin main
version=$(git rev-parse --verify --end-of-options "${SSH_ORIGINAL_COMMAND:-$1}^{commit}")
git merge-base --is-ancestor "$version" origin/main || {
  echo "$version is not in main" >&2
  exit 1
}
git cat-file -e "$version:compose.prod.yaml"
previous=$(git rev-parse HEAD)

switch_to "$version"

if ! migrate > ~/deploy.log 2>&1; then
  go_back "The migrations of $version failed"
fi

if ! start; then
  docker compose logs --tail 100 > ~/deploy.log 2>&1 || true
  go_back "$version did not come up"
fi

docker image prune --all --force --filter until=168h
echo "Deployed $version"