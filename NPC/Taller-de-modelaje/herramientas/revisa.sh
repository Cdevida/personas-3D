#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=${TMPDIR:-/tmp/npc-pareja}
mkdir -p "$TMPDIR"
bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 "Personajes/$1/datos/estudio.blend" --python-exit-code 1 -P herramientas/revisa_estudio.py
