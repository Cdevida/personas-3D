set -eu
n=$1
export TMPDIR=/tmp/npc-dalia-isidro
mkdir -p "$TMPDIR"
for grupo in "${@:2}"; do
 case "$grupo" in
 color) sed 's/brazo,-1.16/brazo,-.60/;s/),.6)/),.45)/' herramientas/visor_cs.sh | bash -s "$n" color;;
 *) sed -e "s/nombre==='Mireya'?1.93:2.08/nombre==='Dalia'?1.93:2.23/" -e 's@/tmp/npc-geo3@/tmp/npc-dalia-isidro@g' -e 's@cd "$(dirname "$0")/.."@:@' -e "/const r=a.raiz,w=/i pulsa('#luces','Estudio')" -e '/^document.body.append(w)/i\
if(grupo==="ojos"){ \
 for(const estado of [0,1,2]){ \
  equipo("casco",estado===2); equipo("gafas",estado===2); equipo("pasamontañas",estado>0); \
  toma("Mirada",0,.190,cabeza,.061);\
 } \
}\
if(grupo==="pelo"){\
 for(const casco of [true,false]){\
 equipo("casco",casco); equipo("gafas",false); equipo("pasamontañas",false);\
 for(const g of [0,1.57,3.14,-1.57])toma(casco?"Casco":"Descubierta",g,.345,cabeza,.046)\
 }\
 equipo("pasamontañas",true);for(const g of [0,1.57,3.14,-1.57])toma("Pasamontañas",g,.345,cabeza,.046)\
}' herramientas/visor_geo.sh | bash -s "$n" "$grupo";;
 esac
done
