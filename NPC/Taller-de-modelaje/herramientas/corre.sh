#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=${TMPDIR:-/tmp/npc-paso3}
mkdir -p "$TMPDIR"
modo=$1; n=$2
function ejecutar_blender() {
 nice -n 10 blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P herramientas/lote.py -- "herramientas/$1.py" "$modo" --persona "$n"
}
case "$modo" in
 monta) ejecutar_blender ver8 ;;
 bordado) nice -n 10 python3 herramientas/telas.py "Personajes/$n/datos/" --persona "$n"; nice -n 10 python3 herramientas/texturas.py --persona "$n";;
 texturas) nice -n 10 python3 herramientas/retrato.py --persona "$n"; nice -n 10 python3 herramientas/telas.py "Personajes/$n/datos/" --persona "$n"; nice -n 10 python3 herramientas/texturas.py --persona "$n";;
 *) ejecutar_blender exporta ;;
esac
