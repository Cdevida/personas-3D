#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=${TMPDIR:-/tmp/npc-remate-uip}
mkdir -p "$TMPDIR"
for k in "$@";do
 nice -n 10 blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P herramientas/lote.py -- herramientas/muestra_remate.py "$k" --persona Maialen
done
