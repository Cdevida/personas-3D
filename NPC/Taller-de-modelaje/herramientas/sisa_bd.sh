set -eu
n=$1
d=Personajes/$n/datos
mkdir -p "$d/antes/modelo"
if [[ $2 == copia ]]; then
 cp Personajes/$n/modelo/GEO_*.glb "$d/antes/modelo/"
 [[ ! -f Personajes/$n/laminas/axilas.jpg ]] || cp Personajes/$n/laminas/axilas.jpg "$d/antes/"
fi
nice -n 10 python3 herramientas/sisa_bd.py "$n"
bash herramientas/revisa_bd.sh "$n" mide cruce axilas
