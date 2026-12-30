set -eu
n=$1
export TMPDIR=/tmp/npc-beldaf
mkdir -p "$TMPDIR"
for grupo in "${@:2}"; do
 case "$grupo" in
 color) bash herramientas/visor_cs.sh "$n" color;;
 *) sed -e 's@/tmp/npc-geo3@/tmp/npc-beldaf@g' -e 's@cd "$(dirname "$0")/.."@:@' -e "/const r=a.raiz,w=/i pulsa('#luces','Estudio')" -e '/^document.body.append(w)/i\
if(grupo==="pelo"){\
 for(const casco of [true,false]){\
 equipo("casco",casco); equipo("gafas",false); equipo("pasamontañas",false);\
 for(const g of [0,1.57,3.14,-1.57])toma(casco?"Casco":"Descubierta",g,.345,cabeza,.046)\
 }\
 equipo("pasamontañas",true);for(const g of [0,1.57,3.14,-1.57])toma("Pasamontañas",g,.345,cabeza,.046)\
}' herramientas/visor_geo.sh | bash -s "$n" "$grupo";;
 esac
done
