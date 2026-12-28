import * as T from 'three'
import {Cuerpo} from '../Cuerpo/cuerpo.mjs'
import {contactos} from '../Cuerpo/contactos.mjs'
import {carga,clips,objetosEn,caraEn} from '../Accion/accion.mjs'
import * as modelos from '../Accion/objetos.mjs'
import datos from 'datos'

const grupos={Saltar:'Saltar y trepar',Golpear:'Pelear',Recibir:'Caer y levantarse',Arma:'Pistola'}
const derecho='directo_derecho',frontal='patada_frontal'
const modelosDeContacto={
  directo_izquierdo:derecho,gancho:derecho,gancho_ascendente:derecho,combinacion:derecho,codazo:derecho,
  rodillazo:frontal,patada_lateral:frontal,patada_circular:frontal,batazo_de_arriba:'batazo_lateral'
}
const V=T.Vector3,eje=new V(0,1,0),q=new T.Quaternion(),lim=T.MathUtils.clamp
function emparejar(tabla,nombre,con){
  const c=tabla[nombre],buscar=p=>p.con===con
  const exacta=c.pareja.find(buscar)
  if(exacta)return exacta
  if(c.pareja[0]?.escena)return {...c.pareja[0],con}
  // Si el golpe solo trae el impacto, trasladar el encaje de una respuesta
  // de la misma clase conservando el giro y el tiempo propio de la reacción.
  const base=tabla[modelosDeContacto[nombre]]
  if(!base)return null
  const par=base.pareja.find(buscar),a=base.impacto,b=c.impactos.at(-1)
  return {...par,con,aproximada:true,x:par.x+b.punto[0]-a.punto[0],z:par.z+b.punto[2]-a.punto[2],
    desfase:par.desfase+b.instante-a.instante,instante:b.instante}
}
function prepararObjetos(p){
  const grupo=new T.Group(),piezas={},detalles=[]
  for(const nombre of ['bate','pistola','funda','cargador','valla','muro','plataforma','esposas']){
    const objeto=piezas[nombre]=modelos[nombre](T)
    objeto.name=nombre;objeto.visible=false;grupo.add(objeto)
    objeto.traverse(m=>{
      if(!m.isMesh)return
      if(['muro','plataforma','valla'].includes(nombre))m.material.roughness=.84
      if(nombre==='pistola')m.material.roughness=.37
      // Costuras, estrías y vueltas del mango solo se leen de cerca.
      const {width,height}=m.geometry.parameters
      if(nombre==='funda'&&width<.002)detalles.push([m,3])
      if((nombre==='pistola'&&width<.002)||(nombre==='bate'&&height<.002))detalles.push([m,2])
    })
  }
  const fuego=new T.Group()
  fuego.position.set(0,.079,.141)
  piezas.pistola.add(fuego)
  const brasa=new T.MeshBasicMaterial({transparent:true,blending:T.AdditiveBlending,depthWrite:false})
  brasa.color.setRGB(7,2.1,.28)
  for(let i=0;i<7;i++){
    const r=i===0?.033:.014,h=i===0?.161:.079
    const cono=new T.Mesh(new T.ConeGeometry(r,h,7).translate(0,h/2,0),brasa)
    cono.rotation.order='ZXY';cono.rotation.set(i?1:Math.PI/2,0,i*Math.PI/3)
    fuego.add(cono)
  }
  grupo.visible=false;p.raiz.add(grupo)
  return {grupo,piezas,fuego,calidad(nivel){
    for(const [m,minimo] of detalles)m.visible=nivel>=minimo
  }}
}
export function iniciarAccion(buffer,personas,selector){
  carga(buffer)
  for(const p of personas){
    const c=new Cuerpo(p.datos)
    c.enMarcha=true
    const tabla=clips(p.id)
    p.accion={...prepararObjetos(p),c,tabla,limites:{}}
    for(const [n,pista] of Object.entries(tabla))p.accion.limites[n]=medir(p,pista)
  }
  let familia
  return datos.accion.map(({grupo,nombre,titulo})=>{
    grupo=grupos[grupo]||grupo
    if(familia?.label!==grupo){
      familia=document.createElement('optgroup');familia.label=grupo;selector.append(familia)
    }
    titulo=titulo.replace('atras','atrás')
    familia.append(new Option(titulo,nombre))
    const pista=personas[0].accion.tabla[nombre]
    return {nombre,titulo,grupo,duracion:pista.segundos,tienePareja:!!(pista.pareja.length||modelosDeContacto[nombre])}
  })
}
function colocar(p,pista,t){
  const {c,piezas,fuego}=p.accion
  for(const k in piezas)piezas[k].visible=false
  for(const dato of objetosEn(pista,t)){
    const o=piezas[dato.nombre]
    o.visible=true;o.position.fromArray(dato.posicion);o.quaternion.fromArray(dato.giro)
    if(dato.hueso!=null){
      const h=c.w[dato.hueso]
      q.fromArray(h.q)
      o.position.applyQuaternion(q).add(new V(...h.p))
      o.quaternion.premultiply(q)
    }
    if(dato.cierre)o.userData.cierra(dato.cierre,dato.aros)
  }
  const chispa=c.nombre==='disparar'?t-pista.impacto.instante:1
  fuego.visible=chispa>=-.0084&&chispa<.062
  if(fuego.visible)fuego.scale.setScalar(1-lim(chispa*13,0,.8))
}
function posar(p,pista,t){
  const {c}=p.accion
  c.t=lim(t,0,pista.segundos)
  c.muestra(pista,c.t,c.q,c.pel)
  c.fk()
  c.cara=caraEn(pista,c.t)
  const cierre=1-Math.abs((c.t+c.semilla%13*.14)%2.87-1.95)/.095
  c.cara.parpadeo=Math.max(c.cara.parpadeo||0,cierre)
  // Sin gesto ni agarre activo, contactos solo sitúa la radio en la camisa.
  contactos(c)
  colocar(p,pista,c.t)
}
const recorrido=new Set(['saltar_la_valla','saltar_corriendo','rodar_por_el_suelo','pasar_por_debajo','avanzar_agachado'])
// Dejar calculadas las envolventes antes de abrir el visor. Se conservan
// las coordenadas locales para poder cambiar de compañero y de ángulo.
const intervalos=24
function medir(p,pista){
  const {c}=p.accion,bate=pista.objetos.some(o=>o.nombre==='bate')
  return Array.from({length:intervalos+1},(_,i)=>{
    const t=pista.segundos*i/intervalos
    c.muestra(pista,t,c.q,c.pel);c.fk()
    const puntos=new Float32Array(3*(c.w.length+(bate?1:0)))
    for(let j=0;j<c.w.length;j++)puntos.set(c.w[j].p,j*3)
    if(bate){
      colocar(p,pista,t)
      const b=p.accion.piezas.bate
      new V(0,.669,0).applyQuaternion(b.quaternion).add(b.position).toArray(puntos,3*c.w.length)
    }
    return puntos
  })
}
function envolver(caja,parejas,viaja){
  const punto=new V()
  for(let i=0;i<=intervalos;i++){
    const centro=new V()
    if(viaja){
      for(const {p} of parejas){
        const c=p.ensayo,z=p.accion.limites[c.nombre][i][2]
        centro.add(punto.set(0,0,z).applyAxisAngle(eje,c.yaw)).add(punto.set(c.x,0,c.z))
      }
      centro.divideScalar(parejas.length)
    }else centro.x=4.7
    for(const {p,con} of parejas)for(const a of [p,con]){
      if(!a)continue
      const c=a.ensayo,fila=a.accion.limites[c.nombre][i]
      const cos=Math.cos(c.yaw),sen=Math.sin(c.yaw)
      for(let j=0;j<fila.length;j+=3){
        const x=fila[j],z=fila[j+2]
        caja.expandByPoint(punto.set(c.x+cos*x+sen*z,fila[j+1],c.z+cos*z-sen*x).sub(centro))
      }
    }
  }
  caja.min.y=Math.min(0,caja.min.y)
  caja.max.y+=.13
}
function angulo(n,grupo,pareja,plano){
  if(plano===2)return 0
  if(plano===3)return -1.08
  if(n==='asomarse_y_cubrirse')return -1.98
  if(n==='trepar_un_muro'||n==='descolgarse')return 2.43
  if(plano===1||pareja)return 1.57
  if(grupo==='Saltar y trepar')return n==='saltar_desde_alto'?1.22:1.39
  if(grupo==='Pistola'||grupo==='Bate')return -1
  if(grupo==='Pelear'||grupo==='Caer y levantarse')return 1.05
  return .24
}
function punto(c,v){
  return v.applyAxisAngle(eje,c.yaw).add(new V(c.x,0,c.z))
}
function seguimiento(c,plano){
  if(plano===2)return punto(c,new V(...c.w[c.b.Head].p).addScaledVector(eje,.075))
  return punto(c,new V(...c.w[c.b['R Hand']].p))
}
export function montar(personas,principal,ficha,otro,doble,plano){
  const {nombre,grupo}=ficha
  const parejas=[],actores=[],viaja=recorrido.has(nombre)
  const giro=Math.PI/2-angulo(nombre,grupo,!!otro,plano)
  const libres=personas.filter(p=>p!==principal&&p!==otro)
  const segundo=libres.find(p=>p.sexo!==principal.sexo)
  const muro=['trepar_un_muro','descolgarse','asomarse_y_cubrirse'].includes(nombre)
  const distancia=otro?3.7:muro?3.9:nombre==='saltar_la_valla'?3:grupo==='Bate'?2.65:2.08
  function añadir(p,con,lado){
    const tabla=p.accion.tabla,pista=tabla[nombre],par=con&&emparejar(tabla,nombre,con.id)
    const respuesta=par&&con.accion.tabla[par.nombre]
    const origen=new V(4.7,0,lado*distancia/2)
    if(par)origen.sub(new V(par.x,0,par.z).applyAxisAngle(eje,giro).multiplyScalar(.5))
    function situar(a,n,v,yaw){
      const c=a.ensayo=a.accion.c
      Object.assign(c,{x:v.x,z:v.z,yaw,nombre:n})
      actores.push(a)
    }
    situar(p,nombre,origen,giro)
    if(par)situar(con,par.nombre,new V(par.x,0,par.z).applyAxisAngle(eje,giro).add(origen),giro+par.giro)
    const duracion=Math.max(pista.segundos,par?respuesta.segundos+par.desfase:0)
    const instante=par?.instante??pista.impacto?.instante??pista.segundos*.5
    parejas.push({p,pista,con,par,respuesta,duracion,instante})
  }
  for(const p of personas)p.ensayo=null
  añadir(principal,otro,+doble)
  if(doble)añadir(segundo,otro&&libres.find(p=>p!==segundo),-1)
  const {duracion,instante}=parejas[0]
  let tiempo=0
  function avanzar(dt){
    tiempo=(tiempo+dt)%(duracion+.5)
    const t=lim(tiempo-.3,0,duracion)
    for(const a of parejas){
      // Alinear los impactos al comparar sin cambiar el desfase interno.
      const u=t<instante?t*a.instante/instante:a.instante+(t-instante)*(a.duracion-a.instante)/(duracion-instante)
      posar(a.p,a.pista,u)
      if(a.par)posar(a.con,a.respuesta,u-a.par.desfase)
    }
  }
  // Coordenadas de cámara sobre la acera despejada. Un travelling solo
  // desplaza la cámara, nunca corrige la pelvis ni los apoyos de la toma.
  const detalle=plano>=2
  function objetivo(){
    const v=new V()
    for(const {p} of parejas){
      const c=p.ensayo
      if(detalle)v.add(seguimiento(c,plano))
      else if(viaja)v.add(punto(c,new V(0,0,c.pel[2])))
      else v.add(new V(4.7,0,0))
    }
    return v.multiplyScalar(1/parejas.length)
  }
  const caja=new T.Box3()
  if(!detalle)envolver(caja,parejas,viaja)
  function encuadrar(camara,centro,rect){
    const ancho=innerWidth,alto=innerHeight,movil=ancho<=620
    const izq=movil||!rect.width?0:rect.right+8,arriba=rect.width?Math.min(74,alto*.15):0
    const abajo=rect.width?(movil?alto-rect.top+4:Math.min(80,alto*.19)):0
    camara.setViewOffset(ancho,alto,-izq/2,(abajo-arriba)/2,ancho,alto)
    centro.copy(objetivo())
    const pendiente=Math.tan(camara.fov*Math.PI/360)
    const vertical=pendiente*(alto-arriba-abajo)/alto,horizontal=pendiente*(ancho-izq)/alto
    let d
    if(detalle){
      const margen=plano===2?.29:grupo==='Pistola'?.29:.4
      d=margen/vertical+.16
      for(const {p} of parejas){
        const v=seguimiento(p.ensayo,plano).sub(centro)
        d=Math.max(d,v.x+Math.max((Math.abs(v.z)+margen)/horizontal,(Math.abs(v.y)+margen)/vertical)+.14)
      }
    }else{
      const tam=caja.getSize(new V())
      centro.add(caja.getCenter(new V()))
      d=Math.max((tam.z/2+.24)/horizontal,(tam.y/2+.13)/vertical)+tam.x*.5
    }
    camara.position.copy(centro).add(new V(d,.09*d,0))
    camara.lookAt(centro);camara.updateMatrixWorld()
  }
  tiempo=.3;avanzar(0)
  return {nombre,actores,parejas,duracion,instante,avanzar,encuadrar,
    get tiempo(){return lim(tiempo-.3,0,duracion)},
    get luz(){return T.MathUtils.smoothstep(tiempo,.1,.3)*(1-T.MathUtils.smoothstep(tiempo,duracion+.3,duracion+.5))}}
}
