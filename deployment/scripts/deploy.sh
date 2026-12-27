#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."

git pull || true
docker compose build
docker compose run --rm web python manage.py migrate --noinput
docker compose run --rm web python manage.py collectstatic --noinput
docker compose up -d
docker compose exec -T web python manage.py publish_due || true
echo "Deployed. Verify: https://kannada.life/kn/ and /sitemap.xml"
