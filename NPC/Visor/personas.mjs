import {parche,recogerPelo} from '../Cuerpo/malla.mjs'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
import * as anatomia from '../Cuerpo/cuerpo.mjs'
import {acabado,igualarPiel} from './luz.mjs'
import datos from 'datos'
const {Cuerpo,leeGlb}=anatomia
const V=T.Vector3
const pendientes=new Map()
window.recibir=(id,b)=>{
  const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(b):Uint8Array.from(atob(b),c=>c.charCodeAt(0))
  pendientes.get(id)(bytes.buffer)
  pendientes.delete(id)
}
export function binario(id){
  return new Promise((ok,error)=>{
    pendientes.set(id,ok)
    const s=document.createElement('script')
    s.src='Datos/'+id+'.js'
    s.onload=()=>s.remove()
    s.onerror=()=>error(Error('Falta '+s.src))
    document.head.append(s)
  })
}
export async function leer(id){
  const buffer=await binario(id)
  // El cuerpo lee las curvas directamente. Se evita duplicarlas en el mezclador de Three.
  const cargador=new GLTFLoader().register(p=>({name:'SinClips',beforeRoot(){p.json.animations=[]}}))
  return {modelo:(await cargador.parseAsync(buffer,'')).scene,buffer}
}
export function suelo(x,z){
  const d=Math.min(z-6.8,12.8-z)
  return d<=0?0:d>=.4?-.12:-.3*d*T.MathUtils.clamp((2-Math.abs(x-6))*2,0,1)
}
const asiento=Reflect.get(anatomia,'asientoDe')
export function sentar(orden){
  const s=orden.sitio
  orden.asiento=s?(asiento?asiento(orden,datos.calle):datos.calle.objetos.find(o=>o.id===s.objeto)?.sitios[s.indice]):null
}
const mapa=document.createElement('canvas')
mapa.width=mapa.height=64
const ctx=mapa.getContext('2d'),grad=ctx.createRadialGradient(32,32,1,32,32,32)
grad.addColorStop(0,'#000');grad.addColorStop(.52,'#0007');grad.addColorStop(1,'#0000')
ctx.fillStyle=grad;ctx.fillRect(0,0,64,64)
const mancha=new T.CanvasTexture(mapa)
function sombra(){
  const o=new T.Mesh(new T.PlaneGeometry(.31,.53),new T.MeshBasicMaterial({transparent:true,map:mancha,depthWrite:false}))
  o.rotation.x=-Math.PI/2
  return o
}
function accesorios(){
  const piezas={}
  for(const n of ['movil','vaso','libreta','boli','radio','banco'])piezas[n]=new T.Group()
  function pieza(n,g,color,x=0,y=0,z=0){
    const o=new T.Mesh(g,new T.MeshStandardMaterial({color,roughness:.43}))
    o.position.set(x,y,z);o.castShadow=true;piezas[n].add(o)
    return o
  }
  const caja=(n,a,b,c,color,...p)=>pieza(n,new RoundedBoxGeometry(a,b,c,2,n==='movil'?.003:n==='libreta'||n==='radio'?.002:.004),color,...p)
  caja('movil',.072,.148,.012,0x151b20)
  const pantalla=caja('movil',.065,.139,.001,0x316185,0,0,-.0056)
  piezas.movil.userData.pantalla=pantalla.material
  pantalla.material.emissive.set(0x235b75)
  // Al disparar las lentes quedan por encima de los dedos.
  const lentes=piezas.movil.userData.lentes=[]
  for(const y of [-.007,.007]){
    pieza('movil',new T.CylinderGeometry(.006,.006,.0007,24),0x637581,.022,y,.006).rotation.x=Math.PI/2
    pieza('movil',new T.CylinderGeometry(.0048,.0048,.0006,24),0x081223,.022,y,.0066).rotation.x=Math.PI/2
    lentes.push(...piezas.movil.children.slice(-2))
  }
  caja('movil',.016,.002,.001,0x0b141a,0,.059,-.006)
  const disparador=pieza('movil',new T.CylinderGeometry(.010,.010,.0004,32),0xf5f2e8,.008,-.051,-.0063)
  disparador.rotation.x=Math.PI/2
  piezas.movil.userData.disparador=disparador
  const teclas=piezas.movil.userData.teclas=[]
  for(let i=0;i<3;i++)for(let j=-3;j<=3;j++)teclas.push(caja('movil',.007,.008,.0003,0xafbec1,j*.0085,-.05+i*.011,-.0062))
  for(let i=0;i<2;i++)teclas.push(caja('movil',.043,.012,.0003,0xc0e5db,.007-.014*i,.023+i*.021,-.0062))
  pieza('vaso',new T.CylinderGeometry(.036,.036,.112,48),0xeac9a5)
  pieza('vaso',new T.CylinderGeometry(.0361,.0361,.05,48),0x943f20)
  pieza('vaso',new T.CylinderGeometry(.034,.034,.001,48),0x37201a,0,.056)
  pieza('vaso',new T.TorusGeometry(.035,.0013,8,48),0xf6e6c6,0,.055).rotation.x=Math.PI/2
  caja('libreta',.137,.18,.018,0x213847)
  caja('libreta',.131,.172,.002,0xffefd0,0,0,-.0081)
  for(let i=-4;i<=4;i++)caja('libreta',.112,.0006,.0003,0x849797,0,i*.016+.005,-.0092)
  const trazo=new T.BufferGeometry()
  trazo.setAttribute('position',new T.BufferAttribute(new Float32Array(512*3),3))
  const tinta=new T.LineSegments(trazo,new T.LineBasicMaterial({color:0x283454}))
  trazo.setDrawRange(0,0)
  tinta.frustumCulled=false
  piezas.libreta.add(tinta)
  piezas.libreta.userData.tinta=tinta
  pieza('boli',new T.CylinderGeometry(.005,.005,.13,20),0x143348)
  pieza('boli',new T.CylinderGeometry(.005,.0004,.012,20),0xe5b770,0,-.071)
  pieza('boli',new T.CylinderGeometry(.0051,.0051,.004,20),0xd6ac60,0,.052)
  caja('radio',.056,.082,.032,0x14191c)
  for(let i=0;i<6;i++)caja('radio',.039,.003,.001,0x39464d,0,.014-i*.007,.016)
  caja('radio',.009,.004,.001,0x86c97a,.014,.031,.016)
  caja('radio',.019,.008,.001,0x233440,-.008,.03,.016)
  for(let j=-1;j<2;j++)caja('banco',1,.055,.145,0xa7673e,0,.433,j*.16)
  for(let j of [-.38,.38])caja('banco',.06,.41,.38,0x384043,j,.205,0)
  return piezas
}
const posicion=(c,k)=>new V().fromArray(c.w[c.b[k]].p)
function colocar(c,piezas,n){
  for(const [k,o] of Object.entries(piezas)){
    const pose=c.objetos?.[k]
    o.visible=!!pose||k==='banco'&&c.zVisible!==undefined&&!!n?.startsWith('sentado')
    if(!pose)continue
    o.position.fromArray(pose.p)
    o.quaternion.fromArray(pose.q)
    if(k==='movil'){
      const {teclas,pantalla}=o.userData
      const foto=c.objetos.nombre==='hacer_una_foto'
      o.userData.disparador.visible=foto
      for(const [i,lente] of o.userData.lentes.entries())lente.position.y=(i<2?-.007:.007)+(foto?.049:0)

      const t=c.sujeta.tiempo
      pantalla.emissive.set(foto&&Math.abs(t%5-2.5)<.055?0x9abdbb:0x235b75)
      const escribe=c.objetos.nombre==='escribir_en_el_movil'
      for(const tecla of teclas)tecla.visible=escribe
      if(escribe){
        const presion=Math.max(0,-Math.sin(13*t+1.6*Math.sin(3.1*t)))
        teclas[16].material.emissive.setScalar(.36*presion)
      }
    }
    if(k==='libreta'){
      const {tinta}=o.userData
      const g=tinta.geometry,p=g.attributes.position
      const punta=new V(0,-.077,0).applyQuaternion(new T.Quaternion().fromArray(c.objetos.boli.q))
      punta.add(new V(...c.objetos.boli.p)).sub(o.position).applyQuaternion(o.quaternion.clone().invert())
      const fase=c.sujeta.tiempo%4.8
      if(tinta.estado!==c.sujeta||fase<tinta.fase){g.setDrawRange(0,0);tinta.anterior=null}
      tinta.estado=c.sujeta;tinta.fase=fase
      const anterior=tinta.anterior,i=g.drawRange.count
      if(c.objetos.escribe&&c.objetos.estable){
        if(anterior&&i+2<=p.count&&punta.distanceToSquared(anterior)<.00015){
          p.setXYZ(i,anterior.x,anterior.y,-.0096)
          p.setXYZ(i+1,punta.x,punta.y,-.0096)
          g.setDrawRange(0,i+2);p.needsUpdate=true
        }
        tinta.anterior=punta
      }else tinta.anterior=null
    }
  }
}
export async function vestir(p,i,escena){
  const raiz=new T.Group(),piezas=accesorios(),sombras=[sombra(),sombra()]
  escena.add(raiz,...sombras)
  raiz.add(...Object.values(piezas))
  const niveles=[],mapas={}
  async function nivel(j){
    const {modelo,buffer}=await leer(p.id+'_LOD'+j)
    if(!j){
      p.datos=leeGlb(buffer)
      p.motor=new Cuerpo(p.datos,{...p.cuerpo,semilla:13+i})
    }
    const huesos=[],caras=[],pelo=[]
    const tela=j?parche(leeGlb(buffer).malla,p.motor.medidas.altura):p.motor.medidas.camisa
    modelo.traverse(o=>{
      if(o.isBone)huesos[p.datos.huesos.findIndex(h=>h.nombre===o.userData.name||h.nombre.replaceAll(' ','_')===o.name)]=o
      if(!o.isMesh)return
      o.castShadow=o.receiveShadow=true;o.frustumCulled=false
      if(o.morphTargetDictionary)caras.push([o.morphTargetInfluences,Object.entries(o.morphTargetDictionary)])
      const m=o.material
      if(m.name==='Pelo'){
        const atributo=o.geometry.attributes.position
        pelo.push({atributo,original:atributo.clone(),peso:0})
      }
      for(const k of ['map','normalMap','roughnessMap','metalnessMap','aoMap']){
        const clave=m.name+k
        if(!m[k])continue
        if(mapas[clave]){m[k].dispose();m[k]=mapas[clave]}
        else mapas[clave]=m[k]
      }
      acabado(o)
    })
    igualarPiel(modelo)
    if(huesos.filter(Boolean).length!==p.datos.huesos.length)throw Error('Esqueleto distinto en '+p.id)
    const guia=new T.SkeletonHelper(modelo)
    guia.material.depthTest=false;guia.renderOrder=10;guia.visible=false
    escena.add(guia)
    modelo.visible=false
    raiz.add(modelo)
    niveles[j]={modelo,huesos,caras,guia,pelo,tela}
  }
  await nivel(0)
  p.prepararNivel=nivel
  const voz=document.createElement('div')
  voz.className='voz';voz.hidden=true
  document.querySelector('#voces').append(voz)
  Object.assign(p,{raiz,voz,niveles,sombras})
  p.mostrar=(c,distancia,n,guia=false)=>{
    raiz.visible=!!c
    // Histéresis para evitar alternancias en el umbral de distancia.
    const j=distancia>(p.lod===2?13:15)?2:distancia>(p.lod?6.6:7.6)?1:0
    p.lod=niveles[j]?j:0
    for(const a of niveles)if(a){
      a.modelo.visible=!!c&&a===niveles[p.lod]
      a.guia.visible=a.modelo.visible&&guia
    }
    sombras.forEach(o=>o.visible=!!c)
    if(!c)return
    raiz.position.set(c.x,c.y,c.zVisible??c.z);raiz.rotation.y=c.yaw
    const {huesos,caras,pelo,tela}=niveles[p.lod]
    c.parche=tela
    for(const mechon of pelo){
      const peso=c.objetos.pelo||0
      if(mechon.peso===peso)continue
      const {atributo,original}=mechon
      for(let i=0;i<original.count;i++){
        const v=[original.getX(i),original.getY(i),original.getZ(i)]
        atributo.setXYZ(i,...recogerPelo(v,c.medidas,peso))
      }
      atributo.needsUpdate=true
      mechon.peso=peso
    }
    huesos[0].position.fromArray(c.pel)
    huesos.forEach((h,i)=>h.quaternion.fromArray(c.q[i]))
    for(const [influencias,claves] of caras)for(const [nombre,k] of claves)influencias[k]=expresion(c,nombre)
    colocar(c,piezas,n)
    if(piezas.banco.visible)piezas.banco.position.z=3.9-c.z
    sombras.forEach((o,i)=>{
      const l=i?'R':'L'
      o.position.copy(posicion(c,l+' Foot')).lerp(posicion(c,l+' Toe0'),.5).applyQuaternion(raiz.quaternion).add(raiz.position)
      const y=c.enMarcha?0:suelo(o.position.x,o.position.z)
      o.material.opacity=T.MathUtils.clamp(.84-(o.position.y-y)*4,0,.65)
      o.position.y=y+.006;o.rotation.order='YXZ';o.rotation.y=c.yaw
    })
  }
}
// Reforzar la expresión que ya mezcla Cuerpo, sin modificar su estado ni
// sustituir los fonemas. Las cejas acompañan los acentos de cada frase.
function expresion(c,n){
  const v=c.cara[n]??0
  if(!c.habla)return v
  const a=c.ordenActual?.animo||c.orden?.animo||{}
  const alegria=a.alegria||0,miedo=a.miedo||0,enfado=a.enfado||0
  const acento=Math.min(1,(c.cara.abrir||0)*2.5)
  const peso=T.MathUtils.smoothstep(c.voz.t,0,.15)*T.MathUtils.smoothstep(c.voz.dura-c.voz.t,0,.2)
  let extra=0
  switch(n){
    case 'sonrisa':extra=alegria*(.16+.09*acento);break
    case 'cejas_altas':extra=(.16+.2*miedo)*acento*(1-enfado);break
    case 'cejas_bajas':extra=.34*enfado*(.6+acento);break
    case 'ojos_abiertos':extra=.2*miedo*(1-(c.cara.parpadeo||0));break
    case 'disgusto':extra=.3*enfado+.24*miedo;break
    case 'entornar':extra=.2*alegria+.15*enfado;break
    case 'labio_alto':extra=.21*enfado*acento;break
    case 'labios_anchos':extra=.16*alegria*acento;break
    case 'abrir':extra=v*(.16+.16*miedo+.25*enfado);break
  }
  return Math.min(1,v+extra*peso)
}
