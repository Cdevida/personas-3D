#!/bin/bash
set -eu
n=$1
ruta=$(echo Personajes/"$n"/modelo/*_LOD0.glb)
salida=Registro/pelo-uip/$n-$2
codigo=$(cat <<'FIN'
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
const {Vector3,AnimationMixer}=await import('three')
const {montaEquipo}=await import('./equipo.js')
const escena=visor.actores()[0].raiz.parent
for(const a of visor.actores())a.raiz.visible=false
const g=await new GLTFLoader().loadAsync(ruta),modelo=g.scene
escena.add(modelo)
const mezcla=new AnimationMixer(modelo)
mezcla.clipAction(g.animations.find(a=>a.name==='reposo')).play();mezcla.update(0)
const eq=montaEquipo(modelo,'control')
eq.estado.casco=false;eq.aplica()
modelo.updateMatrixWorld(true)
let alto=-Infinity,bajo=Infinity
modelo.traverse(o=>{
 if(!o.isMesh)return
 o.castShadow=o.receiveShadow=true
 const m=o.material
 if(m.map)m.map.anisotropy=8
 if(m.alphaTest>0)m.alphaToCoverage=true
 if(['mechon','mechon_f','brillo','cabeza'].includes(m.name)){
 const p=new Vector3()
 for(let i=0;i<o.geometry.attributes.position.count;i++){
 o.getVertexPosition(i,p);o.localToWorld(p)
 alto=Math.max(alto,p.y)
 if(m.name==='cabeza'&&p.z>.12)bajo=Math.min(bajo,p.y)
 }
 }
})
const centro=new Vector3(0,(alto+bajo)/2,.055)
const cam=visor.camara(),src=document.querySelector('#lienzo canvas')
const lienzo=document.createElement('canvas'),ctx=lienzo.getContext('2d')
lienzo.width=3240;lienzo.height=1760
lienzo.style.cssText='position:fixed;inset:0;z-index:9999'
ctx.fillStyle='#192027';ctx.fillRect(0,0,3240,1760)
for(const [tam,lado,y] of [[900,1080,0],[120,180,1080],[280,500,1260]]){
 eq.estado.casco=tam===280;eq.aplica()
 for(const [i,angulo] of [0,.785,Math.PI].entries()){
 const dist=3
 cam.fov=360/Math.PI*Math.atan((alto-bajo)*src.height/(2*tam*dist))
 cam.far=80;cam.updateProjectionMatrix()
 cam.position.copy(centro).add(new Vector3(Math.sin(angulo)*dist,0,Math.cos(angulo)*dist))
 cam.lookAt(centro);cam.updateMatrixWorld(true);visor.pinta()
 ctx.drawImage(src,Math.floor((src.width-lado)/2),Math.floor((src.height-lado)/2),lado,lado,i*1080+540-lado/2,y,lado,lado)
 }
}
document.body.append(lienzo)
return {alto,bajo}
FIN
)
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/$salida.jpg" "const ruta='../$ruta';$codigo" 3240 1760
