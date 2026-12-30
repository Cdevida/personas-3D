#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export TMPDIR=${TMPDIR:-/tmp/npc-estudio} PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=3
mkdir -p "$TMPDIR"
datos="Personajes/$1/datos"
bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 "$datos/estudio.blend" --python-exit-code 1 -P herramientas/risa_estudio.py -- --persona "$1" >"$TMPDIR/risa" 2>&1 || { tail -18 "$TMPDIR/risa"; exit 1; }
if [[ "$1" == Yunes || "$1" == Soukaina ]];then nice -n 10 python3 herramientas/color_barrio.py "$datos";fi
bash herramientas/mira_risa.sh "$1"
