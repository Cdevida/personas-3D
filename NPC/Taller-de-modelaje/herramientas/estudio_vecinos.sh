#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" TMPDIR=/tmp/npc-miriam-estudio OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
[[ "$n" == Miriam ]] || { echo "Estudio preparado únicamente para Miriam"; exit 1; }
mkdir -p "$TMPDIR" Personajes/"$n"/{datos,laminas}
if [[ $2 == gris ]];then
 nice -n 10 python3 herramientas/retrato.py --persona "$n" iris
 bash herramientas/taller.sh "$n" gris encaje silueta
 nice -n 10 python3 herramientas/ciudad.py --persona "$n" gris
 nice -n 10 python3 herramientas/silueta_vecinos.py --persona "$n"
 nice -n 10 python3 herramientas/registro_vecinos.py --persona "$n"
fi
if [[ $2 == mapas ]];then bash herramientas/prepara.sh "$n";fi
if [[ $2 == prueba || $2 == final ]];then
 nice -n 10 python3 herramientas/caida_vecinos.py --persona "$n"
 if [[ $2 == prueba ]];then
  bash herramientas/taller.sh "$n" pelo encaje cabeza
 else
  bash herramientas/taller.sh "$n" pelo final
 fi
fi
if [[ $2 == visor ]];then
 d=Personajes/$n/datos
 bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 "$d/estudio.blend" --python-exit-code 1 -P herramientas/risa_estudio.py -- --persona "$n" >"$TMPDIR/risa" 2>&1 || { tail -18 "$TMPDIR/risa"; exit 1; }
 bash herramientas/visor_estudio.sh "$n"
 bash herramientas/visor_estudio.sh "$n" cuerpo
 nice -n 10 python3 herramientas/ciudad.py --persona "$n"
 nice -n 10 python3 herramientas/pares_vecinos.py --persona "$n"
fi
if [[ $2 == color ]];then nice -n 10 python3 herramientas/ocho_vecinos.py --persona "$n";fi
