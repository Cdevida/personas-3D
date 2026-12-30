# Desde el Taller, una orden cada vez. La carpeta de referencia debe existir.
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=$PWD/../Taller/py
export TMPDIR=${TMPDIR:-/tmp/npc-resto} OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
mkdir -p "$TMPDIR"
p=Registro/gestos/resto
c=../Reparto/Muestra-25/Policia_Claudia/Policia_Claudia_LOD0.glb
b=Personajes/Bruno/modelo/Policia_Bruno_LOD0.glb
medir(){
 nice -n 10 node Visor/pruebas/revisa.mjs "$1" "$2" 0 1 "$3" $(cat "$4")
 python3 -B - "$3" "$4" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
assert all('error' not in x for x in d),[x for x in d if 'error' in x]
assert {x['n']for x in d}==set(open(sys.argv[2]).read().split())
PY
}
case "$1" in
 plan) python3 -B Visor/pruebas/resto.py plan;;
 control)
  export COTEJA=1
  medir "$c" m "$p/seleccion-claudia-$2.json" "$p/seleccion.txt"
  medir "$b" h "$p/seleccion-bruno-$2.json" "$p/seleccion.txt"
  if [ "$2" = despues ];then
    for actor in claudia bruno;do cmp "$p/seleccion-$actor-antes.json" "$p/seleccion-$actor-despues.json";done
  fi;;
 medir)
  export CONTACTOS=1
  if [ "$3" = despues ];then medir "$c" m "$p/$2/claudia-$3.json" "$p/$2/nombres.txt";fi
  medir "$b" h "$p/$2/bruno-$3.json" "$p/$2/nombres.txt";;
 fotos)
  grupo=$2; etapa=$3;shift 3
  python3 -B Visor/pruebas/resto.py "$etapa" "$grupo" "$@"
  bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$p/$grupo/tanda-$etapa.json" resto 1270 768;;
esac
