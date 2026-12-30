#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
export TMPDIR=${TMPDIR:-/tmp/npc-fila-$n}
mkdir -p "$TMPDIR" Personajes/"$n"/{datos,laminas,modelo}
for etapa in "${@:2}";do
 case "$etapa" in
 gris)
 nice -n 10 python3 herramientas/retrato.py --persona "$n" iris
 bash herramientas/taller.sh "$n" gris encaje silueta
 nice -n 10 python3 herramientas/ciudad.py --persona "$n" gris
 nice -n 10 python3 herramientas/ajusta_estudio.py --persona "$n" previo
 cp Personajes/"$n"/laminas/encima-04.png Personajes/"$n"/datos/gris-04.png;;
 mapas) bash herramientas/prepara.sh "$n";;
 prueba|final)
 if [[ "$etapa" == prueba ]];then
 bash herramientas/taller.sh "$n" pelo encaje cabeza
 nice -n 10 python3 herramientas/pares_barrio.py --persona "$n" prueba
 else
 bash herramientas/taller.sh "$n" pelo final
 for k in ciudad pares_barrio;do nice -n 10 python3 herramientas/"$k".py --persona "$n";done
 nice -n 10 python3 herramientas/compara.py --persona "$n" final
 nice -n 10 python3 herramientas/ajusta_estudio.py --persona "$n"
 nice -n 10 python3 herramientas/proporcion.py --persona "$n"
 fi;;
 esac
done
