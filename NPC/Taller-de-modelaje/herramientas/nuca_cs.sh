#!/bin/bash
# Encuadres de la salida de la coleta y matrices simultáneas del esqueleto en el visor.
set -eu
n=$1
d=Personajes/$n/datos
codigo=$(sed -n '/^const pulsa=/,/^if(grupo===.cuerpo.)/{ /^if(grupo===.cuerpo.)/d;p; }' herramientas/visor_uip.sh)
codigo+="
pulsa('#luces','Estudio')
const poses={}
function registra(clave){
 r.updateMatrixWorld(true)
 let piel
 r.traverse(o=>{if(o.isSkinnedMesh&&o.material.name==='mechon')piel=o})
 piel.skeleton.update()
 poses[clave]=[Array.from(piel.skeleton.boneMatrices),Array.from(r.getObjectByName('casco').matrixWorld.elements)]
}
for(let i=0;i<80;i++)visor.avanza(1/60)
for(const [i,g] of [0,.45,-.65,0].entries()){
 cabeza.rotateY(g);registra('giro'+i);toma('Giro '+i, i%2?2.45:3.14,.42,cabeza,-.014)
 cabeza.rotateY(-g)
}
for(const [n,duracion] of [['andar',1.2],['agacharse',4.6]]){
 const fija=await gesto(n)
 for(let i=0;i<=24;i++){
  fija(i*duracion/24);registra(n+i)
  if([2,8,14,20].includes(i))toma(n+' '+i,i%4?2.82:1.88,.45,cabeza,-.014)
 }
}
document.body.append(w);return poses"
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "Personajes/$n/laminas/visor-coleta.jpg" "const nombre='$n';$codigo" 2400 1870 > "$d/coleta.log"
nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/lote.py -- herramientas/cruces_cs.py --persona "$n" | tee "$d/coleta.txt"
