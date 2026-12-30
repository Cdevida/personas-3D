#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/npc-beldaf
mkdir -p "$TMPDIR"
n=$1
for k in ${2:-tela mapas monta prepara LOD0 LOD1 LOD2 cine cuerpo mide};do
 case "$k" in
 tela) bash herramientas/sim.sh "$n";;
 mapas) bash herramientas/corre.sh bordado "$n"; nice -n 10 python3 herramientas/marcas_uip.py --persona "$n";;
 mide) nice -n 10 python3 herramientas/saliente_uip.py GEO_"$n" --guardar
 nice -n 10 python3 herramientas/comprueba.py Personajes/"$n"/modelo/GEO_*.glb; nice -n 10 python3 herramientas/valida.py --persona "$n";;
 *) bash herramientas/corre.sh "$k" "$n";;
 esac
done
