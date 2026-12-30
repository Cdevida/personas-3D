#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/npc-paso3
mkdir -p "$TMPDIR"
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "${2:-$PWD/Personajes/$1/laminas/visor.jpg}" "const nombre='$1'; $(cat herramientas/revision.js)" 2406 1860
