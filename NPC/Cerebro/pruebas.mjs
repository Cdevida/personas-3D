import {readFileSync,existsSync} from 'node:fs'
import comprobar from 'node:assert/strict'
import {crearMundo} from './cerebro.mjs'

const inicio=performance.now()
const leer=ruta=>JSON.parse(readFileSync(new URL(ruta,import.meta.url),'utf8'))
const prueba=leer('./calle-prueba.json')
const distancia=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z)
const perfiles=[
  ['Policia_Mateo','h',34,.78,.9,.9,.54,.53],
  ['Policia_Lucia','m',29,.86,.54,.34,.92,.6],
  ['Policia_Ramon','h',52,.81,.65,.82,.65,.99],
  ['Ciudadana_Carmen','m',41,.21,.87,.18,.98,.3]
]
function persona(i,x,z,yaw=0) {
  const [id,sexo,edad,valentia,sociabilidad,paciencia,curiosidad,autoridad]=perfiles[i]
  return {id,nombre:id.split('_')[1],sexo,edad,oficio:i===3?'vecina':'policia',rango:i===2?'oficial':undefined,
    rasgos:{valentia,sociabilidad,paciencia,curiosidad,autoridad},x,z,yaw}
}

// Colisión independiente del planificador, con un disco de 20 cm de radio.
function suelo(calle) {
  const {minX,maxX,minZ,maxZ}=calle.limites
  const formas=calle.obstaculos.map(o=>({...o,s:Math.sin(o.yaw||0),c:Math.cos(o.yaw||0)}))
  return (x,z)=>{
    if(x<minX+.2||x>maxX-.2||z<minZ+.2||z>maxZ-.2) return false
    for(const o of formas) {
      const dx=x-o.x,dz=z-o.z
      if(o.tipo==='circulo') {
        if(dx*dx+dz*dz<(o.radio+.2)**2) return false
      } else {
        const a=Math.max(0,Math.abs(dx*o.c-dz*o.s)-o.ancho/2)
        const b=Math.max(0,Math.abs(dx*o.s+dz*o.c)-o.fondo/2)
        if(a*a+b*b<.04) return false
      }
    }
    return true
  }
}
const velocidades={quieto:0,sentado:0,andar:1.25,trotar:2.4,correr:3.6}
function avanzar(p,dt,libre) {
  const {cuerpo:c,orden:o}=p
  c.sentado=o.modo==='sentado'
  c.gestoTerminado=null
  if(o.gesto&&o.gesto.id!==c.ultimo) {
    c.ultimo=o.gesto.id
    c.falta=2+(c.ultimo%17)/8
    comprobar.ok(!c.dos||c.dos!==o.gesto.nombre||c.uno!==c.dos,'Tres gestos iguales')
    c.dos=c.uno
    c.uno=o.gesto.nombre
    comprobar.ok(p.oficio==='policia'||!['radio','alto','manos_al_cinturon'].includes(c.uno))
  }
  if(o.gesto&&c.falta>0&&(c.falta-=dt)<=0) c.gestoTerminado=c.ultimo
  const d=o.ruta[0],v=velocidades[o.modo]
  comprobar.ok(v!==undefined)
  c.velocidad=0
  if(!d||!v) {
    if(o.yaw!==null) c.yaw=o.yaw
    c.atascado=0
    return
  }
  const largo=distancia(c,d)
  const f=Math.min(1,v*dt/(largo||1))
  const x=c.x+(d.x-c.x)*f,z=c.z+(d.z-c.z)*f
  if(!libre(x,z)) c.atascado+=dt
  else {
    if(largo) c.yaw=Math.atan2(d.x-c.x,d.z-c.z)
    c.x=x; c.z=z; c.velocidad=v; c.atascado=0
    if(f===1) o.ruta.shift()
  }
  comprobar.ok(c.atascado<=4,'Atasco de '+p.id+' en '+p.actividad)
  comprobar.ok(libre(c.x,c.z),'Fuera de la calle o en un obstáculo')
}

const vacia={...prueba,obstaculos:[],objetos:[]}
function escena(personas,calle=vacia) { return crearMundo({calle,personas,semilla:32}) }
function percepcion() {
  const m=escena([persona(3,0,-6),persona(0,0,6),persona(1,-12,6)],prueba)
  const [vecina,agente,lejos]=m.personas
  m.suceso({tipo:'robo',x:0,z:4,fuerza:.2,autor:'visitante'})
  comprobar.equal(vecina.sabe.length,0,'Pared opaca')
  comprobar.equal(agente.sabe[0].origen,'oído')
  comprobar.equal(lejos.sabe.length,0)
  m.paso(.19)
  comprobar.ok(!m.personas.some(p=>p.actividad==='observar'))
  m.paso(.55)
  comprobar.equal(lejos.sabe[0].origen,'contado')
  comprobar.equal(lejos.actividad,'observar')
  const s=escena([persona(0,0,-6)],prueba)
  s.suceso({tipo:'golpe',x:0,z:6,fuerza:.05,autor:'desconocido'})
  s.paso(2)
  comprobar.equal(s.personas[0].sabe.length,0)
  comprobar.ok(!['observar','preguntar','buscar'].includes(s.personas[0].actividad))
  for(const [x,z,vx,espera] of [[4,1,1,1],[4,1,0,0],[0,29,0,0],[0,28,0,1],[1,-1,1,0]]) {
    const m=escena([persona(3,0,0)])
    m.visitante={x,z,vx,vz:0,actitud:'normal'}
    m.paso(.1)
    comprobar.equal(m.personas[0].sabe.length,espera)
  }
  const a=escena([persona(3,0,0)])
  a.suceso({tipo:'golpe',x:1,z:2,fuerza:1,autor:'otro'})
  a.paso(.8)
  const p=a.personas[0],miedo=p.orden.animo.miedo
  comprobar.ok(miedo>.5)
  a.paso(35)
  comprobar.ok(p.orden.animo.miedo<miedo*.1&&p.sabe[0].certeza<.8)
  const respuestas=Array.from({length:6},()=>a.hablar(p.id,'adios'))
  comprobar.equal(new Set(respuestas).size,6)
  comprobar.notEqual(a.hablar(p.id,'hola'),a.hablar(p.id,'hola'))
  p.cuerpo.atascado=4.1
  a.paso(.11)
  comprobar.match(p.explica,/pasar/)
}
function intervencion() {
  const conMuro={...vacia,obstaculos:[{tipo:'caja',x:0,z:-5,ancho:35,fondo:1,alto:3,yaw:0}]}
  const m=escena([persona(2,0,0)],conMuro)
  const p=m.personas[0],libre=suelo(conMuro)
  const v=m.visitante={x:0,z:2,vx:0,vz:0,actitud:'amenaza'}
  const fases=new Set()
  for(let i=0;i<130;i++) {
    if(i===52) { v.actitud='corre'; v.vz=1.4 }
    v.z+=v.vz*.1
    m.paso(.1)
    fases.add(p.actividad)
    avanzar(p,.1,libre)
    if(p.actividad==='perseguir'&&i>100) break
  }
  comprobar.deepEqual([...fases].filter(t=>['observar','preguntar','alto','perseguir'].includes(t)),['observar','preguntar','alto','perseguir'])
  const ultimo={x:v.x,z:v.z}
  v.x=4; v.z=-10
  let llego=false
  for(let i=0;i<500;i++) {
    m.paso(.1)
    avanzar(p,.1,libre)
    if(p.actividad==='buscar'&&distancia(p.cuerpo,ultimo)<.4) llego=true
    comprobar.ok(!p.sabe.some(f=>f.x===v.x&&f.z===v.z))
    comprobar.ok(!p.orden.ruta.some(q=>distancia(q,v)<.2))
    fases.add(p.actividad)
    if(i===420) comprobar.equal(p.actividad,'nota')
  }
  comprobar.ok(llego&&fases.has('radio'))
  const s=escena([persona(0,0,0)])
  s.visitante={x:0,z:3,vx:0,vz:2,actitud:'corre'}
  s.paso(14)
  comprobar.equal(s.personas[0].ultima.perseguir,undefined)
  const rendicion=escena([persona(2,0,0)])
  rendicion.visitante={x:0,z:2,vx:0,vz:0,actitud:'amenaza'}
  rendicion.paso(4)
  rendicion.visitante.actitud='manosArriba'
  rendicion.paso(5)
  comprobar.equal(rendicion.personas[0].actividad,'nota')
  comprobar.equal(rendicion.personas[0].ultima.alto,undefined)
  comprobar.equal(rendicion.personas[0].ultima.perseguir,undefined)
}

function avisoTelefonico() {
  const m=escena([persona(3,0,4),persona(2,0,-6)],prueba)
  const [vecina,agente]=m.personas
  m.suceso({tipo:'robo',x:0,z:5,fuerza:.05,autor:'visitante'})
  m.paso(.8)
  comprobar.equal(vecina.actividad,'avisar')
  comprobar.equal(agente.sabe.length,0)
  m.paso(5)
  comprobar.equal(agente.sabe[0].origen,'contado')
  comprobar.equal(agente.actividad,'observar')
}

function trato() {
  const personas=[0,1,2].map(i=>({...persona(3,4+i,0),id:'vecina'+i,rasgos:{sociabilidad:1}}))
  const libre=suelo(prueba)
  for(const [semilla,n] of [[3,3],[1,2]]) {
    const m=crearMundo({calle:prueba,semilla,personas})
    for(const p of m.personas) Object.assign(p.necesidades,{trato:1,energia:1,sed:0,prisa:0})
    const turnos=[]
    let anterior
    for(let i=0;i<800;i++) {
      m.paso(.05)
      for(const p of m.personas) avanzar(p,.05,libre)
      const grupo=m.personas[0].grupo
      if(!grupo) break
      comprobar.equal(grupo.ids.length,n)
      const miembros=m.personas.filter(p=>p.grupo===grupo)
      const hablan=miembros.filter(p=>p.orden.habla)
      comprobar.ok(hablan.length<=1)
      if(!hablan.length||anterior===hablan[0].orden.habla.id) continue
      anterior=hablan[0].orden.habla.id
      turnos.push(hablan[0].id)
      for(const p of miembros) for(const q of miembros) if(p!==q) {
        const d=distancia(p.cuerpo,q.cuerpo)
        comprobar.ok(d>=1.1&&d<=1.5)
      }
    }
    comprobar.equal(turnos.length,n+3)
    comprobar.equal(new Set(turnos.slice(0,n)).size,n)
  }
}

function simulacion(calle,semilla,segundos=1800) {
  const libre=suelo(calle)
  const puntos=calle.puntos.filter(q=>libre(q.x,q.z))
  const personas=perfiles.map((_,i)=>persona(i,puntos[i].x,puntos[i].z))
  const m=crearMundo({calle,semilla,personas})
  const distintos=m.personas.map(()=>new Set())
  let ms=0,pareja=0,trio=0
  const frecuencia=60,pasos=segundos*frecuencia
  for(let i=0;i<pasos;i++) {
    if(i===600||i===1800) m.suceso({tipo:i===600?'lluvia':'escampa',x:0,z:0,fuerza:3,autor:'tiempo'})
    const antes=performance.now()
    m.paso(1/frecuencia)
    ms+=performance.now()-antes
    const reservas=new Set()
    const quietos=m.personas.filter(p=>p.orden.modo==='quieto'&&p.orden.gesto&&p.cuerpo.ultimo!==p.orden.gesto.id)
    for(const p of quietos) for(const q of quietos) if(p!==q&&distancia(p.cuerpo,q.cuerpo)<2)
      comprobar.notEqual(p.orden.gesto.nombre,q.orden.gesto.nombre,'Gesto simultáneo')
    for(const [j,p] of m.personas.entries()) {
      const o=p.orden
      comprobar.ok(p.explica.length)
      if(p.actividad) distintos[j].add(p.actividad)
      if(o.sitio) {
        const clave=o.sitio.objeto+'-'+o.sitio.indice
        comprobar.ok(!reservas.has(clave),'Reserva duplicada')
        reservas.add(clave)
      }
      if(p.grupo?.ids.length===3&&o.habla) trio++
      if(p.actividad==='patrulla'&&p.guia&&p.pareja) {
        const q=m.personas.find(q=>q.id===p.pareja)
        const c=p.cuerpo,d=q.cuerpo
        if(c.velocidad&&d.velocidad&&distancia(c,d)<1.9&&Math.abs((d.x-c.x)*Math.cos(c.yaw)-(d.z-c.z)*Math.sin(c.yaw))>1) pareja++
      }
      avanzar(p,1/frecuencia,libre)
    }
  }
  if(segundos===1800) {
    comprobar.ok(distintos.every(s=>s.size>=6))
    comprobar.ok(ms/pasos<.3)
    comprobar.ok(pareja>frecuencia*5)
    console.log('Semilla',semilla,'· actividades',distintos.map(s=>s.size).join('/'),'·', (ms/pasos).toFixed(4),'ms/paso · paralelo', (pareja/frecuencia).toFixed(1), 's · trío',trio>0)
  }
  return m.personas.map(p=>[p.cuerpo,p.actividad,p.orden,p.sabe])
}
percepcion()
intervencion()
avisoTelefonico()
trato()
comprobar.deepEqual(simulacion(prueba,5,50),simulacion(prueba,5,50))
for(const ruta of ['./calle-prueba.json','../Entorno/Calle.json']) {
  if(!existsSync(new URL(ruta,import.meta.url))) continue
  console.log(ruta)
  for(let semilla=1;semilla<=5;semilla++) simulacion(leer(ruta),semilla)
}
const duracion=(performance.now()-inicio)/1000
console.log('Duración total',duracion.toFixed(2),'s')
comprobar.ok(duracion<60)
