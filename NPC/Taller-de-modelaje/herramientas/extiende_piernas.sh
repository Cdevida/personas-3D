#!/bin/bash
# Copia única de los veinte originales y comparación de todos los bloques ajenos a las piernas.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
export TMPDIR=${TMPDIR:-/tmp/npc-uipaf}
d=Registro/antes-de-las-piernas
mkdir -p "$d" "$TMPDIR"
for n in Alvaro Asier Maialen Genaro; do
 for nivel in LOD0 LOD1 LOD2 cine cuerpo;do
  p=UIP_${n}_$nivel.glb
  if [[ ! -e "$d/$p" ]];then cp -p "Personajes/$n/modelo/$p" "$d/$p";fi
 done
done
for n in "$@"; do
 case "$n" in Alvaro|Asier|Maialen|Genaro) ;; *) exit 2;; esac
 if [[ ! -s "$d/$n-antes.jpg" ]];then bash herramientas/vista_piernas.sh "$n" antes;fi
 for p in "$d"/UIP_"$n"_*.glb;do cmp "$p" "Personajes/$n/modelo/${p##*/}";done
 nice -n 10 python3 herramientas/piernas_uip.py "$d"/UIP_"$n"_*.glb |tee "$d/$n.txt"
 nice -n 10 python3 herramientas/comprueba.py Personajes/"$n"/modelo/UIP_*.glb |tee -a "$d/$n.txt"
 nice -n 10 python3 herramientas/valida.py --persona "$n" |tee -a "$d/$n.txt"
 bash herramientas/vista_piernas.sh "$n" despues
 nice -n 10 python3 herramientas/pares_piernas.py "$n"
done
