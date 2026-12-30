#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" TMPDIR=/tmp/npc-manuel-estudio OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
[[ "$n" == Manuel ]] || { echo "Estudio preparado únicamente para Manuel"; exit 1; }
mkdir -p "$TMPDIR" Personajes/"$n"/{datos,laminas}
if [[ $2 == gris ]];then
 nice -n 10 python3 herramientas/retrato.py --persona "$n" iris
 bash herramientas/taller.sh "$n" gris encaje silueta
 nice -n 10 python3 herramientas/ciudad.py --persona "$n" gris
 nice -n 10 python3 herramientas/silueta_vecinos.py --persona "$n"
 nice -n 10 python3 herramientas/registro_vecinos.py --persona "$n"
fi
if [[ $2 == mapas ]];then bash herramientas/taller.sh "$n" mapas; nice -n 10 python3 herramientas/retrato_manuel.py --persona "$n";fi
d=Personajes/Manuel/datos
blender_estudio(){
 bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 "$@" >"$TMPDIR/registro-manuel" 2>&1 || { tail -18 "$TMPDIR/registro-manuel"; exit 1; }
}
case "$2" in
piel|prueba|final)
 opciones=(encaje muestra)
 if [[ $2 == piel ]];then opciones=(final sinpelo cabeza);fi
 if [[ $2 == final ]];then opciones=(final);fi
 if [[ $2 != piel ]];then nice -n 10 python3 herramientas/atlas_manuel.py --persona Manuel;fi
 blender_estudio --python-exit-code 1 -P herramientas/manuel_blender.py -- --persona Manuel pelo "${opciones[@]}"
 ;;
risa)
 blender_estudio "$d/estudio.blend" --python-exit-code 1 -P herramientas/risa_manuel.py -- --persona Manuel
 ;;
esac
case "$2" in
textura) nice -n 10 python3 herramientas/retrato_manuel.py --persona Manuel;;
control)
 nice -n 10 python3 herramientas/comprueba_manuel.py
 bash herramientas/visor_manuel.sh escalas
 nice -n 10 python3 herramientas/ocho_manuel.py --persona Manuel
 blender_estudio --python-exit-code 1 -P herramientas/blender_manuel.py
 ;;
pares) nice -n 10 python3 herramientas/entrega_manuel.py --persona Manuel;;
esac
if [[ $2 == encuadre ]];then
 blender_estudio "$d/estudio.blend" --python-exit-code 1 -P herramientas/encuadre_manuel.py
 nice -n 10 python3 herramientas/ocho_manuel.py --persona Manuel
fi
