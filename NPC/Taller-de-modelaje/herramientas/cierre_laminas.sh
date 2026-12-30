#!/bin/bash
# Desde la raíz tras comparar las muestras y guardar los controles previos.
set -euo pipefail
r=Registro/ajuste-pelo
nice -n 10 python3 herramientas/control_laminas.py instalar |tee "$r/peso.txt"
nice -n 10 python3 herramientas/comprueba.py Personajes/{Aminata,Yeray}/modelo/*.glb |tee "$r/comprueba.txt"
for n in Aminata Yeray;do
    nice -n 10 python3 herramientas/valida.py --persona "$n" |tee "$r/$n-valida.txt"
done
bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/blender_laminas.py > "$r/blender.log"
for n in Aminata Yeray;do
    cmp "Personajes/$n/datos/ajuste-LOD0.glb" Personajes/"$n"/modelo/*_LOD0.glb
    bash herramientas/tamanos_pelo.sh "$n" LOD2 LOD2
done
nice -n 10 python3 herramientas/mide_cobre.py > "$r/cobre.txt"
nice -n 10 python3 herramientas/pares_ajuste.py
