#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
n=$1
d=Personajes/$n/datos
nice -n 10 python3 herramientas/comprueba.py Personajes/"$n"/modelo/*.glb >"$d/comprobacion.txt"
nice -n 10 python3 herramientas/valida.py --persona "$n" >>"$d/comprobacion.txt"
nice -n 10 python3 herramientas/control_campana.py --persona "$n" >>"$d/comprobacion.txt"
