set -eu
n=$1
bash herramientas/estudio_bd.sh "$n" gris
for i in frente perfil;do cp Personajes/$n/laminas/$i-par.png Personajes/$n/datos/gris-$i.png;done
bash herramientas/taller.sh "$n" mapas
