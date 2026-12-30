#!/bin/bash
set -euo pipefail
n=$1
salida=Registro/pelo-mixto/$n-$2
codigo=$(cat <<'FIN'
const espera=ms=>new Promise(r=>setTimeout(r,ms))
if(visor.actores()[0]?.f.nombre!==nombre)[...document.querySelectorAll('#gente button')].find(o=>o.textContent.startsWith(nombre)).click()
for(let i=0;i<180&&visor.actores()[0]?.f.nombre!==nombre;i++)await espera(80)
const a=visor.actores()[0],r=a.raiz,w=caja_(3),cam=visor.camara()
if(a.f.nombre!==nombre||a.v!=='LOD0')throw Error('Selección incorrecta')
let cabeza
r.traverse(o=>{if(o.isBone&&/Head$/.test(o.name))cabeza=o})
const luz=n=>[...document.querySelectorAll('#luces button')].find(o=>o.textContent===n).click()
function toma(t,angulo,alto,inclinacion){
 r.updateMatrixWorld(true)
 const p=cabeza.getWorldPosition(r.position.clone())
 p.y+=.045
 cam.position.set(Math.sin(angulo),inclinacion,Math.cos(angulo)).normalize().multiplyScalar(alto/2/Math.tan(cam.fov*Math.PI/360)).add(p)
 cam.lookAt(p);cam.updateMatrixWorld(true);visor.pinta();marco(w,t)
}
const gesto=async n=>{await visor.gesticula(visor.biblio().find(o=>o.n===n));if(a.biblio.clip.name!==n)throw Error(n)}
await gesto('andar')
const lienzo=document.querySelector('#lienzo canvas')
const tiempos=[]
for(let j=0;j<=210;j++){
 const t=await new Promise(ok=>requestAnimationFrame(ok))
 if(j>=30)tiempos.push(t)
}
for(const [n,t] of [['andar',.43],['agacharse',4.97],['reir',1.42]]){
 if(n==='reir'){
  ;[...document.querySelectorAll('#s-gesto button')].find(o=>o.textContent==='Reír').click()
  for(let i=0;i<85;i++)visor.avanza(1/60)
 }else{
  if(n!=='andar')await gesto(n)
  const b=a.biblio.accion
  for(const x of [...a.mez._actions])if(x!==b)x.stop()
  b.stopFading().setEffectiveWeight(1);b.time=t;b.paused=true;a.espera=0;visor.avanza(1/60)
 }
 for(const [l,g] of [['Estudio',.15],['Calle',1.20],['Noche',-1.08]]){
  luz(l);toma(n+' · '+l,g,n==='reir'?.39:.49,n==='agacharse'?.42:.08)
 }
}
document.body.append(w)
return {nombre,ancho:lienzo.width,alto:lienzo.height,imagenes:180,ips:180000/(tiempos.at(-1)-tiempos[0])}
FIN
)
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/$salida.jpg" "const nombre='$n';$codigo" 1804 1860 |tee "$salida.log"
test -s "$salida.jpg"
