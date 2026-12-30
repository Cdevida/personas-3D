#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" TMPDIR=/tmp/npc-pielab PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
n=$1
case "$n" in Araceli|Begona) ;; *) exit 2;; esac
d=Registro/piel-ab/$n
p=Personajes/$n
for accion in "${@:2}"; do
case "$accion" in
 exporta) nice -n 10 python3 herramientas/piel_ab.py "$n" LOD0 LOD1 LOD2 cine cuerpo;;
 valida)
 { nice -n 10 python3 herramientas/comprueba.py "$p"/modelo/*.glb
 nice -n 10 python3 herramientas/valida.py --persona "$n"
 nice -n 10 python3 herramientas/verifica_piel_ab.py "$n"
 } | tee "$d/control.txt"
 cp "$d/control.txt" "$p/datos/comprobacion.txt";;
 visor) bash herramientas/pareja_ab.sh "$n" color mide
 bash herramientas/mira_piel_ab.sh "$n" despues;;
 compara) nice -n 10 python3 herramientas/compara_piel_ab.py "$n";;
 blender) bash herramientas/gpu.sh nice -n 10 blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P herramientas/blender_piel_ab.py -- "$n";;
esac
done
