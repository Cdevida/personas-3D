set -eu
n=$1
d=Personajes/$n/datos
mkdir -p "$d/originales" "$d/antes/modelo"
if [[ $2 == originales ]];then cp Personajes/$n/modelo/GEO_*.glb "$d/originales/";fi
nice -n 10 python3 herramientas/pelo_di.py "$n"
cp Personajes/$n/modelo/GEO_*.glb "$d/antes/modelo/"
nice -n 10 python3 herramientas/sisa_di.py "$n"
bash herramientas/revisa_di.sh "$n" mide cruce color pelo cara uniforme
