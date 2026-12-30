#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" TMPDIR=/tmp/npc-mirlo OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
shift
[[ $n = Rosalia || $n = Anselmo ]]
d=Personajes/$n/datos
mkdir -p "$d" "$TMPDIR" Personajes/$n/laminas
py(){ nice -n 10 python3 herramientas/"$1".py --persona "$n" "${@:2}"; }
for etapa;do
case $etapa in
ajuste) bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/lote.py -- herramientas/encaja_mirlo.py --persona "$n";;
gris) py retrato iris; bash herramientas/taller.sh "$n" gris encaje silueta; py ciudad gris; py registro_mirlo;;
mapas) bash herramientas/taller.sh "$n" mapas;py cutis_mirlo;;
cutis) py cutis_mirlo;;
pelo) py pelo_mirlo;;
prueba|final) modo="encaje cabeza"; if [[ $etapa = final ]];then modo=final;fi; bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/estudio_mirlo.py -- --persona "$n" pelo $modo >"$TMPDIR/render" 2>&1 || { tail -18 "$TMPDIR/render";exit 1; };;
visor) bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 "$d/estudio.blend" --python-exit-code 1 -P herramientas/risa_estudio.py -- --persona "$n" >"$TMPDIR/risa" 2>&1 || { tail -18 "$TMPDIR/risa";exit 1; };;
captura) py material_mirlo; bash herramientas/visor_mirlo.sh "$n"; bash herramientas/visor_mirlo.sh "$n" cuerpo;bash herramientas/escalas_mirlo.sh "$n";;
pares) py ciudad; py pares_mirlo;py ocho_vecinos;;
control) bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/control_mirlo.py -- --persona "$n" >"$TMPDIR/control" 2>&1 || { tail -18 "$TMPDIR/control";exit 1; };;
izquierda) bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 "$d/estudio.blend" --python-exit-code 1 -P herramientas/mano_mirlo.py -- --persona "$n" >"$TMPDIR/izquierda" 2>&1 || { tail -18 "$TMPDIR/izquierda";exit 1; };;
esac
done
