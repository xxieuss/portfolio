#!/usr/bin/env bash
# Puts the given commit from main into production.
# If it does not come up, brings back the version that was there before.
set -euo pipefail

cd ~/portfolio

release() {
  git checkout --quiet --force --detach "$1" &&
    sed -i "s/^TAG=.*/TAG=$1/" .env &&
    docker compose up -d --remove-orphans --wait --wait-timeout 120 &&
    docker compose exec -T caddy caddy reload --config /etc/caddy/Caddyfile &&
    curl --fail --fail-early --silent --show-error --retry 3 \
      https://kondriuk.me https://kondriuk.me/api/healthz > /dev/null
}

git fetch --quiet origin main
version=$(git rev-parse --verify --end-of-options "${SSH_ORIGINAL_COMMAND:-$1}^{commit}")
git merge-base --is-ancestor "$version" origin/main || {
  echo "$version is not in main" >&2
  exit 1
}
git cat-file -e "$version:compose.prod.yaml"
previous=$(git rev-parse HEAD)

if ! release "$version"; then
  docker compose logs --tail 100 > ~/failed-deploy.log 2>&1 || true
  echo "$version did not come up, going back to $previous" >&2
  release "$previous"
  echo "$previous is back" >&2
  exit 1
fi

docker image prune --all --force --filter until=168h
echo "Deployed $version"