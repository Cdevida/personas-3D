#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
export TMPDIR=${TMPDIR:-/tmp/npc-fila-$n}
mkdir -p "$TMPDIR"
d=Personajes/$n/datos
for etapa in "${@:2}";do
 case "$etapa" in
 preparar) bash herramientas/monta_uip.sh "$n" 'simula bordado marcas monta prepara';;
 apoyo)
 # Primera exportación para que el visor resuelva los dedos en este esqueleto.
 bash herramientas/corre.sh LOD0 "$n"
 bash herramientas/visor_fila.sh "$n" apoyo;;
 niveles) bash herramientas/monta_uip.sh "$n" 'LOD0 LOD1 LOD2 cine cuerpo';;
 validar)
 bash herramientas/monta_uip.sh "$n" mide
 nice -n 10 python3 herramientas/valida.py --persona "$n" | tee -a "$d/comprobacion.txt"
 PYTHONPATH="herramientas:$PYTHONPATH" nice -n 10 python3 - "$n" <<'PY' | tee "$d/asa.txt"
import sys
from pathlib import Path
n=sys.argv.pop()
from mide_asa_uip import mide
for p in sorted(Path('Personajes',n,'modelo').glob('*.glb')):
    if 'cuerpo' not in p.name:mide(p)
PY
 ;;
 blender)
 bash herramientas/muestra.sh "$n" frente espalda lado tres posterior torso dorso mano rodillas casco
 nice -n 10 python3 herramientas/pares_fila.py --persona "$n";;
 visor) bash herramientas/visor_fila.sh "$n" cuerpo uniforme casco agarre paso carrera piel linea
 nice -n 10 python3 herramientas/pares_fila.py --persona "$n" visor;;
 *) bash herramientas/corre.sh "$etapa" "$n";;
 esac
done
