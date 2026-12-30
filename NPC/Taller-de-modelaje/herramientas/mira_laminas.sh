#!/bin/bash
set -eu
n=$1
salida=Registro/pelo-mixto/$n-$2
anterior=$(echo Personajes/"$n"/modelo/*_LOD0.glb)
altura=1.647
if [[ $n == Yeray ]];then altura=1.675; fi
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/$salida.jpg" "
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
const {Vector3,AnimationMixer}=await import('three')
const escena=visor.actores()[0].raiz.parent
for(const a of visor.actores())a.raiz.visible=false
const w=caja_(5),cam=visor.camara(),centro=new Vector3(0,$altura,.05)
for(const ruta of ['../$anterior','../Personajes/$n/datos/mixto-${3:-LOD0}.glb']){
 const g=await new GLTFLoader().loadAsync(ruta),modelo=g.scene
 escena.add(modelo)
 const mezcla=new AnimationMixer(modelo)
 mezcla.clipAction(g.animations.find(a=>a.name==='reposo')).play();mezcla.update(0)
 modelo.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;const m=o.material;for(const k of ['map','normalMap'])if(m[k])m[k].anisotropy=8;if(m.alphaTest>0)m.alphaToCoverage=true}})
 for(const [angulo,alto] of [[0,0],[.78,0],[1.571,0],[Math.PI,0],[0,1.56]]){
  visor.mira(centro,.36)
  cam.position.copy(centro).add(new Vector3().setFromSphericalCoords(.73,Math.PI/2-alto,angulo));cam.lookAt(centro)
  visor.pinta();marco(w,'')
 }
 escena.remove(modelo)
}
document.body.append(w)
" 3008 1202 |tee "$salida.log"
