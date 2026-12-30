#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" TMPDIR=/tmp/npc-nispero OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
sed 's@/tmp/npc-yusou@/tmp/npc-nispero@g' herramientas/barrio.sh > "$TMPDIR/barrio.sh"
n=$1
shift
for fase in "$@"; do
case "$fase" in
visor_cuerpo) bash herramientas/visor_estudio.sh "$n" cuerpo;;
flexion) bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/flexion_nispero.py -- --persona "$n";;
dorso) bash herramientas/taller.sh "$n" pelo final dorso_patio;;
texturas) nice -n 10 python3 herramientas/retrato.py --persona "$n";;
final) bash "$TMPDIR/barrio.sh" "$n" final; cp Personajes/"$n"/datos/costado-par.png Personajes/"$n"/laminas/; for i in 03 04;do cp Personajes/"$n"/datos/gris-$i.png Personajes/"$n"/laminas/encima-$i.png;done;;
control) nice -n 10 python3 herramientas/pigmento_nispero.py --persona "$n"; bash herramientas/risa_estudio.sh "$n"; bash herramientas/visor_estudio.sh "$n"; bash herramientas/visor_estudio.sh "$n" cuerpo; nice -n 10 python3 herramientas/color_nispero.py --persona "$n"; nice -n 10 python3 herramientas/revision_nispero.py --persona "$n"; nice -n 10 python3 herramientas/ocho_nispero.py --persona "$n" entrega;;
gris) bash "$TMPDIR/barrio.sh" "$n" gris
 nice -n 10 python3 herramientas/silueta_nispero.py --persona "$n";;
*) bash "$TMPDIR/barrio.sh" "$n" "$fase";;
esac
done
