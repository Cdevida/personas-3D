#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=${TMPDIR:-/tmp/npc-remate-uip}
mkdir -p "$TMPDIR" Registro/remate
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "Registro/remate/$1-$2.jpg" "const nombre='$1',nivel='${3:-LOD0}';$(cat herramientas/mira_remate.js)" 2560 2660
