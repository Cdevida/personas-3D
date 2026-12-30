// Cada persona conserva sus elecciones al recargar otro nivel de detalle.
import {alcanza} from './retoques.js'
import * as T from 'three'
const memoria=new Map()
const nombres=['casco','guantes','gafas','visera','escudo','pasamontañas']
export function montaEquipo(raiz,id){
  const estado=memoria.get(id)??{}
  memoria.set(id,estado)
  const piezas=new Map()
  for(const n of nombres){
    const o=raiz.getObjectByName(n)
    if(!o)continue
    estado[n]??=true
    if(n==='visera')estado.apertura??=o.userData.abierta?1:0
    if(!o.scale.lengthSq())o.scale.setScalar(1)
    const [grupo,clave]=(o.userData.recoger||'').split('.'),formas=[]
    if(clave)raiz.getObjectByName(grupo)?.traverse(m=>{
      const i=m.morphTargetDictionary?.[clave]
      if(i!=null)formas.push([m,i])
    })
    piezas.set(n,{o,formas,base:o.quaternion.clone()})
  }
  function aplica(clip){
    for(const [n,{o,formas,base}] of piezas){
      o.visible=estado[n]&&(n!=='visera'||estado.casco!==false)
      for(const [m,i] of formas)m.morphTargetInfluences[i]=Number(o.visible)
      if(n!=='visera')continue
      const nombre=clip?.clip.name
      if(/^(subir|bajar)_la_visera/.test(nombre)){
        const t=clip.accion.time/clip.clip.duration
        const avance=T.MathUtils.smoothstep(t,.33,.63)
        estado.apertura=nombre.startsWith('subir')?avance:1-avance
      }
      o.quaternion.copy(base)
      o.rotateX((o.userData.anguloAbierta??-96)*Math.PI/180*(estado.apertura??0))
    }
  }
  aplica()
  return {estado,piezas,aplica}
}
export function mandosEquipo(panel,actores,boton,actualiza){
  const botones=[]
  for(const n of nombres){
    const lista=actores.filter(a=>a.equipo.piezas.has(n))
    if(!lista.length)continue
    const puesto=lista.every(a=>a.equipo.estado[n])
    const b=boton(n[0].toUpperCase()+n.slice(1),puesto,()=>{
      for(const a of lista){
        a.equipo.estado[n]=!puesto
        a.equipo.aplica(a.biblio)
        if(n==='casco')a.biblio?.cambiaSaludo?.(!puesto)
      }
      actualiza()
    })
    if(!puesto&&lista.some(a=>a.equipo.estado[n]))b.setAttribute('aria-pressed','mixed')
    botones.push(b)
  }
  panel.hidden=!botones.length
  panel.querySelector('.fila').replaceChildren(...botones)
}

// Las dos pistas que vienen dentro del GLB no pasan por el trabajador.
// Ajustarlas una vez al cargar, sin tocar las curvas de cara ni las de ropa.
export function ajustaEspaldaLocal(raiz,clips){
  if(raiz.getObjectByName('radio')?.userData.hueso!==3)return
  const huesos=[]
  raiz.traverse(o=>{if(o.isBone)huesos.push(o)})
  const busca=n=>huesos.find(b=>b.name.replaceAll(' ','_').endsWith(n))
  const pelvis=busca('Pelvis')
  const brazos=['R','L'].map(l=>['Clavicle','UpperArm','Forearm','Hand'].map(n=>busca(l+'_'+n)))
  if(!pelvis||brazos.flat().some(b=>!b))return
  const inicial=huesos.map(b=>b.quaternion.clone())
  const atras=pelvis.getWorldQuaternion(new T.Quaternion()).invert()
  const direccion=new T.Vector3(0,0,-1).applyQuaternion(atras)
  for(const clip of clips){
    if(!['manos_a_la_espalda','firme_espalda'].includes(clip.name))continue
    const pistas=new Map()
    for(const b of huesos){
      const pista=clip.tracks.find(t=>t.name===b.name+'.quaternion')
      if(pista)pistas.set(b,{pista,muestra:pista.createInterpolant(),salida:pista.values.slice()})
    }
    const tiempos=pistas.get(brazos[0][1])?.pista.times
    if(!tiempos||brazos.some(b=>b.slice(1).some(o=>pistas.get(o)?.pista.times.length!==tiempos.length)))continue
    const q=Array.from({length:14},()=>new Float32Array(4))
    const d={huesos:[]}
    for(const [i,t] of tiempos.entries()){
      for(const [b,p] of pistas)b.quaternion.fromArray(p.muestra.evaluate(t))
      raiz.updateMatrixWorld(true)
      const eje=direccion.clone().applyQuaternion(pelvis.getWorldQuaternion(new T.Quaternion()))
      for(const brazo of brazos){
        const w=[]
        for(const [u,b] of brazo.entries()){
          const j=10+u
          w[j]={p:b.getWorldPosition(new T.Vector3()).toArray(),q:b.getWorldQuaternion(new T.Quaternion()).toArray()}
          d.huesos[j]={padre:j-1,t:b.position.toArray(),q:b.quaternion.toArray()}
        }
        const fondo=new T.Vector3().fromArray(w[13].p).sub(pelvis.getWorldPosition(new T.Vector3())).dot(eje)
        const peso=T.MathUtils.smoothstep(fondo,.015,.15)
        if(!peso)continue
        const meta=j=>w[j].p.map((x,k)=>x+eje.getComponent(k)*.048*peso)
        alcanza(d,q,w,0,0,meta(13),w[13].q,meta(12))
        for(let j=11;j<=13;j++)pistas.get(brazo[j-10]).salida.set(q[j],4*i)
      }
    }
    for(const {pista,salida} of pistas.values())pista.values=salida
    huesos.forEach((b,i)=>b.quaternion.copy(inicial[i]))
  }
  raiz.updateMatrixWorld(true)
}
