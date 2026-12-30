#!/bin/bash
set -euo pipefail
n=$1
salida=Registro/ajuste-pelo/$n-$2
nivel=${3:-LOD0}
modelo=$(echo Personajes/"$n"/modelo/*_"$nivel".glb)
if [[ $2 != antes && $2 != final ]];then modelo=Personajes/$n/datos/ajuste-$nivel.glb;fi
codigo=$(cat <<'FIN'
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
const {Vector3,AnimationMixer}=await import('three')
const escena=visor.actores()[0].raiz.parent
for(const a of visor.actores())a.raiz.visible=false
const g=await new GLTFLoader().loadAsync(ruta),modelo=g.scene
escena.add(modelo)
const mezcla=new AnimationMixer(modelo)
mezcla.clipAction(g.animations.find(a=>a.name==='reposo')).play();mezcla.update(0)
modelo.updateMatrixWorld(true)
let alto=-Infinity,bajo=Infinity,material
modelo.traverse(o=>{
 if(!o.isMesh)return
 o.castShadow=o.receiveShadow=true
 const m=o.material
 for(const k of ['map','normalMap'])if(m[k])m[k].anisotropy=8
 if(m.alphaTest>0)m.alphaToCoverage=true
 if(m.name==='mechon')material=m
 if(['mechon','brillo','cabeza'].includes(m.name)){
  const p=new Vector3()
  for(let i=0;i<o.geometry.attributes.position.count;i++){
   o.getVertexPosition(i,p);o.localToWorld(p)
   alto=Math.max(alto,p.y)
   if(m.name==='cabeza'&&p.z>.132)bajo=Math.min(bajo,p.y)
  }
 }
})
const centro=new Vector3(0,(alto+bajo)/2,.049)
const cam=visor.camara(),src=document.querySelector('#lienzo canvas')
const lienzo=document.createElement('canvas'),ctx=lienzo.getContext('2d')
lienzo.width=4320;lienzo.height=2880
lienzo.style.cssText='position:fixed;inset:0;z-index:9999'
ctx.fillStyle='#192027';ctx.fillRect(0,0,4320,2880)
const luces=['Estudio','Calle','Noche']
for(const [j,luz] of luces.entries()){
 ;[...document.querySelectorAll('#luces button')].find(o=>o.textContent===luz).click()
 for(const [i,angulo] of [0,.785,Math.PI].entries()){
  const x=i*1440,y=j*960
  for(const [tam,lado,dx,dy] of [[900,960,0,0],[300,360,1000,90],[120,180,1090,585]]){
   const dist=3
   cam.fov=360/Math.PI*Math.atan((alto-bajo)*src.height/(2*tam*dist))
   cam.far=80;cam.updateProjectionMatrix()
   cam.position.copy(centro).add(new Vector3(Math.sin(angulo)*dist,0,Math.cos(angulo)*dist))
   cam.lookAt(centro);cam.updateMatrixWorld(true);visor.pinta()
   ctx.drawImage(src,Math.floor((src.width-lado)/2),Math.floor((src.height-lado)/2),lado,lado,x+dx,y+dy,lado,lado)
  }
  ctx.fillStyle='white';ctx.font='24px sans-serif'
  ctx.fillText(luz+' · '+['Frente','Tres cuartos','Nuca'][i],x+1000,y+54)
  ctx.fillText('300 px',x+1000,y+489);ctx.fillText('120 px',x+1090,y+803)
 }
}
document.body.append(lienzo)
return {alto,bajo,corte:material.alphaTest}
FIN
)
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/$salida.jpg" "const ruta='../$modelo';$codigo" 4320 2880 |tee "$salida.log"
test -s "$salida.jpg"
