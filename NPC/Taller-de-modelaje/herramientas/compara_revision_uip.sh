#!/bin/bash
# Las capturas anteriores quedan en datos/antes-uip y no se sobrescriben.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/npc-uip4
mkdir -p "$TMPDIR"
n=$1
bash herramientas/muestra.sh "$n" frente espalda lado tres posterior casco torso dorso mano rodillas
nice -n 10 python3 herramientas/pares_uip.py --persona "$n"
bash herramientas/revision_uip.sh "$n" despues | tee "Personajes/$n/datos/revision-uip.txt"
nice -n 10 python3 herramientas/lamina_uip.py "$n"
