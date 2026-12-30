#!/bin/bash
set -euo pipefail
salida=Registro/melena-miriam/$1
codigo=$(cat <<'FIN'
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
const {Vector3}=await import('three')
const escena=visor.actores()[0].raiz.parent
for(const a of visor.actores())a.raiz.visible=false
const w=caja_(4),cam=visor.camara()
const modelo=(await new GLTFLoader().loadAsync('../Personajes/Miriam/datos/lisa-'+tipo+'.glb')).scene
escena.add(modelo)
modelo.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;const m=o.material;if(m.map)m.map.anisotropy=8;if(m.alphaTest>0)m.alphaToCoverage=true}})
for(const angulo of [0,.78,1.571,Math.PI]){
 const p=new Vector3(0,1.504,.050)
 cam.position.copy(p).add(new Vector3(Math.sin(angulo)*1.55,0,Math.cos(angulo)*1.55))
 cam.fov=360/Math.PI*Math.atan(.318/3.1)
 cam.updateProjectionMatrix();cam.lookAt(p);visor.pinta();marco(w,'')
}
document.body.append(w)
FIN
)
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/$salida.jpg" "const tipo='${2:-cara}';$codigo" 2406 705 |tee "$salida.log"
