#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=${TMPDIR:-/tmp/npc-suap3}
mkdir -p "$TMPDIR"
for grupo in ${2:-visor gestos contactos axilas}; do
 alto=1860
 if [ "$grupo" = torso-antes ]; then alto=600; fi
 codigo="const nombre='$1', grupo='$grupo'; "
 if [ "$grupo" = axilas ]; then
  alto=1240
  codigo+="$(cat herramientas/movimientos.js)"
 else
  codigo+="$(cat herramientas/revisa_servicio.js)"
 fi
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/Personajes/$1/laminas/$grupo.jpg" "$codigo" 2406 "$alto"
done
