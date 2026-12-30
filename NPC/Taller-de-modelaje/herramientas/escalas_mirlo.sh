#!/bin/bash
set -euo pipefail
salida=Personajes/$1/laminas/escalas
codigo=$(cat <<'FIN'
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
const {Vector3}=await import('three')
if(visor.estado().luz!=='Estudio')throw Error('Luz incorrecta');const escena=visor.actores()[0].raiz.parent
for(const a of visor.actores())a.raiz.visible=false
const modelo=(await new GLTFLoader().loadAsync('../Personajes/'+tipo+'/datos/control-cara.glb')).scene
escena.add(modelo)
modelo.updateMatrixWorld(true)
let alto=-Infinity,bajo=Infinity
modelo.traverse(o=>{
 if(!o.isMesh)return
 o.castShadow=o.receiveShadow=true
 const m=o.material
 if(m.map)m.map.anisotropy=8
 if(m.name==='mechon'){m.alphaTest=.23;m.transparent=false;m.depthWrite=true;m.emissiveIntensity=.025}
 if(m.name==='mechon'||m.name==='cabeza'){
   const v=new Vector3()
   for(let i=0;i<o.geometry.attributes.position.count;i++){
    o.getVertexPosition(i,v);o.localToWorld(v)
    alto=Math.max(alto,v.y)
    bajo=Math.min(bajo,v.y)
   }
 }
})
const centro=new Vector3(tipo==='giro'?.005:0,(alto+bajo)/2,tipo==='baja'?.100:.047)
const cam=visor.camara(),src=document.querySelector('#lienzo canvas')
const lienzo=document.createElement('canvas'),ctx=lienzo.getContext('2d')
lienzo.width=4320;lienzo.height=1660
lienzo.style.cssText='position:fixed;inset:0;z-index:9999'
ctx.fillStyle='#192027';ctx.fillRect(0,0,4320,1660)
for(const [i,angulo] of [0,.785,1.571,Math.PI].entries()){
 const x=i*1080
 for(const [tam,lado,dx,dy] of [[900,1080,0,0],[300,410,70,1150],[120,224,670,1243]]){
  const dist=2.1
  cam.fov=360/Math.PI*Math.atan((alto-bajo)*src.height/(2*tam*dist))
  cam.updateProjectionMatrix()
  cam.position.copy(centro).add(new Vector3(Math.sin(angulo)*dist,0,Math.cos(angulo)*dist))
  cam.lookAt(centro);cam.updateMatrixWorld(true);visor.pinta()
  ctx.drawImage(src,Math.floor((src.width-lado)/2),Math.floor((src.height-lado)/2),lado,lado,x+dx,dy,lado,lado)
 }
 ctx.fillStyle='white';ctx.font='27px sans-serif'
 ctx.fillText(['Frente','Tres cuartos','Perfil','Nuca'][i]+'   /   900 px',x+70,1124)
 ctx.fillText('300 px',x+70,1610);ctx.fillText('120 px',x+670,1510)
}
document.body.append(lienzo)
return {alto,bajo,tipo}
FIN
)
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/$salida.jpg" "const tipo='$1';$codigo" 4320 1660 |tee "$salida.log"
test -s "$salida.jpg"
