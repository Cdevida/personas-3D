// Mide todos los gestos ya adaptados y apunta los fallos gordos.  node revisa.mjs <cuerpo.glb> <m|h> <parte> <partes> <salida.json> [gesto…]
import {readFile,writeFile} from 'node:fs/promises';import {fileURLToPath} from 'node:url';import {adapta,cuerpo} from '../adapta.js';import {mundo,giroHombro,FORMA,mangos,pesoMango,radiosCalle} from '../retoques.js'
const V=fileURLToPath(new URL('../',import.meta.url)),BI=V+'../../Biblioteca/',B=await import(BI+'Juego/sistema.mjs'),j=async n=>JSON.parse(await readFile(n))
const [glb,sexo,parte,partes,sale,...solo]=process.argv.slice(2),ind=await j(BI+'indice.json'),T=Array.isArray(ind)?ind:Object.values(ind.movimientos)
const s=B.crearSistema(ind,{personas:{}},async n=>Buffer.from((await readFile(BI+'Juego/Paquetes/'+n+'.js','utf8')).split('"')[3],'base64'));await s.listo
const C=(await j(V+'reposo-hm08.json'))[sexo],f=await readFile(glb),R=180/Math.PI;let d
// El visor omite el realce si el GLB ya trae los hombros recolocados.
const gltf=JSON.parse(f.toString('utf8',20,20+f.readUInt32LE(12)))
const percha=gltf.scenes[gltf.scene??0]?.extras?.percha?0:1
const L=[...T,{...T.find(v=>v.nombre==='radio'),nombre:'sacar_la_radio'}].filter(v=>solo.length?solo.includes(v.nombre):!v.pareja?.length||v.grupo==='Golpear').filter((_,i)=>solo.length||i%partes==parte)
const resta=(a,b)=>a.map((x,i)=>x-b[i]),pto=(a,b)=>a.reduce((t,x,i)=>t+x*b[i],0),largo=a=>Math.hypot(...a),ang=(a,b)=>2*Math.acos(Math.min(1,Math.abs(a.reduce((t,x,i)=>t+x*b[i],0))))*R
const mul=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]],inv=q=>[-q[0],-q[1],-q[2],q[3]],gira=(q,v)=>{const c=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],t=c(q,v).map(x=>2*x),e=c(q,t);return v.map((x,k)=>x+q[3]*t[k]+e[k])}
// Misma variante de charla en las dos pasadas.
const catalogo=new Set(await j(V+'../Registro/gestos/catalogo.json'))
const interp=(a,b,t)=>a.map((v,k)=>v+(b[k]-v)*t)
function distancia(p,a,b){
  const v=resta(b,a),t=Math.max(0,Math.min(1,pto(resta(p,a),v)/pto(v,v)))
  return largo(resta(p,interp(a,b,t)))
}
// Guarda los fotogramas que se van a volver a dibujar, sin recalcular el gesto en Chromium.
const carpeta=process.env.FOTOGRAMAS
const vistas=carpeta?new Map((await j(process.env.TANDAS||V+'../Registro/gestos/tandas-antes.json')).flatMap(a=>a.lista.map(x=>[x.n,x.t]))):null
// Piel respecto a las superficies reales de agarre, con los pesos del GLB.
function contactos(d,w,x,m,i,pon){
  const n=m.nombre,t=i/60
  for(const [k,o] of x.objetos.entries()){
    if(!o.ve[i])continue
    const a=Array.from(o.p.slice(i*3,i*3+3)),q=Array.from(o.q.slice(i*4,i*4+4))
    const local=p=>gira(inv(q),resta(p,a))
    const calle=radiosCalle[o.nombre]&&n.startsWith(o.nombre+'_calle_')&&o.hueso===13
    const apoyo=o.nombre==='bate'?-.103:o.nombre==='barra_hierro'?.162:null
    const ficha=calle?[1,radiosCalle[o.nombre],[0,0,0],apoyo?[0,apoyo,0]:null]:mangos[n]?.[o.nombre]
    if(ficha&&i%6===0){
      const [eje,mm,der,izq]=ficha
      for(const [lado,ancla] of [der??m.objetos[k]?.der,izq??m.objetos[k]?.izq].entries()){
        if(!ancla||pesoMango(n,i/(x.n-1),23*lado)<.999)continue
        const h=13+23*lado,s=lado?'I':'D'
        const hueco=Array(6).fill(Infinity)
        for(let j=h;j<=h+15;j++)for(const fila of d.pielRadio[j]??[]){
          const p=[0,0,0]
          for(const [b,peso,u] of fila)gira(w[b].q,u).forEach((a,k)=>p[k]+=(a+w[b].p[k])*peso)
          const r=resta(local(p),ancla)
          const radio=1000*Math.hypot(r[(eje+1)%3],r[(eje+2)%3])-mm
          const axial=1000*Math.abs(r[eje])-60
          const distancia=Math.min(0,Math.max(radio,axial))+Math.hypot(Math.max(0,radio),Math.max(0,axial))
          const dedo=Math.ceil((j-h)/3)
          hueco[dedo]=Math.min(hueco[dedo],distancia)
          pon('penetra'+s,-distancia,i)
        }
        hueco.forEach((v,k)=>{if(Number.isFinite(v))pon('mango'+s+k,v,i)})
      }
    }
    const movil=o.nombre==='movil'&&['emergencias','hacer_una_foto'].includes(n)
    if(n==='emergencias'&&movil&&t>=1.15&&t<=2.7){
      const oreja=gira(mul(w[5].q,inv(d.r[5].q)),d.oreja).map((u,j)=>u+w[5].p[j])
      pon('auricularMm',1000*largo(resta(local(oreja),[0,.051,.0045])),i)
    }
    const suelta=n==='tirar_arma'&&o.nombre==='arma'&&i<.29*x.n
    const anclas=m.objetos[k]
    if(i%12!==0)continue
    for(const [lado,h] of [['der',13],['izq',36]]){
      const agarre=anclas?.[lado]
      if(!agarre&&!(h===13&&(movil||suelta)))continue
      const forma=movil?FORMA.movil:suelta?p=>{
        const u=gira([-Math.sin(.095),0,0,Math.cos(.095)],p)
        const v=u.map((x,j)=>Math.abs(x)-[.0165,.0575,.0255][j])
        return Math.hypot(...v.map(x=>Math.max(0,x)))+Math.min(0,Math.max(...v))
      }:null
      const hueco=Array(6).fill(Infinity)
      for(let j=h;j<=h+15;j++)for(const fila of d.pielRadio[j]??[]){
        const p=[0,0,0]
        for(const [b,peso,u] of fila)gira(w[b].q,u).forEach((a,k)=>p[k]+=(a+w[b].p[k])*peso)
        const u=local(p)
        const mm=1000*(forma?forma(u):largo(resta(u,agarre)))
        const dedo=Math.ceil((j-h)/3)
        hueco[dedo]=Math.min(hueco[dedo],mm)
        if(forma)pon('solapeMm',-mm,i)
      }
      hueco.forEach((v,j)=>{if(Number.isFinite(v))pon((forma?'hueco':'distanciaAncla')+lado+j+'Mm',v,i)})
    }
  }
}

// Señales visuales a 60 Hz. Proyección frontal en el plano XY del visor.
// La distancia es a la zona de agarre, aproximando los dedos por cápsulas.
const apoyosLargos={fusil:[0,-.01,.22],subfusil:[0,-.01,.22],lanzagranadas:[0,-.01,.22],lanzacohetes:[0,-.018,.178],fusil_corto:[0,-.01,.22],subfusil_compacto:[0,-.01,.193],escopeta:[0,-.014,.295],precision:[0,-.01,.22],ametralladora:[0,.111,.229],recortada:[0,.037,.145]}
function inspeccion(n,x,m,pon,d){
  let tapados=0,primero,una=0,porte=0
  const avisos=new Set(),objetos=x.objetos.map(o=>({nombre:o.nombre,hueso:o.hueso,inicio:o.ve.indexOf(1),enMano:!!o.enMano,posicion:Array.from(o.p.slice(0,3)),visible:!!o.ve[0]}))
  const exento=/beber|telefono|foto|guardia|boxeo|salud|radio|cara|boca|nariz|oreja|ojos|bostez|toser|fumar|comer|cabeza|llorar|gafas|rascar|estornud|emergencias|cubrirse/.test(n)
  function mano(w,h,p){
    let min=distancia(p,w[h].p,w[h+7].p)-.023
    for(let b=h+1;b<h+16;b+=3)min=Math.min(min,distancia(p,w[b].p,w[b+2].p)-.012)
    return Math.max(0,min)
  }
  function paso(w,i){
    let tapa=false
    const cara=w[5].p
    for(const h of [13,36]){
      const c=w[h-1].p,a=w[h].p,b=w[h+7].p
      for(const [u,v,r] of [[c,a,.038],[a,b,.033]]){
        const dx=v[0]-u[0],dy=v[1]-u[1]
        const t=Math.max(0,Math.min(1,((cara[0]-u[0])*dx+(cara[1]+.029-u[1])*dy)/(dx*dx+dy*dy||1)))
        const p=interp(u,v,t)
        if(p[2]>cara[2]+.055&&((p[0]-cara[0])/(.076+r))**2+((p[1]-cara[1]-.029)/(.096+r))**2<1)tapa=true
      }
      if(/(^|_)(reposo|andar|correr)(_|$)/.test(n)){
        const mm=(c[1]-w[h-2].p[1])*1000
        pon('codoAltoMm',mm,i)
        if(mm>0)avisos.add('codo alto')
      }
    }
    if(tapa){tapados++;primero??=i}
    x.objetos.forEach((o,k)=>{
      if(!o.ve[i])return
      const p=Array.from(o.p.subarray(3*i,3*i+3)),q=o.q.subarray(4*i,4*i+4)
      const mundo=a=>gira(q,a).map((u,j)=>u+p[j])
      // Antes de cogerla y tras soltarla, el soporte es el chaleco.
      // Medir entonces el centro contra el ancla real del modelo.
      if(x.pecho&&o.nombre==='emisora'&&(i/60<1.15||i/60>=9.32)){
        const {j,local}=d.radioPecho
        const mm=largo(resta(resta(p,w[j].p),gira(w[j].q,local)))*1000
        pon('desfaseAnclaMm',mm,i)
        if(mm>1)avisos.add('radio fuera del ancla')
        return
      }
      // La referencia del cargador es interior. Conservar su distancia
      // al esqueleto y contrastarla con la piel en la base y los laterales.
      if(n==='ametralladora_cadera_recargar'&&o.nombre==='cargador_ametralladora'&&o.hueso===36){
        let holgura=Infinity
        for(let j=36;j<=51;j++)for(const fila of d.pielRadio[j]??[]){
          const v=[0,0,0]
          for(const [b,peso,u] of fila)gira(w[b].q,u).forEach((a,k)=>v[k]+=(a+w[b].p[k])*peso)
          const [X,Y,Z]=gira(inv(q),resta(v,p)).map(u=>1000*u)
          const e=[Math.max(-47-X,X-56),Math.max(-29-Y,Y-95),Math.max(-55-Z,Z-41)]
          holgura=Math.min(holgura,Math.hypot(...e.map(v=>Math.max(0,v)))+Math.min(0,Math.max(...e)))
        }
        if(Number.isFinite(holgura)){
          pon('distanciaCajaMm',holgura,i)
          pon('penetracionCajaMm',-holgura,i)
        }
      }
      // Centros de las empuñaduras de los apoyos generados por el visor.
      if(o.nombre==='volante'||o.nombre==='manillar'){
        const t=i/(x.n-1),entra=/^(entrar|subir)/.test(n),sale=/^(salir|bajar)/.test(n)
        const radio=o.nombre==='volante'?.17:.268
        const lleva=n!=='manos_arriba_en_el_coche'&&(!entra||t>.94)&&(!sale||t<.06)
        if(lleva)for(const h of [13,36]){
          if(h===36&&['gritar_por_la_ventanilla','llevar_el_brazo_fuera'].includes(n))continue
          const mm=mano(w,h,mundo([h===13?-radio:radio,0,0]))*1000
          pon(h===13?'mandoDmm':'mandoImm',mm,i)
          if(mm>50)avisos.add('objeto alejado')
          pon('objetoMm',mm,i)
        }
      }
      const apoyo=apoyosLargos[o.nombre],ficha=mangos[n]?.[o.nombre]
      const tramo=m.objetos?.[k]
      const ancla=tramo?.nombre===o.nombre?tramo:m.objetos?.find(z=>z.nombre===o.nombre&&z.hueso===o.hueso)
      for(const [j,h] of [13,36].entries()){
        const sitio=ficha?.[j+2]??ancla?.[j?'izq':'der']
        if(h!==o.hueso&&!sitio)continue
        if(ficha&&pesoMango(n,i/(x.n-1),23*j)<.999)continue
        const mm=mano(w,h,sitio?mundo(sitio):p)*1000
        pon('objetoMm',mm,i)
        if(mm>50)avisos.add('objeto alejado')
      }
      if(apoyo&&/reposo|apuntar|terciado|andar|correr/.test(n)&&o.hueso===13){
        const derecha=mano(w,13,mundo([0,-.035,0]))
        const izquierda=mano(w,36,mundo(apoyo))
        pon('apoyoMm',1000*izquierda,i)
        porte++
        if(derecha>.03||izquierda>.035){una++;avisos.add('falta apoyo')}
      }
    })
  }
  return {paso,fin(){
    if(tapados>x.n*.25&&!exento)avisos.add('cara tapada')
    pon('caraFrontalPct',100*tapados/x.n,primero??0)
    if(porte)pon('sinDosManosPct',100*una/porte,0)
    return {avisos:[...avisos],objetos,exento}
  }}
}

const res=[]
for(const v of L){if(!solo.length&&!catalogo.has(v.nombre))continue
  let semilla=17
  Math.random=()=> (semilla=semilla*16807%2147483647)/2147483647
  const t0=performance.now();try{
  const propio=v.nombre==='sacar_la_radio',base=await s.pedir(propio?'radio':v.nombre,'',false,sexo),m=propio?{base,ref:base.ref,nombre:v.nombre}:base;d??=cuerpo(B,f.buffer.slice(f.byteOffset,f.byteOffset+f.length),C.huesos,m.ref.huesos,await j(BI+'Juego/Manos/'+(sexo==='m'?'Policia_Ines':'Policia_Bruno')+'.json'))
  const x=adapta(B,s,d,m,C.puño,percha),peor={},pon=(k,val,i)=>{if(!(peor[k]?.[0]>=val))peor[k]=[+val.toFixed(3),+(i/60).toFixed(2)]},rel=(w,a,b)=>ang(mul(inv(w[a].q),w[b].q),mul(inv(d.r[a].q),d.r[b].q))
  if(process.env.COTEJA){
    // Comparación exacta de pistas, incluida la visibilidad y el botón de la radio.
    const {createHash}=await import('node:crypto')
    const firma=createHash('sha256')
    for(const pista of [...x.q,x.pelvis,x.corr,...x.objetos.flatMap(o=>[o.p,o.q,o.ve,o.escala,o.boton])])
      if(pista)firma.update(pista)
    res.push({n:v.nombre,percha,firma:firma.digest('hex')})
    continue
  }
  if(carpeta&&vistas.has(v.nombre)){
    const t=vistas.get(v.nombre)
    const toma=(a,paso)=>t.flatMap(u=>{
      const i=Math.min(x.n-1,Math.round(u*60))
      return Array.from(a.slice(i*paso,(i+1)*paso))
    })
    const datos={n:3,huesos:d.huesos.map(h=>h.nombre),q:x.q.map(a=>toma(a,4)),pelvis:toma(x.pelvis,3),corr:toma(x.corr,1),
      objetos:x.objetos.map(o=>({nombre:o.nombre,hueso:o.hueso,enMano:o.enMano,p:toma(o.p,3),q:toma(o.q,4),ve:toma(o.ve,1),escala:o.escala&&toma(o.escala,3)}))}
    await writeFile(carpeta+'/'+v.nombre+'.json',JSON.stringify(datos))
  }
  const originales=[11,34].map(b=>d.huesos[b].t)
  for(const b of [11,34])d.huesos[b].t=d.huesos[b].t.map(y=>(1+.12*percha)*y)
  const apoyos=[null,null]
  const visual=inspeccion(v.nombre,x,m,pon,d)
  let suelo=9;
  for(let i=0;i<x.n;i++){const w=mundo(d,x.q,x.pelvis,i,54);
    visual.paso(w,i)
    if(process.env.CONTACTOS)contactos(d,w,x,m,i,pon)
    if(v.nombre==='aplaudir'&&largo(resta(w[13].p,w[36].p))<.095){
      // Dos nubes en el marco de la palma izquierda. Solo se evalúan los golpes.
      if(!peor.palmasMinNeg||peor.palmasMinNeg[0]<-2){
        let mm=Infinity
        const nube=j=>d.pielRadio[j].map(f=>{
          const p=[0,0,0]
          for(const [b,peso,u]of f)gira(w[b].q,u).forEach((a,k)=>p[k]+=(a+w[b].p[k])*peso)
          return gira(inv(w[j].q),resta(p,w[j].p))
        })
        const a=nube(13),b=nube(36)
        for(const u of a){
          const p=gira(inv(w[36].q),resta(gira(w[13].q,u).map((z,k)=>z+w[13].p[k]),w[36].p))
          for(const r of b)mm=Math.min(mm,1000*Math.hypot(p[0]-r[0],p[1]-r[1],p[2]-r[2]))
        }
        if(Number.isFinite(mm))pon('palmasMinNeg',-mm,i)
      }
    }
    if(['beber','llamar_por_telefono'].includes(v.nombre)){
      const vaso=v.nombre==='beber',o=x.objetos[0],local=p=>gira(inv(o.q.slice(i*4,i*4+4)),resta(p,o.p.slice(i*3,i*3+3)))
      const u=local(interp(w[5].p,gira(mul(w[5].q,inv(d.r[5].q)),vaso?d.labio:d.oreja).map((a,k)=>a+w[5].p[k]),1))
      if(vaso){
        if(i>=78&&i<=108)pon('bordeLabioMm',1000*Math.hypot(Math.hypot(u[0],u[2])-.036,u[1]-.056),i)
      }else pon('orejaMm',1000*largo(resta(u,[0,.051,.0045])),i)
      if(i%30===0){
        const min=Array(6).fill(Infinity)
        for(let j=13;j<=28;j++)for(const fila of d.pielRadio[j]){
          const punto=[0,0,0]
          for(const [b,peso,r] of fila)gira(w[b].q,r).forEach((a,k)=>punto[k]+=(a+w[b].p[k])*peso)
          const mm=1000*FORMA[o.nombre](local(punto)),k=Math.ceil((j-13)/3)
          pon('penetracion',-mm,i)
          min[k]=Math.min(min[k],mm)
        }
        min.forEach((a,k)=>pon('hueco'+k,a,i))
      }
    }
    if(v.nombre==='sacar_la_radio'){
      const o=x.objetos[0],local=p=>gira(inv(o.q.slice(i*4,i*4+4)),resta(p,o.p.slice(i*3,i*3+3))).map(x=>x*1000)
      const enCabeza=p=>gira(inv(mul(w[5].q,inv(d.r[5].q))),resta(p,w[5].p)).map(u=>u*1000)
      const caja=(p,r)=>Math.hypot(...p.map((a,k)=>Math.max(0,Math.abs(a)-r[k])))+Math.min(0,Math.max(...p.map((a,k)=>Math.abs(a)-r[k])))
      const suma=(a,b)=>a.map((v,k)=>v+b[k])
      let boton=Infinity
      const min=Array(6).fill(Infinity)
      const tt=i/60,habla=tt>=2.6&&tt<=4.8||tt>=6.9&&tt<=7.9
      const centro=Array.from(o.p.slice(i*3,i*3+3)),giro=o.q.slice(i*4,i*4+4)
      if(!o.ve[i])throw Error('Falta el objeto')
      for(let u=0;u<=10;u++){
        const a=enCabeza(suma(centro,gira(giro,[-.02,.054+.0103*u,0])))
        pon('antenaCara',1-Math.hypot(a[0]/93,a[1]/126,a[2]/125),i)
      }
      if(habla){
        const micro=enCabeza(suma(centro,gira(giro,[-.012,.051,.016])))
        const distancia=largo(resta(micro,[0,-34,113]))
        pon('bocaMax',distancia,i);pon('bocaMinNeg',-distancia,i)
      }
      for(let j=13;j<=28;j++)for(const fila of d.pielRadio[j]){
        const v=[0,0,0]
        for(const [b,peso,u] of fila){
          const r=gira(w[b].q,u)
          for(let k=0;k<3;k++)v[k]+=(w[b].p[k]+r[k])*peso
        }
        const p=local(v)
        const e=Math.min(caja(p,[23,50,10.5])-6,caja(resta(p,[0,26,-16]),[22.5,14.5,2]),caja(resta(p,[1000*o.boton[i],18,1]),[2,13,6.5]))
        pon('penetracion',-e,i)
        const k=Math.ceil((j-13)/3)
        min[k]=Math.min(min[k],e)
        if(k===1)boton=Math.min(boton,caja(resta(p,[1000*o.boton[i],18,1]),[2,13,6.5]))
        const a=enCabeza(v)
        pon('caraMano',1-Math.hypot(a[0]/87,a[1]/120,a[2]/119),i)
        const l=gira(inv(mul(w[0].q,inv(d.r[0].q))),resta(v,w[0].p))
        if(Math.abs(l[1]-.06)<.024)pon('cinturon',1-Math.hypot(l[0]/.173,(l[2]+.01)/.142),i)
      }
      if(habla)pon("pulgarBoton",boton,i)
      pon("recorridoBoton",1000*(o.boton[0]-o.boton[i]),i)
      if(tt>1.3&&tt<9.15)min.forEach((v,k)=>pon('hueco'+k,v,i))
    }
    pon('cuello',rel(w,3,5),i);pon('espalda',rel(w,0,3),i);suelo=Math.min(suelo,...w.map(p=>p.p[1]))
    const Q=mul(w[3].q,inv(d.r[3].q)),en=p=>gira(inv(Q),resta(p,w[2].p))
    let apoyo=9
    for(const l of[0,23]){const n=l?'I':'D',g=giroHombro(d,w,l);
      if(g.flex>40&&g.a[1]<.1&&Math.abs(g.fuera)<150){pon('hombroFuera'+n,g.fuera-45-45*Math.max(0,Math.min(1,g.a[0]*g.s/.8)),i);pon('hombroDentro'+n,-g.fuera-95,i)}
      pon('extension'+n,Math.asin(Math.max(-1,Math.min(1,-g.a[2])))*R,i)
      for(const b of [8+l,9+l])for(const p of d.suela[b])apoyo=Math.min(apoyo,w[b].p[1]+gira(w[b].q,p)[1])
      // Dos zonas junto al suelo. Separar el giro en punta del pie plano.
      if(process.env.CONTACTOS){
        const y=j=>Math.min(...d.suela[j].map(p=>w[j].p[1]+gira(w[j].q,p)[1]))
        const pie=w[8+l].p,k=l?1:0
        if(y(8+l)<.014&&y(9+l)<.014){
          if(!apoyos[k])apoyos[k]={pie,i}
          const a=apoyos[k]
          if(i-a.i>=4)pon('desplazamiento'+n,1000*Math.hypot(pie[0]-a.pie[0],pie[2]-a.pie[2]),i)
        }else apoyos[k]=null
      }
      const otro=23-l
      for(let k=0;k<=8;k++){
        const p=interp(w[12+l].p,w[13+l].p,k/8)
        pon('cara'+n,1000*(.125-largo(resta(p,w[5].p))),i)
        const a=en(p)
        pon('pecho'+n,100*(1-Math.hypot(a[0]/.189,(a[1]-.14)/.19,(a[2]-.028)/.145)),i)
        for(const b of [11+otro,12+otro])pon('brazos'+n,1000*((b===11+otro?.078:.065)-distancia(p,w[b].p,w[b+1].p)),i)
      }
      pon('brazoCruza'+n,-g.a[0]*g.s,i);pon('brazoAtras'+n,-g.a[2],i);pon('codo'+n,g.flex,i);pon('muñeca'+n,rel(w,12+l,13+l),i)
      const mu=resta(w[7+l].p,w[6+l].p),pi=resta(w[8+l].p,w[7+l].p);pon('rodilla'+n,Math.acos(Math.max(-1,Math.min(1,pto(mu,pi)/largo(mu)/largo(pi))))*R,i)
      // Rodilla al revés: el pie por delante del eje del muslo, visto en el muslo.
      const e=gira(mul(d.r[6+l].q,inv(w[6+l].q)),pi);pon('rodillaReves'+n,Math.atan2(e[2],-e[1])*R,i);pon('tobillo'+n,rel(w,7+l,8+l),i)
      // Muñeca metida en el tronco: elipse del pecho y el vientre.
      for(const p of[w[13+l].p,gira(w[12+l].q,d.huesos[13+l].t).map((z,u)=>z*.5+w[12+l].p[u])]){const o=en(p),ele=(o[0]/.135)**2+((o[2]-.02)/.105)**2;if(o[1]>-.15&&o[1]<.3)pon('metida'+n,1-Math.sqrt(ele),i)}}
    pon('hundimiento',-1000*apoyo,i)
    pon('aire',1000*Math.min(apoyo,...w.map(o=>o.p[1])),i)
  }
  ;[11,34].forEach((b,k)=>d.huesos[b].t=originales[k])
  for(const b of[0,2,3,5,6,7,8,10,11,12,13,29,30,31,33,34,35,36]){const q=x.q[b];for(let i=1;i<x.n;i++)pon('tiron',ang(q.subarray(4*i-4,4*i),q.subarray(4*i,4*i+4)),i)}
  peor.suelo=[+suelo.toFixed(3),0];res.push({n:v.nombre,percha,...visual.fin(),g:v.grupo,c:v.categoria,s:x.n/60,ms:performance.now()-t0|0,peor})
}catch(e){res.push({n:v.nombre,g:v.grupo,error:String(e.message||e)})}
  if(res.length%10===0)await writeFile(sale,JSON.stringify(res))}
await writeFile(sale,JSON.stringify(res))
