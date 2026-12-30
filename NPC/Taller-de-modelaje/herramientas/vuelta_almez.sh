#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" TMPDIR=/tmp/npc-aminata-yeray OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
n=$1
case "$n" in Aminata|Yeray);;*)exit 2;;esac
shift
for modo in "$@"; do
 nice -n 10 blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P herramientas/lote.py -- herramientas/malla_almez.py "$modo" --persona "$n"
 nice -n 10 python3 herramientas/revision_almez.py "$n" "$modo"
done
