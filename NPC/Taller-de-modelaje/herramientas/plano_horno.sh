#!/bin/bash
set -eu
codigo=$(cat <<'FIN'
const T=await import('three')
const escena=visor.actores()[0].raiz.parent
for(const a of visor.actores())a.raiz.visible=false
const carga=new T.TextureLoader()
const map=await carga.loadAsync(base+'atlas/prueba.png')
map.colorSpace=T.SRGBColorSpace
const normalMap=await carga.loadAsync(base+'atlas/prueba-normal.png')
const mat=new T.MeshStandardMaterial({map,normalMap,normalScale:new T.Vector2(.48,.48),alphaTest:.32,alphaToCoverage:true,side:T.DoubleSide,roughness:.72})
const plano=new T.Mesh(new T.PlaneGeometry(.038,.209),mat)
escena.add(plano);plano.position.set(0,1.53,0)
const foto=new Image();foto.crossOrigin='anonymous';foto.src=base+'Rosalia/original/05-pelo.png';await foto.decode()
const cam=visor.camara(),src=document.querySelector('#lienzo canvas')
cam.fov=360/Math.PI*Math.atan(.209*src.height/600)
cam.position.set(0,1.53,1);cam.lookAt(plano.position);cam.updateProjectionMatrix();cam.updateMatrixWorld(true);visor.pinta()
const hoja=document.createElement('canvas'),ctx=hoja.getContext('2d')
hoja.width=1800;hoja.height=1200
hoja.style.cssText='position:fixed;inset:0;width:1800px;height:1200px;z-index:9999'
ctx.fillStyle='#192027';ctx.fillRect(0,0,800,446)

ctx.drawImage(foto,139,145,307,340,36,26,307,340)
ctx.drawImage(src,src.width/2-100,src.height/2-170,200,340,368,26,200,340)
cam.fov=360/Math.PI*Math.atan(.209*src.height/2100);cam.updateProjectionMatrix();visor.pinta();ctx.drawImage(src,src.width/2-85,src.height/2-170,170,340,596,26,170,340)
ctx.fillStyle='white';ctx.font='19px sans-serif'
ctx.fillText('Rosalía  ·  Foto 05',36,408);ctx.fillText('Plano  ·  300 px',391,408);ctx.fillText('Detalle',646,408)
document.body.append(hoja)
FIN
)
bash herramientas/gpu.sh nice -n 10 python3 herramientas/visor_horno.py Plano.jpg "$codigo" 1800 1200
nice -n 10 python3 -c "from PIL import Image; Image.open('Registro/pelo-horneado/Plano.jpg').crop((0,0,800,446)).save('Registro/pelo-horneado/Mechon.jpg',quality=98)"
