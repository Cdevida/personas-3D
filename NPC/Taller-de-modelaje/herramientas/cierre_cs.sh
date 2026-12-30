#!/bin/bash
set -eu
n=$1
d=Personajes/$n/datos
export TMPDIR=${TMPDIR:-/tmp/npc-covaseba27}
for fase in "${@:2}"; do
 case "$fase" in
 niveles) bash herramientas/entrega_fila.sh "$n" niveles validar;;
 visor)
 for grupo in color casco cuerpo carrera paso agarre fila uniforme piel linea;do
 bash herramientas/visor_cs.sh "$n" "$grupo" >"$d/visor-$grupo.log" 2>&1 || echo "Revisar $grupo"
 done
 nice -n 10 python3 herramientas/pares_fila.py --persona "$n" visor
 nice -n 10 python3 herramientas/color_fila_cs.py --persona "$n" visor
 if [[ $n == Covadonga ]];then bash herramientas/nuca_cs.sh "$n";fi;;
 control)
 bash herramientas/apoyo_fila.sh "$n"
 bash herramientas/manga_fila.sh "$n";;
 blender) bash herramientas/entrega_fila.sh "$n" blender;;
 esac
done
