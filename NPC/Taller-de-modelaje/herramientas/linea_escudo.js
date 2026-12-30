// Ensayo en el visor. El reloj de la prueba avanza exactamente un paso por imagen.
await visor.entraLinea()
const l=visor.linea(),lista=l.actores.map(x=>x.f.nombre)
if(!['Maialen','Asier','Genaro'].every(n=>lista.includes(n))||lista.some((n,i)=>lista[i-1]===n))throw Error(lista)
const paso=l.cuadro
l.cuadro=()=>{}
const lienzo=document.querySelector('#lienzo canvas')
const pared=caja_(2),resumen={lista},serie=[]
let indice=0
const V=l.actores[0].raiz.position.clone(),sit=o=>o.getWorldPosition(V.clone())
const datos=l.actores.slice(0,6).map(a=>{
 const esc=a.raiz.getObjectByName('escudo')
 let inferior=Infinity,superior=-Infinity
 esc.traverse(o=>{if(o.isMesh){const caja=o.geometry.boundingBox;inferior=Math.min(inferior,caja.min.y);superior=Math.max(superior,caja.max.y)}})
 return {a,esc,inferior,superior}
})
const maximos=datos.map(()=>[10,10,10,10,0])
const salida=document.createElement('canvas')
salida.width=1280;salida.height=720
const ctx=salida.getContext('2d',{alpha:false})
const imagenes=[0,214,238,258,278,515,569,612]
const cuenta=1307
const trozos=[]
let error
const video=pelicula?new VideoEncoder({output:c=>{
 const d=new Uint8Array(c.byteLength)
 c.copyTo(d);trozos.push([c.type,c.timestamp,d])
},error:e=>error=e}):null
if(video)video.configure({codec:'vp8',width:1280,height:720,framerate:60,bitrate:5200000,latencyMode:'quality'})
const t0=performance.now()
for(;indice<cuenta;indice++){
 l.avanza(indice?1/60:0)
 const fase=document.querySelector('#linea h2').textContent
 if(!(fase in resumen))resumen[fase]=indice
 const muestra=imagenes.includes(indice)
 if(muestra||video)l.dibuja()
 const fila=[]
 for(const [j,{a,esc,inferior,superior}] of datos.entries()){
  a.raiz.updateMatrixWorld(true)
  const b=a.uip.huesos,asa=sit(esc),mano=b[36].localToWorld(V.clone().fromArray(a.uip.d.asa.c))
  const barbilla=sit(b[5]).y+a.barbilla-a.uip.d.r[5].p[1],rodilla=Math.min(sit(b[7]).y,sit(b[30]).y)
  const min=asa.y+inferior,max=asa.y+superior,dist=asa.distanceTo(mano)
  fila.push([min,max,barbilla,rodilla,dist].map(x=>Math.round(x*1000)))
  const m=maximos[j]
  m[0]=Math.min(m[0],min)
  if(fase==='Avance'||indice>=273&&indice<=285){
   m[1]=Math.min(m[1],max-barbilla);m[2]=Math.min(m[2],rodilla-min);m[4]=Math.max(m[4],dist)
  }
  if(indice===236)m[3]=dist
 }
 serie.push(fila)
 if(!muestra&&!video)continue
 const alto=lienzo.width*9/16
 ctx.drawImage(lienzo,0,(lienzo.height-alto)/2,lienzo.width,alto,0,0,1280,720)
 if(muestra){
  const c=document.createElement('canvas'),d=document.createElement('div')
  c.width=960;c.height=460
  c.getContext('2d').drawImage(salida,0,52,1280,616,0,0,960,460)
  d.append(c,fase+' · '+(indice/60).toFixed(2)+' s');pared.append(d)
 }
 if(video){
  const f=new VideoFrame(salida,{timestamp:Math.round(indice*1e6/60)})
  video.encode(f,{keyFrame:indice%60===0});f.close()
  if(video.encodeQueueSize>9)await new Promise(r=>video.ondequeue=r)
  if(error)throw error
 }
}
if(video){await video.flush();video.close();if(trozos.length!==cuenta)throw Error('Faltan imágenes '+trozos.length)}
document.body.append(pared)
window.serieEscudo=serie
window.trozosEscudo=trozos
return {resumen,cuenta,medidasMM:maximos.map(f=>f.map(x=>Math.round(1000*x))),segundos:(performance.now()-t0)/1000}
