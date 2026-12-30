#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR=${TMPDIR:-/tmp/npc-pareja}
mkdir -p "$TMPDIR" "Personajes/$1/datos" "Personajes/$1/laminas"
for f in ../Taller/fabrica/pn25/*.py; do
 if [[ "$f" -nt "herramientas/${f##*/}" ]]; then echo "Revisar actualización de $f"; fi
done
bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/estudio.py -- --persona "$@" > "$TMPDIR/registro" 2>&1 || { tail -25 "$TMPDIR/registro"; exit 1; }
grep -E 'MEDIDA|FALTA|OPTIX|triángulos|Saved|GPU' "$TMPDIR/registro" | tail -20
