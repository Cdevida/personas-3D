// Comprobación independiente sobre los vértices indexados después de aplicar
// las deformaciones faciales y las cuatro influencias de la piel del GLB.
import {readFileSync} from 'node:fs'
import {Cuerpo,leeGlb,AGARRES} from './cuerpo.mjs'
import {reparto,carga} from './datos.mjs'
import {superficieFoto,posturaFoto} from './medir-foto.mjs'
import {forma,distancia,X,Z} from './agarres.mjs'
import {relativo,puntoEn,deformado,parche,recogerPelo} from './malla.mjs'
import {largo,menos,mas,punto,norma,qrota,qinv,qpor,qlog,lim,GRADO} from './mates.mjs'
const args=process.argv.slice(2)
const rapido=args.includes('corto')
const niveles=args.includes('todos')?[0,1,2]:[0]

const parte=args.find(s=>!['todos','corto','muestra'].includes(s))
const dt=1/60
let errores=0,series=0,total=0
// Cota conservadora de penetración. Incluye la altura máxima de los
// relieves del visor aun si una tecla o una lente no ocupa todo el paño.
const relieve={movil:.0009,libreta:.00035,radio:.0005,vaso:.0003,boli:.0001}
function profundidad(tipo,p,d){
 if(tipo==='boli'&&p[1]<-.065){
   const radio=.0004+.0046*(p[1]+.077)/.012
   return Math.min(p[1]+.077,radio-Math.hypot(p[0],p[2]))
 }
 return relieve[tipo]-d
}
function matrices(c,malla){
 const a=malla.inversas
 return c.w.map(({p,q},i)=>{
  const m=[],k=i*16
  for(let j=0;j<16;j+=4){
   const d=qrota(q,[a[k+j],a[k+j+1],a[k+j+2]])
   m.push(...(j===12?mas(p,d):d))
  }
  return m
 })
}
// Verificación independiente de la cara trasera. Intersecciones de aristas
// con el marco y coordenadas baricéntricas de las cuatro esquinas.
function separacion(c,radio){
 const {vertices,caras}=c.parche
 const puntos=vertices.map(v=>relativo(radio,deformado(v,c.w)))
 let altura=-Infinity
 for(let k=0;k<caras.length;k+=3){
  const tri=[puntos[caras[k]],puntos[caras[k+1]],puntos[caras[k+2]]]
  for(let i=0;i<3;i++){
   const a=tri[i],b=tri[(i+1)%3]
   if(Math.abs(a[0])<=.028&&Math.abs(a[1])<=.041)altura=Math.max(altura,a[2])
   for(const lado of [-1,1])for(const eje of [0,1]){
    const t=((eje?.041:.028)*lado-a[eje])/(b[eje]-a[eje])
    if(!(t>=0&&t<=1))continue
    const otro=1-eje
    if(Math.abs(a[otro]+(b[otro]-a[otro])*t)<=(otro?.041:.028))
      altura=Math.max(altura,a[2]+(b[2]-a[2])*t)
   }
  }
  const [a,b,d]=tri,u=menos(b,a),v=menos(d,a),det=u[0]*v[1]-u[1]*v[0]
  if(Math.abs(det)<1e-12)continue
  for(const x of [-.028,.028])for(const y of [-.041,.041]){
   const s=((x-a[0])*v[1]-(y-a[1])*v[0])/det,t=((y-a[1])*u[0]-(x-a[0])*u[1])/det
   if(s>=0&&t>=0&&s+t<=1)altura=Math.max(altura,a[2]+s*u[2]+t*v[2])
  }
 }
 return -.016-altura
}
function evaluar(c,malla,n,info,tiempo){
 const o=c.objetos,mat=matrices(c,malla),b=c.b
 const objetos=['movil','vaso','libreta','boli','radio'].filter(k=>o[k]).map(k=>{
  const r=o[k],tipo=k
  return {k,r,tipo,minimo:1,parte:'',dedos:{L:[1,1,1,1,1],R:[1,1,1,1,1]},camisa:1,labio:1,oreja:1}
 })
 for(const a of malla.partes){
  const cara=a.nombre.includes('_head'),lab=a.formas.find(x=>x[0]==='labio_bajo')?.[1]
  const formas=a.formas.filter(([k])=>c.cara[k]>.0001)
  for(const i of a.indices){
   const j=i*4,t=i*3,h=a.j[j]
   let x=a.p[t],y=a.p[t+1],z=a.p[t+2]
   if(a.nombre==='Pelo'&&n==='llamar_por_telefono')[x,y,z]=recogerPelo([x,y,z],c.medidas,1)
   for(const [k,d] of formas){
    x+=c.cara[k]*d[t];y+=c.cara[k]*d[t+1];z+=c.cara[k]*d[t+2]
   }
   let u=0,v=0,w=0
   for(let p=j;p<j+4;p++){
    const f=a.w[p]
    if(!f)continue
    const m=mat[a.j[p]]
    u+=f*(x*m[0]+y*m[3]+z*m[6]+m[9])
    v+=f*(x*m[1]+y*m[4]+z*m[7]+m[10])
    w+=f*(x*m[2]+y*m[5]+z*m[8]+m[11])
   }
   for(const obj of objetos){
    const {r,k,tipo}=obj
    if(Math.abs(u-r.p[0])>.15||Math.abs(v-r.p[1])>.15||Math.abs(w-r.p[2])>.15)continue
    const p=relativo(r,[u,v,w]),d=distancia(tipo,p)
    const margen=-profundidad(tipo,p,d)
    if(margen<obj.minimo){obj.minimo=margen;obj.parte=a.nombre+' '+c.d.huesos[h].nombre}
    
    if(k==='vaso'&&cara&&(lab?lab[t+1]<-.006:largo(menos([x,y,z],mas(c.medidas.origen,c.medidas.labio)))<.014))obj.labio=Math.min(obj.labio,Math.hypot(p[1]-.056,Math.hypot(p[0],p[2])-.036))
    if(k==='movil'&&cara&&x<-.07&&z<.055)obj.oreja=Math.min(obj.oreja,largo(menos(p,[0,.059,-.006])))
    for(const l of 'RL'){
     const indice=h-b[l+' Finger0']
     if(indice>=0&&indice<15){
      const dedo=Math.floor(indice/3)
      obj.dedos[l][dedo]=Math.min(obj.dedos[l][dedo],d)
     }
    }
   }
  }
 }
 const anota=(clave,v,dato='')=>{
  if(v>(info[clave]??-Infinity)){info[clave]=v;info.detalles[clave]=tiempo.toFixed(2)+' '+dato}
 }
 for(const obj of objetos){
  const {k,r,tipo}=obj
  anota('dentro',-obj.minimo*1000,k+' '+obj.parte)
  if(k==='radio'){
   obj.camisa=separacion(c,r)
   anota('tela',obj.camisa*1000)
   anota('hunde',-obj.camisa*1000)
  }
  if(!o.estable)continue
  for(const l of 'RL')if(AGARRES[n]?.[l]&&forma(n,l)===tipo){
   const [pulgar,...otros]=obj.dedos[l]
   anota('dedos',1000*Math.max(pulgar,otros.sort((a,b)=>a-b)[1]),k+' '+l+' '+obj.dedos[l].map(x=>(x*1000).toFixed(1)))
   const mano=c.w[b[l+' Hand']],ref=relativo(mano,r.p)
   info.contactos[l]=(info.contactos[l]||0)+1
   info.ancla[l]??=ref
   anota('resbala',largo(menos(ref,info.ancla[l]))*1000,k+' '+l)
  }
  if(k==='vaso'&&o.trago)anota('labio',1000*obj.labio)
  if(k==='movil'&&o.oreja)anota('oreja',1000*obj.oreja)
  if(k==='movil'&&o.ojos)anota('pantalla',Math.acos(lim(punto(qrota(r.q,Z),norma(menos(r.p,o.ojos))),-1,1))/GRADO)
  if(k==='boli'&&o.escribe){
   const punta=relativo(o.libreta,puntoEn(r,[0,-.077,0]))
   anota('papel',Math.hypot(Math.max(0,Math.abs(punta[0])-.065),Math.max(0,Math.abs(punta[1])-.086),punta[2]+.0091)*1000)
  }
 }
}
// Ángulos de las falanges ya resueltas en el esqueleto, incluida la base
// respecto del eje longitudinal de la palma. El pulgar se evalúa por oposición.
function comprobarPinza(c,n,info){
 if(n==='hacer_una_foto')return posturaFoto(c,info)
 const m=c.b['R Hand']
   for(let j=1;j<=4;j++){
     let eje=qrota(qpor(c.w[m].q,c.manoRef.R.base),Z)
     for(let k=0;k<3;k++){
       const actual=qrota(c.w[m+1+3*j+k].q,X)
       const angulo=Math.acos(lim(punto(eje,actual),-1,1))/GRADO
       info.minima=Math.min(info.minima??180,angulo)
       info.maxima=Math.max(info.maxima??0,angulo)
       eje=actual
     }
   }
}
const limites={centro:30,dentro:3,dedos:4,tela:5,hunde:1,resbala:2,labio:6,oreja:10,pantalla:20,papel:2,salto:20,giro:20}
for(const id of reparto.filter(id=>!parte||id.includes(parte))){
 const d=carga(id)
 const mallas=niveles.map(i=>{
  if(!i)return d.malla
  const f=readFileSync(new URL('../Personajes/'+id+'/'+id+'_LOD'+i+'.glb',import.meta.url))
  return leeGlb(f.buffer.slice(f.byteOffset,f.byteOffset+f.length)).malla
 })
 const altura=new Cuerpo(d).medidas.altura
 for(const [nivel,malla] of mallas.entries()){
 const superficie=parche(malla,altura)
 for(const n of [...Object.keys(AGARRES),'andar','correr','sentado']){
  const uso=!!AGARRES[n]
  if(process.env.ACCION&&!process.env.ACCION.split(",").some(a=>n.includes(a)))continue
  if(!uso&&id.includes('Carmen'))continue
  const foto=n==='hacer_una_foto'
  for(const calle of foto?[false,true]:[false]){
  const c=new Cuerpo(d,{semilla:n==='beber'?13+['Mateo','Lucia','Ramon','Carmen'].indexOf(id.split('_')[1]):13})
  c.parche=superficie
  const orden=uso?{modo:'quieto',gesto:{nombre:n,id:1,entero:true,bucle:true}}:n==='sentado'?{modo:n,asiento:{x:0,z:0,yaw:0,altura:.46}}:{modo:n,ruta:[{x:0,z:55}]}
  if(calle)orden.gesto={nombre:n,id:1}
  const info={detalles:{},ancla:{},contactos:{}}
  const sorbos=[]
  const fin=rapido?3.15:n==='beber'?46:uso?(d.clips[n]?.segundos??3.4):5
  let muestras=0,previo=null,anterior={},previoTrago=false
  for(let i=0;i<(fin+(uso?1.2:0))*60;i++){
   c.paso(dt,i<fin*60?orden:{modo:'quieto'})
   for(const nombre of ['movil','vaso','libreta','boli','radio']){
    const a=anterior[nombre],b=c.objetos[nombre]
    if(a&&b){
     const giro=largo(qlog(qpor(b.q,qinv(a.q))))/GRADO
     if(giro>(info.giro||0)){
      info.giro=giro
      info.detalles.giro=nombre+' '+(i*dt).toFixed(2)
     }
    }
   }
   anterior=c.objetos
   if(previo)for(const l of 'RL'){
    const k=c.b[l+' Hand']
    const ang=largo(qlog(qpor(c.q[k],qinv(previo[k]))))/GRADO
    info.salto=Math.max(info.salto??0,ang)
   }
   if(c.objetos.trago&&!previoTrago)sorbos.push(i*dt)
   previoTrago=c.objetos.trago
   previo=c.q
   if(c.objetos.estable&&(n==='hacer_una_foto'||n==='llamar_por_telefono'))comprobarPinza(c,n,info)
   const pulso=foto&&Math.abs(c.sujeta?.tiempo%5-2.5)<.51
   if(i>=fin*60||uso&&!c.objetos.estable||!pulso&&i%(rapido?36:12))continue
   if(foto)superficieFoto(c,malla,info,i*dt)
   muestras++
   evaluar(c,malla,n,info,i*dt)
  }
  series++
  total+=muestras
  {
   const falta=[]
   for(const l of 'RL')if(AGARRES[n]?.[l]&&info.contactos[l]!==muestras)falta.push('mano '+l)
   const contacto={beber:'labio',llamar_por_telefono:'oreja',hacer_una_foto:'pantalla',escribir_en_el_movil:'pantalla',tomar_nota:'papel'}[n]
   if(contacto&&!(contacto in info))falta.push(contacto)
   if((n==='radio'||id.startsWith('Policia'))&&!('tela' in info))falta.push('radio')
   const claves=Object.keys(limites).filter(k=>k in info)
   const mal=claves.filter(k=>!(info[k]<limites[k]))
   if(n==='beber'&&!rapido){
     const pausas=sorbos.slice(1).map((t,j)=>t-sorbos[j])
     info.intervaloMin=Math.min(...pausas)
     info.intervaloMax=Math.max(...pausas)
     claves.push('intervaloMin','intervaloMax')
     if(pausas.length<3||info.intervaloMin<6||info.intervaloMax>14||info.intervaloMax===info.intervaloMin)mal.push('sorbos')
   }
   if(n==='hacer_una_foto'){
     claves.push('flexion','lateral','lejos','cerca','baja','alta','cruces','canto','apoyo','disparo','dedo1','dedo2','dedo3','dedo4')
     if(!(info.flexion<25&&info.lateral<15))mal.push('muñeca')
     if(!(info.cerca>=350&&info.lejos<=400&&info.alta>=50&&info.baja<=100))mal.push('posición')
     if(info.cruces!==0)mal.push('cruces')
     if(!(info.canto>0&&info.apoyo<4&&info.disparo<4))mal.push('yemas')
     if(!(info.dedo1>30&&info.dedo2>info.dedo1&&info.dedo3>info.dedo2&&info.dedo4>info.dedo3))mal.push('flexión')
   }
   if(n==='llamar_por_telefono'){
     claves.push('minima','maxima')
     if(!(info.minima>=20&&info.maxima<=40))mal.push('flexión')
   }
   if(!muestras||falta.length||mal.length)errores++
   if(falta.length)console.error('Faltan medidas de',falta.join(', '))
   console.log(id.split('_')[1],n+(foto?(calle?'-Calle':'-Movimientos'):''),nivel,muestras,claves.map(k=>k+'='+info[k]?.toFixed(k==='dentro'&&foto?3:1)).join(' '),mal.length?'MAL '+mal.map(k=>k+' '+(info.detalles[k]??'')).join('; '):'')
  }
 }
}
}
}
if(!series)throw Error('Ninguna serie seleccionada')
console.log(total,'muestras,',series,'series,',errores,'series fuera de límite')
process.exitCode=errores?1:0
