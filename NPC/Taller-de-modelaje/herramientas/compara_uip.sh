#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/npc-uip3
mkdir -p "$TMPDIR"
n=$1
bash herramientas/muestra.sh "$n" frente espalda lado tres posterior casco torso dorso mano rodillas
nice -n 10 python3 herramientas/pares_uip.py --persona "$n"
bash herramientas/visor_uip.sh "$n" | tee "Personajes/$n/datos/visor-uip.txt"
# La última fila del visor muestra el cabello libre y la risa del modelo vestido.
nice -n 10 python3 - "$n" <<'PY'
from pathlib import Path
from PIL import Image
import sys
p=Path('Personajes',sys.argv[1],'laminas')
im=Image.open(p/'visor-uip-casco.jpg')
im.crop((0,1248,im.width,1846)).save(p/'visor-cara.jpg',quality=96,subsampling=0)
PY
