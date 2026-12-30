#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/npc-paso3
mkdir -p "$TMPDIR"
for grupo in ${2:-gestos acciones axilas detalle}; do
 alto=1510; if [ "$grupo" = axilas ]; then alto=1002; fi
 codigo="const nombre='$1', grupo='$grupo'; $(cat herramientas/movimientos.js)"
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/Personajes/$1/laminas/$grupo.jpg" "$codigo" 1920 "$alto"
done
