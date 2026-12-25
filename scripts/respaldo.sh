#!/bin/sh
# Respaldo diario de la base (RNF-07). Lo ejecuta el servicio "respaldo" de docker-compose.yml.
#   respaldo.sh         crea un respaldo si el último tiene más de un día, y lo revisa cada hora
#   respaldo.sh ahora   crea uno en este momento y termina
set -eu
umask 077
DESTINO=/respaldos
CONSERVAR=14

crear() {
  archivo="$DESTINO/bancoalimentos-$(date +%Y%m%d-%H%M%S).dump"
  # Se escribe con otro nombre y se renombra al final: un respaldo a medias nunca parece bueno.
  if pg_dump -Fc -f "$archivo.parcial" && pg_restore --list "$archivo.parcial" > /dev/null; then
    mv "$archivo.parcial" "$archivo"
    echo "Respaldo creado: $(basename "$archivo")"
    ls -1t "$DESTINO"/bancoalimentos-*.dump | tail -n +$((CONSERVAR + 1)) | xargs -r rm --
  else
    rm -f "$archivo.parcial"
    echo "ERROR: no se pudo crear el respaldo." >&2
    return 1
  fi
}

if [ "${1:-}" = ahora ]; then
  crear
  exit
fi

trap 'exit 0' TERM INT
while true; do
  if [ -z "$(find "$DESTINO" -name 'bancoalimentos-*.dump' -mmin -1440)" ]; then
    crear || true
  fi
  sleep 3600 &
  wait $!
done
