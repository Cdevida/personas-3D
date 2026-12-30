#!/bin/bash
# Desde la raíz del taller, con la anatomía y fotos aprobadas de la ficha vigente.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
case "$n" in Covadonga|Sebastian) ;; *) exit 2;; esac
export TMPDIR=${TMPDIR:-/tmp/npc-cs-$n}
mkdir -p "$TMPDIR"
d=Personajes/$n/datos
for etapa in "${@:2}";do
 case "$etapa" in
 gris)
 bash herramientas/estudio_fila.sh "$n" gris
 nice -n 10 python3 herramientas/perfil_fila.py --persona "$n" gris;;
 piel)
 bash herramientas/estudio_fila.sh "$n" mapas
 cp "$d"/calibrado/{piel_cabeza.png,piel_cuerpo.png,tinte-visor.npy} "$d/"
 bash herramientas/entrega_fila.sh "$n" estudio
 nice -n 10 python3 herramientas/color_fila_cs.py --persona "$n";;
 uniforme)
 bash herramientas/entrega_fila.sh "$n" preparar
 nice -n 10 python3 herramientas/color_fila_cs.py --persona "$n" visor ajusta reaplica
 bash herramientas/servicio_fila.sh "$n" apoyo;;
 niveles|visor|blender|control) bash herramientas/cierre_cs.sh "$n" "$etapa";;
 *) echo "Etapa desconocida $etapa" >&2; exit 2;;
 esac
done
