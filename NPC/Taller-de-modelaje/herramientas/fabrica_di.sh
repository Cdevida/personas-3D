set -eu
n=$1
bash herramientas/taller.sh "$n" mapas
bash herramientas/estudio_di.sh "$n" color
bash herramientas/monta_di.sh "$n" "tela mapas monta prepara LOD0 LOD1 LOD2 cine cuerpo"
