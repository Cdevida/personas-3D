#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=${TMPDIR:-/tmp/npc-paso3}
mkdir -p "$TMPDIR"
d=Personajes/$1/datos
nice -n 10 g++ -O3 -std=c++17 herramientas/tela.cpp -o "$d/tela"
for k in ${2:-polo pantalon}; do
 nice -n 10 blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P herramientas/lote.py -- herramientas/ropa.py "$k" --persona "$1"
done
