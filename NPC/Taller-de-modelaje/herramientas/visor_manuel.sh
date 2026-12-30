#!/bin/bash
set -eu
d=Personajes/Manuel/datos
oz=$(nice -n 10 python3 -c "import numpy as np;print(float(np.load('$d/anatomia.npz')['oz']))")
codigo=$(cat <<'FIN'
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
const {Vector3}=await import('three')
if(visor.estado().luz!=='Estudio')throw Error('Falta luz de Estudio')
const escena=visor.actores()[0].raiz.parent
for(const a of visor.actores())a.raiz.visible=false
const w=caja_(1)
w.style.display='block'
const lienzo=document.createElement('canvas')
lienzo.width=ancho
lienzo.height=alto
w.append(lienzo)
const ctx=lienzo.getContext('2d')
for(const [nombre,vistas] of lista){
 const modelo=(await new GLTFLoader().loadAsync('../Personajes/Manuel/datos/control-'+nombre+'.glb')).scene
 escena.add(modelo)
 modelo.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true})
 for(const [h,y,g,tam,x,fila] of vistas){
  modelo.rotation.y=g
  modelo.updateMatrixWorld(true)
  visor.mira(new Vector3(.075*Math.sin(g),oz-y,.075*Math.cos(g)),h)
  visor.pinta()
  const src=document.querySelector('#lienzo canvas')
  const lado=src.height
  ctx.drawImage(src,(src.width-lado)/2,0,lado,lado,x,fila,tam,tam)
 }
 escena.remove(modelo)
}
document.body.append(w)
FIN
)
captura(){
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/Personajes/Manuel/$1.jpg" "const oz=$oz,ancho=$2,alto=$3,lista=$4;$codigo" "$2" "$3"
}
if [[ ${2:-} != continuar ]];then captura laminas/visor-cara 2406 600 "[['cara',[[.36,.018,0,600,0,0],[.36,.018,-.78,600,602,0],[.39,.018,-Math.PI/2,600,1204,0]]],['risa',[[.29,.033,0,600,1806,0]]]]";fi
captura datos/visor-cuerpo 800 800 "[['cara',[[1.94,oz-.89,0,800,0,0]]]]"
if [[ ${1:-} == escalas ]];then
 captura laminas/visor-escalas 1324 900 "[['cara',[[.30,.005,0,900,0,0],[.30,.005,0,300,902,0],[.30,.005,0,120,1204,0],[.39,.008,Math.PI,300,902,302],[.39,.008,Math.PI,120,1204,302]]],['risa',[[.30,.013,0,300,902,604],[.30,.013,0,120,1204,604]]]]"
fi
