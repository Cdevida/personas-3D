set -eu
export COTEJA=1
p=Registro/gestos/resto/base186
for a in claudia bruno;do
 f=Personajes/Bruno/modelo/Policia_Bruno_LOD0.glb;s=h
 if [ "$a" = claudia ];then f=../Reparto/Muestra-25/Policia_Claudia/Policia_Claudia_LOD0.glb;s=m;fi
 for lista in "$p"/lote*.txt;do
  salida="$p/$a-$1-$(basename "$lista" .txt).json"
  if [[ "$1" == antes && "${lista##*/}" < lote11.txt ]];then continue;fi
  if [ ! -s "$salida" ];then
   nice -n 10 node Visor/pruebas/revisa.mjs "$f" "$s" 0 1 "$salida.tmp" $(cat "$lista")
   python3 -B - "$lista" "$salida.tmp" <<'PY'
import sys,json
a=json.load(open(sys.argv[2]))
assert all('firma' in x for x in a) and {x['n'] for x in a}==set(open(sys.argv[1]).read().split()),a
PY
   mv "$salida.tmp" "$salida"
  fi
  if [ "$1" = despues ];then previo=${salida/despues/antes}; if [[ "${lista##*/}" < lote11.txt ]];then previo=${previo/base186/base61};fi;cmp "$salida" "$previo";fi
  echo "$salida"
 done
done
