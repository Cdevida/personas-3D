#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" TMPDIR=/tmp/npc-yusou OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR" Personajes/"$1"/{datos,laminas}
n=$1
case "$2" in
gris)
 nice -n 10 python3 herramientas/retrato.py --persona "$n" iris
 bash herramientas/taller.sh "$n" gris encaje silueta
 nice -n 10 python3 herramientas/ciudad.py --persona "$n" gris
 cp Personajes/"$n"/laminas/encima-03.png Personajes/"$n"/datos/gris-03.png;;
mapas) bash herramientas/prepara.sh "$n";;
esac
case "$2" in
prueba)
 bash herramientas/taller.sh "$n" pelo encaje cabeza
 nice -n 10 python3 herramientas/pares_barrio.py --persona "$n" prueba;;
final)
 bash herramientas/taller.sh "$n" pelo final
 nice -n 10 python3 herramientas/ciudad.py --persona "$n"
 nice -n 10 python3 herramientas/pares_barrio.py --persona "$n"
 nice -n 10 python3 herramientas/proporcion.py --persona "$n";;
visor)
 bash herramientas/risa_estudio.sh "$n"
 bash herramientas/visor_estudio.sh "$n"
 bash herramientas/visor_estudio.sh "$n" cuerpo
 d=Personajes/$n/datos
 mv "$d/prueba.blend" "$d/estudio.blend"
 bash herramientas/revisa.sh "$n"
 nice -n 10 python3 herramientas/control_civil.py --persona "$n";;
esac
if [[ "$2" == movimiento ]];then
 bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 "Personajes/$n/datos/estudio.blend" --python-exit-code 1 -P herramientas/movimiento_melena.py -- --persona "$n" guardar
fi
