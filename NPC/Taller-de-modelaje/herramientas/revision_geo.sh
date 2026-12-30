#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" TMPDIR=/tmp/npc-geo3 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
bash herramientas/visor_geo.sh "$n" "${2:-uniforme cara gestos sarga}" | tee -a "Personajes/$n/datos/visor-geo.txt"
bash herramientas/muestra.sh "$n" frente espalda lado tres posterior casco torso dorso mano rodillas
nice -n 10 python3 herramientas/pares_uip.py --persona "$n"
nice -n 10 python3 herramientas/control_geo.py "$n"
nice -n 10 python3 herramientas/compara_sarga.py "$n"
