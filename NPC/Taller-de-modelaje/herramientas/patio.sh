#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=$PWD/../Taller/py OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/npc-patio
mkdir -p "$TMPDIR"
n=$1
d=Personajes/$n/datos
shift
function ejecutar_civil(){
 nice -n 10 blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P herramientas/lote.py -- "herramientas/$1.py" "$2" --persona "$n"
}
for modo in "$@"; do
 case "$modo" in
 avance) bash herramientas/patio_visor.sh "$n" cuerpo detalle pasos;; visor) bash herramientas/patio_visor.sh "$n" remate retrato cuerpo detalle pasos gestos lejos;; prueba) bash herramientas/patio_visor.sh "$n" cuerpo detalle;;
 solo) ejecutar_civil patio_patron solo;;
 piel) nice -n 10 python3 herramientas/patio_piel.py --persona "$n";;
 patron) nice -n 10 g++ -O3 -std=c++17 herramientas/tela.cpp -o "$d/tela"
 ejecutar_civil patio_patron patron;;
 mapas) bash herramientas/prepara.sh "$n";;
 telas) nice -n 10 python3 herramientas/telas.py "$d/" --persona "$n"
 nice -n 10 python3 herramientas/texturas.py --persona "$n"
 nice -n 10 python3 herramientas/azahar_fibra.py --persona "$n"; nice -n 10 python3 herramientas/patio_piel.py --persona "$n";;
 fotos) bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/azahar_foto.py -- --persona "$n"
 nice -n 10 python3 herramientas/azahar_pares.py --persona "$n";;
 valida) nice -n 10 python3 herramientas/valida.py --persona "$n";;
 entrega)
 bash herramientas/patio.sh "$n" control > "$d/control-calle.txt"
 bash herramientas/patio.sh "$n" valida > "$d/valida-calle.txt"
 nice -n 10 python3 herramientas/patio_color.py --persona "$n"
 bash herramientas/patio.sh "$n" cruces
 nice -n 10 python3 herramientas/patio_compara.py --persona "$n"
 nice -n 10 python3 herramientas/patio_entrega.py --persona "$n";;
 sisa) ejecutar_civil azahar_sisa sisa > "$d/control-sisa.txt"; cat "$d/control-sisa.txt";;
 cruces) ejecutar_civil patio_cruces cruces > "$d/cruces-calle.txt"; cat "$d/cruces-calle.txt";;
 control) nice -n 10 python3 herramientas/comprueba.py Personajes/"$n"/modelo/*.glb;;
 *) ejecutar_civil patio_juego "$modo";;
 esac
done
