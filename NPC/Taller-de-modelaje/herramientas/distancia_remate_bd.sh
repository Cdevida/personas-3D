set -eu
n=$1
d=Registro/geo-bd/remate/$n/despues
codigo=$(sed -n '/^const pulsa=/,/^if(grupo===.apoyo./p' herramientas/visor_geo.sh|sed '$d;s/caja_(4)/caja_(3)/')
codigo+="
pulsa('#luces','Estudio')
$(sed -n '/^function foto/,/^function viste/p' herramientas/mira_remate_bd.sh)
function distancia(casco){
 viste(casco)
 for(const alto of [.32,.72,1.80]) foto(0,alto)
}
distancia(false);distancia(true)
pulsa('#s-gesto','Reír')
for(let j=0;j<93;j++)visor.avanza(1/60)
equipo('gafas',false);for(const alto of [.32,.72,1.80]) foto(0,alto)
document.body.append(w);return datos"
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$d/distancia.jpg" "const nombre='$n';$codigo" 2704 2704
