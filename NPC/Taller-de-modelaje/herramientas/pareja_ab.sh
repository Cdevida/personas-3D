#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
case "$n" in Araceli|Begona) ;; *) exit 2;; esac
export TMPDIR=${TMPDIR:-/tmp/npc-uipab241}
mkdir -p "$TMPDIR"
for etapa in "${@:2}";do
 case "$etapa" in
 gris) bash herramientas/estudio_fila.sh "$n" gris
 nice -n 10 python3 herramientas/perfil_fila.py --persona "$n" gris;;
 atlas) cp Registro/ajuste-pelo/onda-2048.png "Personajes/$n/datos/mechon_c.png"
 nice -n 10 python3 -c 'from PIL import Image;import sys;Image.open("Registro/ajuste-pelo/onda-2048-n.jpg").save(sys.argv[1])' "Personajes/$n/datos/mechon_n.png";;
 pigmento) nice -n 10 python3 herramientas/retrato.py --persona "$n";;
 color|casco|cuerpo_v|carrera|paso|agarre|fila|uniforme|piel_v) bash herramientas/visor_ab.sh "$n" "${etapa%_v}" > "Personajes/$n/datos/visor-$etapa.log" 2>&1;;
 tono) nice -n 10 python3 herramientas/tono_ab.py --persona "$n";;
 mide) nice -n 10 python3 herramientas/mide_ab.py --persona "$n";;
 pares) nice -n 10 python3 herramientas/pares_fila.py --persona "$n" visor;;
 control) bash herramientas/cierre_cs.sh "$n" control;;
 fin) bash herramientas/pareja_ab.sh "$n" tono niveles validar color mide casco cuerpo_v carrera paso agarre fila uniforme pares blender control;;
 casco_malla) nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/lote.py -- herramientas/casco_ab.py --persona "$n" | tee "Personajes/$n/datos/casco-malla.txt";;
 distancia) nice -n 10 python3 herramientas/distancia_ab.py --persona "$n";;
 mapas) bash herramientas/estudio_fila.sh "$n" mapas;;
 *) bash herramientas/entrega_fila.sh "$n" "$etapa";;
 esac
done
