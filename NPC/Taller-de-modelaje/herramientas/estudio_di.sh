#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/npc-dalia-isidro
mkdir -p "$TMPDIR"
n=$1
d=Personajes/$n/datos
mkdir -p "$d" "Personajes/$n/laminas"
case "$2" in
gris)
 nice -n 10 python3 herramientas/retrato.py --persona "$n" iris
 bash herramientas/taller.sh "$n" gris encaje silueta
 nice -n 10 python3 herramientas/ajusta_estudio.py --persona "$n" previo
 cp "$d/cotas.txt" "$d/encaje.txt"
 for i in 03 04;do cp "Personajes/$n/laminas/encima-$i.png" "$d/gris-$i.png";done
 if [[ "$n" == Mireya ]];then nice -n 10 python3 herramientas/geo_laminas.py --persona "$n" arcilla;fi
 ;;
final|color|pelo)
 if [[ $2 == final ]];then bash herramientas/taller.sh "$n" mapas;fi
 if [[ $2 != pelo ]];then nice -n 10 python3 herramientas/geo_laminas.py --persona "$n" textura;fi
 if [[ $n == Isidro ]];then
  bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/rapado_di.py -- herramientas/estudio.py --persona "$n" pelo final > "$d/estudio-color.txt" 2>&1
 else bash herramientas/taller.sh "$n" pelo final;fi
 nice -n 10 python3 herramientas/compara.py --persona "$n" final
 nice -n 10 python3 herramientas/ajusta_estudio.py --persona "$n"
 nice -n 10 python3 herramientas/proporcion.py --persona "$n"
 nice -n 10 python3 herramientas/geo_laminas.py --persona "$n" ojos entero
 ;;
visor)
 bash herramientas/risa_estudio.sh "$n"
 bash herramientas/visor_estudio.sh "$n"
 mv "$d/prueba.blend" "$d/estudio.blend"
 bash herramientas/revisa.sh "$n"
 bash herramientas/visor_estudio.sh "$n" cuerpo
 if [[ "$n" == Cosme ]];then bash herramientas/visor_estudio.sh "$n" torso;fi
 nice -n 10 python3 herramientas/geo_laminas.py --persona "$n" verifica
 ;;
esac
