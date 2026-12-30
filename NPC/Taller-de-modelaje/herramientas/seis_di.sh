#!/bin/bash
set -eu
mkdir -p Registro/geo-di
codigo=$(cat <<'FIN'
const fila=[]
for(const n of ['Mireya','Cosme','Dalia','Isidro','Dafne','Beltran']){
 const actual=()=>visor.actores()[0]
 if(actual()?.f.nombre!==n)[...document.querySelectorAll('#gente button')].find(o=>o.textContent.startsWith(n)).click()
 for(let i=0;i<320&&actual()?.f.nombre!==n;i++)await new Promise(r=>setTimeout(r,80))
 const a=actual()
 if(a.f.nombre!==n||a.v!=='LOD0')throw Error(n)
 visor.avanza(.01)
 fila.push(a)
}
const escena=fila[5].raiz.parent
for(const [i,a] of fila.entries()){
 escena.add(a.raiz)
 a.raiz.position.x=(i-2.5)*.721
 a.raiz.rotation.y=[.21,.14,.07,-.07,-.14,-.21][i]
 a.raiz.updateMatrixWorld(true)
}
escena.fog=null
const c=visor.camara()
c.fov=17
c.updateProjectionMatrix()
c.position.set(0,1.08,7.4)
c.lookAt(0,.94,0)
c.updateMatrixWorld(true)
visor.pinta()
const src=document.querySelector('#lienzo canvas'),sal=document.createElement('canvas')
sal.width=innerWidth;sal.height=innerHeight
const a=Math.min(src.width,src.height*sal.width/sal.height)
sal.getContext('2d').drawImage(src,(src.width-a)/2,0,a,src.height,(sal.width-a*sal.height/src.height)/2,0,a*sal.height/src.height,sal.height)
sal.style.cssText='position:fixed;inset:0;z-index:9999;background:#71747a'
document.body.append(sal)
return fila.map(a=>[a.f.nombre,a.v])
FIN
)
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs Registro/geo-di/geo.jpg "$codigo" 3300 1500
