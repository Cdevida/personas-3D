#!/bin/bash
set -eu
n=$1
codigo=$(sed -n '/^const pulsa=/,/^if(grupo===.cuerpo.)/{ /^if(grupo===.cuerpo.)/d;p; }' herramientas/visor_uip.sh)
codigo+="
pulsa('#luces','Estudio')
a.uip.aplica(null,2,false)
await abre()
for(let i=0;i<60;i++)visor.avanza(1/60)
toma('Visera arriba',0,.44,cabeza,.041)
toma('Cuello',0,.27,cabeza,-.072)
pulsa('#s-equipo','Casco')
for(let i=0;i<25;i++)visor.avanza(1/60)
toma('Sin casco',0,.361,cabeza,.052)
toma('Perfil',1.23,.38,cabeza,.038)
pulsa('#s-gesto','Reír')
for(let i=1;i<=86;i++){
 visor.avanza(1/60)
 if([32,55,70,86].includes(i))toma('Risa '+i,i===70?.81:.05,.345,cabeza,.049)
}
pulsa('#s-gesto','Reposo');pulsa('#s-equipo','Casco')
const agacha=await gesto('agacharse')
for(const [t,g] of [[.1,3.14],[1.6,2.1],[3.3,3.14],[4.4,2.66]]){
 agacha(t);toma('Agacharse '+t,g,.46,cabeza,-.022)
}
if(nombre==='Sebastian'){
 pulsa('#s-gesto','Reposo')
 for(let j=0;j<60;j++)visor.avanza(1/60)
 const alto=6*Math.tan(visor.camara().fov*Math.PI/360)
 for(const c of [1,0]){
 if(!c)pulsa('#s-equipo','Casco')
 for(let j=0;j<25;j++)visor.avanza(1/60)
 toma('3 m',0,alto,cabeza,-.31)
 toma('3 m lateral',.76,alto,cabeza,-.31)
 }
}
document.body.append(w);return datos"
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "Personajes/$n/laminas/remate-$2.jpg" "const nombre='$n';$codigo" 2400 "$([ "$n" = Sebastian ] && echo 2496 || echo 1870)"
