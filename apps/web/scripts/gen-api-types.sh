#!/usr/bin/env bash
# Regenera los tipos de TypeScript de la API a partir de su esquema OpenAPI.
#
# 1. El backend genera el esquema (no necesita servidor ni base de datos en marcha).
# 2. openapi-typescript lo convierte en tipos, en packages/contracts/src/generated.ts.
#
# Ejecútalo cada vez que cambie un endpoint, un serializador o un modelo expuesto por la API.
set -euo pipefail
cd "$(dirname "$0")/.."

ROOT="$(cd ../.. && pwd)"
SCHEMA="$(mktemp --suffix=.yml)"
trap 'rm -f "$SCHEMA"' EXIT

( cd "$ROOT/apps/api" && DJANGO_DEBUG=true DATABASE_URL="sqlite:///:memory:" \
    .venv/bin/python manage.py spectacular --file "$SCHEMA" --validate )

npx openapi-typescript "$SCHEMA" -o "$ROOT/packages/contracts/src/generated.ts"
echo "Tipos escritos en packages/contracts/src/generated.ts"
