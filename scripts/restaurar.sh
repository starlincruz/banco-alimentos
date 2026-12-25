#!/bin/sh
# Reemplaza TODOS los datos actuales por los de un respaldo. Si algo falla, no cambia nada.
#   docker compose exec respaldo restaurar.sh <archivo.dump>
set -eu
archivo="/respaldos/$(basename "${1:?Indica el archivo. Los disponibles están en la carpeta respaldos/}")"
[ -f "$archivo" ] || { echo "No existe $archivo" >&2; exit 1; }
pg_restore --list "$archivo" > /dev/null
respaldo.sh ahora # por si hay que volver atrás
pg_restore --clean --if-exists --single-transaction --exit-on-error -d "$PGDATABASE" "$archivo"
echo "Base restaurada desde $(basename "$archivo")"
