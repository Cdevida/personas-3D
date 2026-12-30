// Ejecutar en el visor real sin alterar sus pistas.
await visor.entraLinea()
const l=visor.linea(),c=document.querySelector('#lienzo canvas'),w=caja_(2)
const lista=l.actores.map(x=>x.f.nombre)
if(lista.join()!=='Asier,Maialen,Fabian,Almudena,Genaro,Asier,Alvaro')throw Error(lista)
const v=l.actores[0].raiz.position.clone(),sit=o=>o.getWorldPosition(v.clone())
const datos=l.actores.slice(0,6).map(a=>{
 const esc=a.raiz.getObjectByName('escudo'),suelas=[]
 a.raiz.traverse(o=>{if(o.isSkinnedMesh&&o.material.name.startsWith('suela'))suelas.push(o)})
 if(!suelas.length)throw Error('Falta suela')
 const puntos=[]
 esc.traverse(o=>{if(o.isMesh&&o.material.name.startsWith('canto')){
  const p=o.geometry.attributes.position
  for(let i=0;i<p.count;i++)puntos.push(v.clone().fromBufferAttribute(p,i))
 }})
 if(!puntos.length)throw Error('Falta canto')
 return {a,esc,suelas,puntos}
})
const valores=datos.map(({a})=>({nombre:a.f.nombre,altura:a.raiz.userData.coronilla,apoyo:999,suelo:999,vuelo:-999,barbilla:999,rodilla:999,asa:0,recorrido:0}))
const pies=datos.map(()=>[[],[]])
const mm=x=>Math.round(x*1000)
for(let i=0;i<680;i++){
 l.avanza(i?1/60:0)
 const fase=document.querySelector('#linea h2').textContent
 if([10,275,551,591].includes(i)){
  for(const angulo of ['Frente','Lado','Detrás']){
   l.vista(angulo);l.dibuja()
   const t=document.createElement('canvas'),b=document.createElement('div')
   t.width=1170;t.height=520
   const contexto=t.getContext('2d'),ancho=angulo==='Lado'?730:t.width,alto=c.width*t.height/ancho
   contexto.fillStyle='#192129';contexto.fillRect(0,0,t.width,t.height)
   contexto.drawImage(c,0,(c.height-alto)/2,c.width,alto,(t.width-ancho)/2,0,ancho,t.height)
   b.append(t,fase+' · '+angulo+' · '+(i/60).toFixed(2)+' s');w.append(b)
  }
 }
 if(i!==10&&fase!=='Avance')continue
 for(const [j,{a,esc,suelas,puntos}] of datos.entries()){
  const m=valores[j],h=a.uip.huesos
  a.raiz.updateMatrixWorld(true)
  let min=Infinity,max=-Infinity
  for(const p of puntos){const y=esc.localToWorld(v.copy(p)).y;min=Math.min(min,y);max=Math.max(max,y)}
  if(i===10){m.apoyo=mm(min);continue}
  m.recorrido=Math.max(m.recorrido,mm(a.raiz.position.z))
  const barbilla=sit(h[5]).y+a.barbilla-a.uip.d.r[5].p[1]
  m.barbilla=Math.min(m.barbilla,mm(max-barbilla))
  m.rodilla=Math.min(m.rodilla,mm(Math.min(sit(h[7]).y,sit(h[30]).y)-min))
  m.asa=Math.max(m.asa,mm(sit(esc).distanceTo(h[36].localToWorld(v.fromArray(a.uip.d.asa.c)))))
  for(const [k,hueso] of [8,31].entries()){
   const p=sit(h[hueso]);pies[j][k].push([p.y,p.z])
  }
  let y=Infinity
  for(const o of suelas){
   const p=o.geometry.attributes.position
   for(let k=0;k<p.count;k++){v.fromBufferAttribute(p,k);o.applyBoneTransform(k,v);y=Math.min(y,o.localToWorld(v).y)}
  }
  m.suelo=Math.min(m.suelo,mm(y));m.vuelo=Math.max(m.vuelo,mm(y))
 }
}
for(const [j,m] of valores.entries()){
 m.pies=pies[j].map(serie=>{
  const alturas=serie.map(p=>p[0]),base=Math.min(...alturas)
  let apoyo,deriva=0,vuelos=0,fijo,derivaFirme=0
  for(const [y,z] of serie){
   if(y>base+.0001)fijo=undefined
   else {fijo??=z;derivaFirme=Math.max(derivaFirme,Math.abs(z-fijo))}
   if(y>base+.005){apoyo=undefined;continue}
   if(apoyo===undefined){apoyo=z;vuelos++}
   deriva=Math.max(deriva,Math.abs(z-apoyo))
  }
  return {elevacion:mm(Math.max(...alturas)-base),deriva:mm(deriva),derivaFirme:mm(derivaFirme),pasos:vuelos-1}
 })
}
document.body.append(w);return {lista,valores}
