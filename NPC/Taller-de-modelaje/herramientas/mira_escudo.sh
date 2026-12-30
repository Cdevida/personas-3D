#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=${TMPDIR:-/tmp/npc-escudo31}
mkdir -p "$TMPDIR" Registro/escudo
for nombre in "$@"; do
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "Registro/escudo/$nombre.jpg" "const nombre='$nombre';$(cat herramientas/mira_escudo.js)" 2640 2090 | tee "Registro/escudo/$nombre.txt"
done
