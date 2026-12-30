#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
n=$1
d=Personajes/$n/datos
bash herramientas/verifica_campana.sh "$n"
bash herramientas/muestra.sh "$n" frente espalda lado tres posterior casco torso dorso mano rodillas
bash herramientas/campamento.sh "$n" 'campaña visor maniobras equipo niveles axilas'
nice -n 10 python3 herramientas/pares_campana.py --persona "$n"
nice -n 10 python3 herramientas/mide_panos.py --persona "$n" >>"$d/comprobacion.txt"
