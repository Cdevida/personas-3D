#!/bin/bash
# Desde el Taller, una persona cada vez. Congelar el original antes de la primera pasada.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=$PWD/../Taller/py
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
n=$1
p=Personajes/$n
b=Registro/antes-pelo-uip/$n
r=Registro/pelo-uip/$n
mkdir -p "$r"
if [[ ! -d $b ]];then
    mkdir "$b"
    cp -a "$p/modelo" "$p/datos/anatomia.npz" "$p/ficha.py" "$b/"
    for x in "$p"/datos/{agente.pkl,preparado.pkl,mechon*};do
        if test -f "$x";then cp -a "$x" "$b/";fi
    done
    bash herramientas/mira_pelo_uip.sh "$n" antes
fi
nice -n 10 python3 herramientas/laminas_uip.py "$n"
bash herramientas/mira_pelo_uip.sh "$n" final
nice -n 10 python3 herramientas/comprueba.py "$p"/modelo/*.glb >"$r/comprueba.txt"
nice -n 10 python3 herramientas/valida.py --persona "$n" >"$r/valida.txt"
bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/blender_pelo_uip.py -- "$n" >"$r/blender.log"
