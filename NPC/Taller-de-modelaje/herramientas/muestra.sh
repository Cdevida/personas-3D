#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=${TMPDIR:-/tmp/npc-paso3}
mkdir -p "$TMPDIR"
n=$1;shift
bash herramientas/gpu.sh nice -n 10 blender -b -t 3 --factory-startup --python-exit-code 1 -P herramientas/muestra.py -- --persona "$n" "$@"
