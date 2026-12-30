set -euo pipefail
n=$1
nice -n 10 python3 herramientas/pelo_bd.py "$n" | tee Personajes/"$n"/datos/triangulos.txt
if [[ $n == Beltran ]]; then bash herramientas/revisa_bd.sh "$n" barba; fi
bash herramientas/revisa_bd.sh "$n" mide cruce
cat Personajes/"$n"/datos/contacto.txt
