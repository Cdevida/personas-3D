#!/bin/bash
# Desde la raíz del Taller con TMPDIR propio y los patrones ya generados.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
d=Registro/remate-fila
gente=(Almudena Fabian Asier Maialen Genaro Alvaro)
for etapa in "$@";do
case "$etapa" in
 binarios)
 nice -n 10 python3 herramientas/acabado_fila.py LOD0,LOD1,LOD2,cine,cuerpo "${gente[@]}"|tee "$d/exportacion.txt";;
 verificar)
 bash herramientas/valida_remate.sh
 for n in Almudena Fabian;do
  nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/lote.py -- herramientas/cruces_fila.py --persona "$n" > "$d/$n-cruces.txt"
 done;;
 visor)
 for n in "${gente[@]}";do bash herramientas/retrato_remate.sh "$n" despues;done;;
 cascos)
 for n in Asier Genaro Alvaro Maialen;do bash herramientas/retrato_remate.sh "$n" despues;done;;
 comparar)
 nice -n 10 python3 herramientas/pares_remate.py "${gente[@]}";;
 blender)
 for n in "${gente[@]}";do
  bash herramientas/gpu.sh nice -n 10 blender -b -t 3 --factory-startup --python-exit-code 1 -P herramientas/lote.py -- herramientas/casco_remate.py --persona "$n"
 done;;
 linea)
 bash herramientas/comprueba_linea.sh;;
esac
done
