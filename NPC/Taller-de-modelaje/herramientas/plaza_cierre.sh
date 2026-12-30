#!/bin/bash
# Después de la muestra LOD0 ya revisada en detalle y a distancia.
set -eu
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 TMPDIR=/tmp/npc-remate-mm
n=$1
d=Personajes/$n/datos
bash herramientas/plaza.sh "$n" LOD1 LOD2 cine cuerpo
bash herramientas/plaza.sh "$n" control > "$d/control-calle.txt"
bash herramientas/plaza.sh "$n" valida > "$d/valida-calle.txt"
bash herramientas/plaza_visor.sh "$n" cuerpo pasos gestos
nice -n 10 python3 herramientas/plaza_color.py --persona "$n"
nice -n 10 python3 herramientas/plaza_entrega.py --persona "$n" > "$d/cuentas-calle.txt"
bash herramientas/plaza.sh "$n" fotos
