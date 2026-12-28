import {despeja} from './transicion.mjs'
import {readFileSync,writeFileSync,renameSync} from 'node:fs'
import {abrir} from './ronda.mjs'
import {modelo,lim,slerp,mas,rot,inv,mul,ry} from './motor.mjs'
import {qentre,qlog,qexp} from '../../Cuerpo/mates.mjs'
import {carga,clips} from '../accion.mjs'
import {nombres,union,prepara} from './izquierda.mjs'
const referencia='Referencia/ronda-3.bin'
const {personas,bloque}=abrir(referencia)
carga(readFileSync(referencia))
const trozos=[]
let longitud=0
function guarda(b){trozos.push(b);longitud+=b.length}
for(const [id,tabla] of Object.entries(personas)){
 const d=modelo(id),serie=clips(id)
 // Las claves se calculan sobre la referencia en memoria. Nunca se reexporta el resto del esqueleto.
 const ordinario=prepara(d,serie)
 for(const [nombre,c] of Object.entries(tabla)){
  const original=bloque(c)
  c.inicio=longitud
  if(!nombres.includes(nombre)){guarda(original);continue}
  const {resolver,vertices,mide}=nombre=='disparar'?prepara(d,serie,true):ordinario
  const modeloBase=resolver(serie.apuntar,serie.apuntar.n-1)
  const inicial=modeloBase.ajusta()
  modeloBase.pose(inicial)
  const datos=serie[nombre],n=c.n,activos=[],claves=[],pesos=[]
  for(let i=0;i<n;i++){
   pesos[i]=union(nombre,i/(n-1))
   if(pesos[i])activos.push(i)
  }
  let anterior=inicial
  for(const i of activos){
   const r=resolver(datos,i)
   if(pesos[i]===1){
    if(!i||pesos[i-1]<1)anterior=r.aproxima(inicial,modeloBase.f[36].p)
    const m=r.control(anterior)
    if(m[0]<-1.25||Math.max(...m)>2.58||i%7==0){
     anterior=r.ajusta(anterior)
     for(let k=0;k<2;k++){
      const z=r.control(anterior)
      if(z[0]>-1.6&&Math.max(...z)<2.78)break
      anterior=r.ajusta(k===0&&z[0]<-2.5?r.aproxima(inicial,modeloBase.f[36].p):anterior)
     }
    }
   }
   claves[i]=anterior
  }
  // Filtrado simétrico dentro de cada intervalo de agarre.
  for(let paso=0;paso<2;paso++){
   const previas=claves.slice()
   for(const i of activos)if(pesos[i-1]==1&&pesos[i+1]==1){
    const x=previas[i].map((v,k)=>(previas[i-1][k]+2*v+previas[i+1][k])/4)
    const m=resolver(datos,i).control(x)
    if(m[0]>-1.84&&Math.max(...m)<3.05)claves[i]=x
   }
  }
  for(const i of activos)if(pesos[i]<1){
   const k=activos.filter(j=>pesos[j]===1).sort((a,b)=>Math.abs(a-i)-Math.abs(b-i))[0]
   claves[i]=claves[k]
  }
  const qLocal=(j,i)=>datos.q[j].subarray(4*i,4*i+4)
  const pistas=Array.from({length:17},()=>Buffer.alloc(n*8))
  const desplazamientos=[]
  let continuo=null
  let peor=0,max=0
  const inverso=nombre=="recargar"&&id.endsWith("Ramon")
  const orden=inverso?activos:activos.slice().sort((i,j)=>pesos[j]-pesos[i])
  for(const i of orden){
   const r=resolver(datos,i)
   if(pesos[i]==1){
    const m=r.control(claves[i])
    peor=Math.min(peor,m[0]);max=Math.max(max,...m)
   }
   const q=r.pose(claves[i])
   const transicion=pesos[i]<1
   const sentido=nombre.startsWith("guardar")||nombre=="recargar"&&i<n/2?-1:1
   let borde=i
   while(transicion&&pesos[borde]>0)borde-=sentido
   for(let j=35;j<=51;j++){
    let u=slerp(qLocal(j,i),q[j],pesos[i])
    if(transicion&&j==37){
     const a=qLocal(j,borde)
     u=mul(a,qexp(qlog(mul(inv(a),q[j])).map(x=>x*pesos[i])))
    }
    if(transicion&&j==35){
     const {f}=r
     const normal=rot(inv(f[34].q),[1,0,0])
     const eje=rot(u,[1,0,0]),v=mas(eje,normal,(nombre=="recargar"?(id.endsWith("Carmen")?.134:.104):id.endsWith("Lucia")?.054:.026)*Math.sin(Math.PI*pesos[i]))
     u=mul(qentre(eje,v),u)
    }
    q[j]=u
   }
   if(nombre=='disparar'){
    // Hueco para el índice de la mano derecha al entrar y salir del guardamonte.
    const delta=id.endsWith('Mateo')?.065*Math.max(0,1-Math.min(Math.abs(i-25),Math.abs(i-32))/2.7):id.endsWith('Lucia')?.034*Math.max(0,1-Math.abs(i-31)/2.6):0
    const libre=id.endsWith("Mateo")?Math.max(0,1-Math.min(Math.abs(i-25),Math.abs(i-32))/1.28):0
    const giro=mul(qexp([.034*libre,.022*libre,0]),ry(delta))
    q[37]=mul(mul(inv(r.f[36].q),mul(giro,r.f[36].q)),q[37])
   }
   if(transicion){
    continuo=desplazamientos[i]=despeja(d,vertices,mide,r.f,q,inverso?continuo:desplazamientos[i+sentido])
    if(nombre=="guardar_la_pistola"&&id.endsWith("Lucia")){
     // Retirar los nudillos antes de girar el arma hacia la funda.
     const separa=.104*Math.max(0,1-Math.abs(i-44)/2)
     q[36]=mul(mul(inv(r.f[35].q),mul(ry(separa),r.f[35].q)),q[36])
    }
   }else continuo=null
   for(let j=35;j<=51;j++){
    q[j].forEach((v,k)=>pistas[j-35].writeInt16LE(Math.round(lim(v,-1,1)*32767),i*8+2*k))
   }
  }
  console.log(id,nombre,peor.toFixed(2),max.toFixed(2))
  let a=n*12
  guarda(original.subarray(0,a))
  for(let j=0;j<52;j++){
   const fija=c.constantes.includes(j),b=a+8*(fija?1:n)
   if(j<35)guarda(original.subarray(a,b))
   else{
    const p=pistas[j-35]
    for(let i=0;i<n;i++)if(!pesos[i])original.copy(p,8*i,a+(fija?0:8*i),a+(fija?0:8*i)+8)
    guarda(p)
   }
   a=b
  }
  c.constantes=c.constantes.filter(j=>j<35)
 }
}
const cab=Buffer.from(JSON.stringify({longitud,personas})),prefijo=Buffer.from('ACC1    ')
prefijo.writeUInt32LE(cab.length,4)
const salida=process.argv[2]||'/tmp/accion-retoque.bin'
writeFileSync(salida+'.tmp',Buffer.concat([prefijo,cab,...trozos]))
renameSync(salida+'.tmp',salida)
