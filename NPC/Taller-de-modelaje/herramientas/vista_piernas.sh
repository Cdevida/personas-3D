#!/bin/bash
set -eu
n=$1
destino=Registro/antes-de-las-piernas
mkdir -p "$destino"
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$destino/$n-$2.jpg" "
const nombre='$n',pulsa=(s,t)=>[...document.querySelectorAll(s+' button')].find(x=>x.textContent.startsWith(t)).click()
if(visor.actores()[0]?.f.nombre!==nombre)pulsa('#gente',nombre)
for(let i=0;i<330&&visor.actores()[0]?.f.nombre!==nombre;i++)await new Promise(r=>setTimeout(r,80))
const a=visor.actores()[0],w=caja_(3),cam=visor.camara()
if(a.f.nombre!==nombre||a.v!=='LOD0') throw Error(nombre)
if(a.raiz.getObjectByName('escudo'))pulsa('#s-equipo','Escudo')
visor.avanza(.01)
a.raiz.updateMatrixWorld(true)
const p=a.pelvis.getWorldPosition(a.raiz.position.clone())
p.y*=.54
for(const luz of ['Estudio','Calle']){
 pulsa('#luces',luz)
 for(const g of [0,.83,Math.PI]){
 cam.position.set(Math.sin(g),0,Math.cos(g)).multiplyScalar(3).add(p)
 cam.lookAt(p);cam.updateMatrixWorld(true);visor.pinta();marco(w,nombre+' · '+luz+' · 3 m')
 }}
 document.body.append(w);return a.f.nombre" 1800 1250
