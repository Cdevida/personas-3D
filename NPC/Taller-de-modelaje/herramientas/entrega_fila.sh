#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
export TMPDIR=${TMPDIR:-/tmp/npc-uipaf}
mkdir -p "$TMPDIR"
for etapa in "${@:2}";do
 case "$etapa" in
 estudio)
 bash herramientas/estudio_fila.sh "$n" final
 nice -n 10 python3 herramientas/perfil_fila.py --persona "$n";;
 antes) bash herramientas/vista_piernas.sh "$n" antes;;
 niveles)
 bash herramientas/servicio_fila.sh "$n" niveles
 nice -n 10 python3 herramientas/piernas_uip.py Personajes/"$n"/modelo/UIP_*_{LOD0,LOD1,LOD2,cine}.glb;;
 despues)
 bash herramientas/vista_piernas.sh "$n" despues
 nice -n 10 python3 herramientas/pares_piernas.py "$n";;
 visor)
 for grupo in cuerpo casco carrera paso agarre fila uniforme piel linea;do
 bash herramientas/visor_fila.sh "$n" "$grupo" || echo "Fallo del visor en $grupo" >&2
 done
 nice -n 10 python3 herramientas/pares_fila.py --persona "$n" visor;;
 *) bash herramientas/servicio_fila.sh "$n" "$etapa";;
 esac
done
