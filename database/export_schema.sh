#!/usr/bin/env bash
# Regenera database/schema.sql a partir de las migraciones de Django.
#
# Crea una base temporal vacía, aplica las migraciones, vuelca solo la estructura y la limpia.
# Así el archivo refleja exactamente lo que producen las migraciones, sin datos ni desvíos de
# una base de desarrollo.
#
# Uso:
#   database/export_schema.sh           escribe database/schema.sql y database/schema.sha256
#   database/export_schema.sh --check   falla si el archivo guardado no coincide con las migraciones
#
# Requisitos: PostgreSQL en marcha (docker compose up -d db), herramientas cliente de PostgreSQL
# (createdb, dropdb, pg_dump) y el entorno virtual de apps/api.
set -euo pipefail
cd "$(dirname "$0")/.."

export PGHOST="${PGHOST:-127.0.0.1}" PGPORT="${PGPORT:-5433}" PGUSER="${PGUSER:-trackertrash}"
export PGPASSWORD="${PGPASSWORD:-trackertrash_dev}"
SCRATCH="trackertrash_schema_tmp"
OUT="database/schema.sql"
MODE="write"; [ "${1:-}" = "--check" ] && MODE="check"

dropdb --if-exists "$SCRATCH" >/dev/null 2>&1 || true
createdb "$SCRATCH"
trap 'dropdb --if-exists "$SCRATCH" >/dev/null 2>&1 || true' EXIT

( cd apps/api && DJANGO_DEBUG=true \
    DATABASE_URL="postgres://$PGUSER:$PGPASSWORD@$PGHOST:$PGPORT/$SCRATCH" \
    .venv/bin/python manage.py migrate -v 0 )

TMP="$(mktemp)"
{
  cat <<'HEADER'
-- Esquema de la base de datos de trackerTrash (PostgreSQL 16).
-- Generado desde las migraciones de Django. No editar a mano.
-- Regenerar con: database/export_schema.sh
-- Historial de cambios: database/CHANGELOG.md

HEADER
  pg_dump --schema-only --no-owner --no-privileges --no-comments "$SCRATCH" | python3 -c '
import re, sys
text = sys.stdin.read()
keep = []
for line in text.splitlines():
    s = line.strip()
    if s.startswith("--"):                      # comentarios de pg_dump
        continue
    if s.startswith(("SET ", "SELECT pg_catalog.set_config")):
        continue
    if s.startswith(("\\restrict", "\\unrestrict")):   # claves aleatorias de pg_dump: rompen la reproducibilidad
        continue
    if "SET (pg_attver=" in s:                  # marca interna de ciertos servidores: no es parte del esquema
        continue
    keep.append(line.rstrip())
out = re.sub(r"\n{3,}", "\n\n", "\n".join(keep)).strip("\n")
print(out)
'
} > "$TMP"

if [ "$MODE" = "check" ]; then
  if diff -u "$OUT" "$TMP" >/dev/null; then
    echo "OK: $OUT coincide con las migraciones."
  else
    echo "DIFERENCIA: $OUT no coincide con las migraciones. Ejecuta database/export_schema.sh y registra el cambio en database/CHANGELOG.md" >&2
    diff -u "$OUT" "$TMP" | head -40 >&2 || true
    exit 1
  fi
else
  mv "$TMP" "$OUT"
  ( cd database && sha256sum schema.sql > schema.sha256 )
  echo "Escrito $OUT ($(grep -c '^CREATE TABLE' "$OUT") tablas) y database/schema.sha256"
fi
