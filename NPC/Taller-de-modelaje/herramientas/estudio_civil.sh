#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="/tmp/npc-soalan"
mkdir -p "$TMPDIR"
n=$1
d=Personajes/$n/datos
mkdir -p "$d" "Personajes/$n/laminas"
case "$2" in
gris)
 nice -n 10 python3 herramientas/retrato.py --persona "$n" iris
 bash herramientas/taller.sh "$n" gris encaje silueta
 nice -n 10 python3 herramientas/ciudad.py --persona "$n" gris
 exit;;
mapas) bash herramientas/prepara.sh "$n"; exit;;
final|laminas)
 bash herramientas/taller.sh "$n" pelo final
 nice -n 10 python3 herramientas/ciudad.py --persona "$n"
 nice -n 10 python3 herramientas/proporcion.py --persona "$n"
 if [[ "$2" == laminas ]];then exit;fi
 ;;
visor|capturas|boca) ;;
*) exit 2;;
esac
if [[ "$2" != capturas ]];then
 bash herramientas/risa_estudio.sh "$n"
 if [[ "$2" == boca ]];then exit;fi
fi
bash herramientas/visor_estudio.sh "$n"
bash herramientas/visor_estudio.sh "$n" cuerpo
mv "$d/prueba.blend" "$d/estudio.blend"
bash herramientas/revisa.sh "$n"
if [[ "$n" == Alan ]];then bash herramientas/visor_estudio.sh "$n" torso;fi
nice -n 10 python3 herramientas/control_civil.py --persona "$n"
