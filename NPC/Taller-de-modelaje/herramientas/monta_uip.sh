#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=${TMPDIR:-/tmp/npc-uip3}
mkdir -p "$TMPDIR"
n=$1
for k in ${2:-simula bordado marcas monta prepara LOD0 LOD1 LOD2 cine cuerpo mide}; do
 case "$k" in
 simula) bash herramientas/sim.sh "$n";;
 marcas) nice -n 10 python3 herramientas/marcas_uip.py --persona "$n"; nice -n 10 python3 herramientas/relieve_uip.py --persona "$n";;
 mide) nice -n 10 python3 herramientas/saliente_uip.py UIP_"$n" --guardar
 nice -n 10 python3 herramientas/comprueba.py Personajes/"$n"/modelo/UIP_*.glb | tee Personajes/"$n"/datos/comprobacion.txt;;
 *) bash herramientas/corre.sh "$k" "$n";;
 esac
done
