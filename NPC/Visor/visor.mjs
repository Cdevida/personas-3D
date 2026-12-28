import {AGARRES} from '../Cuerpo/cuerpo.mjs'
import {barrio,paseo} from './barrio.mjs'
import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {crearMundo} from '../Cerebro/cerebro.mjs'
import {iluminar,superficie} from './luz.mjs'
import {iniciarAccion,montar} from './acciones.mjs'
import {binario,leer,vestir,sentar,suelo} from './personas.mjs'
import {llenar,preparar,ensayar} from './catalogo.mjs'
import datos from 'datos'
const $=s=>document.querySelector(s),V=T.Vector3,acotar=T.MathUtils.clamp
const {calle,ids}=datos
const perfiles=[
  ['Mateo',34,.78,.9,.9,.54,.53,1,3.55],
  ['Lucía',29,.86,.54,.34,.92,.6,3,3.55],
  ['Ramón',52,.81,.65,.82,.65,.99,-2.61,3.55],
  ['Carmen',41,.21,.87,.18,.98,.3,-.62,4.45]
]
const mundo=crearMundo({calle,semilla:53,personas:perfiles.map(([nombre,edad,valentia,sociabilidad,paciencia,curiosidad,autoridad,x,z],i)=>({
  id:ids[i],nombre,edad,sexo:i%2?'m':'h',oficio:i===3?'vecina':'policia',rango:i===2?'oficial':undefined,
  x,z,yaw:[.31,-.36,1.3,-.48][i],rasgos:{valentia,sociabilidad,paciencia,curiosidad,autoridad}
}))})
const personas=mundo.personas
const escena=new T.Scene(),camara=new T.PerspectiveCamera(39,innerWidth/innerHeight,.04,150)
const vista=$('#vista'),orbita=new OrbitControls(camara,vista)
orbita.minDistance=.32;orbita.maxDistance=30;orbita.maxPolarAngle=Math.PI*.524
const centro=orbita.target
const {dibujar,ajustar,motor,precalentar,fundir}=iluminar(escena,camara,vista)
const plaza=new T.Group()
let avenida,apertura=0
let modo='Calle',angulo=0,plano=0,elegida=null,seguir=false,tiempo=0,cine=0,toma=0,llueve=false
let actores=[],doble=false,guia=false,pausa=false,velocidad=1,nivel=2,manual=false
const selector=$('#clip'),quien=$('#quien'),calidad=$('#calidad')
const teclas=new Set(),palanca=new T.Vector2()
let giro=0,inclinacion=0,actitud='normal',aviso
function marcar(id,i){[...$(id).children].forEach((b,j)=>b.classList.toggle('activo',i===j))}
function botones(id,f){[...$(id).children].forEach((b,i)=>b.onclick=()=>f(i,b))}
orbita.addEventListener('start',()=>apertura=0)
function inicio(){
  centro.set(-.38,1.07,3.7)
  camara.position.set(-2.18,1.43,9.35)
  orbita.update()
}
function ajustarVista(){
  camara.aspect=innerWidth/innerHeight
  camara.fov=camara.aspect<1?55:39
  camara.clearViewOffset()
  if(modo==='Movimientos'){
    const dx=innerWidth>620?Math.min(innerWidth*.16,138):0,dy=innerWidth<=620?-91:0
    camara.setViewOffset(innerWidth,innerHeight,-dx,-dy,innerWidth,innerHeight)
  }
  camara.updateProjectionMatrix()
  ajustar(nivel)
}
function camaraDe(i){
  marcar('#camaras',i);angulo=i;cine=toma=apertura=0;seguir=false
  $('#seguir').textContent='Seguir'
  $('#pie').hidden=i!==2
  $('#aviso').hidden=true
  orbita.enabled=i===0
  mundo.visitante=i===2?{x:1,z:6.25,yaw:Math.PI,vx:0,vz:0,actitud}:null
  giro=inclinacion=0
  if(i===0)inicio()
  if(i===2)setTimeout(()=>$('#ayuda').hidden=true,6500)
}
function seleccionar(p){
  elegida=p
  $('#ficha').hidden=!p
  if(!p){seguir=false;$('#seguir').textContent='Seguir';return}
  $('#nombre').textContent=p.nombre
  $('#oficio').textContent=['Agente','Agente','Oficial','Vecina'][personas.indexOf(p)]+' · '+p.edad+' años'
  $('#explica').textContent=p.explica
}
const listaAccion=$('#clipAccion'),acompañante=$('#con'),panel=$('#catalogo')
let tomaAccion=null,conPareja=true,planoAnterior=0
function familia(es){
  if(es===!!tomaAccion)return
  marcar('#familia',+es)
  panel.classList.toggle('accion',es)
  listaAccion.hidden=!es;selector.hidden=es
  if(es)planoAnterior=plano
  else{
    tomaAccion=null;$('#reparto').hidden=true
    plano=planoAnterior;marcar('#planos',plano)
    ajustarVista()
  }
}
function accion(nombre,{pareja=true,con}={}){
  const ficha=visor.movimientosAccion.find(f=>f.nombre===nombre)
  if(!ficha)throw Error('Acción desconocida '+nombre)
  if(modo==='Calle')ir('Movimientos',true)
  if(!manual)fundir()
  familia(true)
  listaAccion.value=nombre
  conPareja=pareja
  const p=personas[+quien.value]
  for(const f of visor.movimientosAccion)f.duracion=p.accion.tabla[f.nombre].segundos
  const otro=personas.find((a,i)=>a!==p&&(a.id===con||a.nombre===con||i===con))||
    personas.find(a=>a.sexo!==p.sexo)
  acompañante.replaceChildren(...personas.filter(a=>a!==p).map(a=>new Option(a.nombre,a.id)))
  acompañante.value=otro.id
  acompañante.disabled=!pareja
  $('#reparto').hidden=!ficha.tienePareja
  $('#pareja').textContent=pareja?'Con pareja':'Solo'
  $('#pareja').classList.toggle('activo',pareja)
  plano=0;marcar('#planos',0)
  $('#planos').children[0].textContent='Auto'
  tomaAccion=montar(personas,p,ficha,pareja&&ficha.tienePareja?otro:null,doble,plano)
  actores=tomaAccion.actores
}
function actualizar(){
  if(tomaAccion)accion(listaAccion.value,{pareja:conPareja,con:acompañante.value})
  else reproducir(selector.value)
}
botones('#familia',i=>i?accion(listaAccion.value):reproducir(selector.value))
listaAccion.onchange=()=>accion(listaAccion.value,{con:acompañante.value})
acompañante.onchange=actualizar
$('#pareja').onclick=()=>accion(listaAccion.value,{pareja:!conPareja,con:acompañante.value})
function reproducir(n){
  if(tomaAccion){
    if(!manual)fundir()
    familia(false);$('#planos').children[0].textContent='Frente'
  }
  if(AGARRES[n]&&plano===2&&!AGARRES[actores[0]?.ensayo?.nombre])cambiarPlano('frente')
  selector.value=n
  if(!selector.value)throw Error('Movimiento desconocido '+n)
  actores=preparar(personas,+quien.value,doble,n)
  ensayar(actores,0)
}
function ir(m,desdeAccion=false){
  modo=m.toLowerCase()==='calle'?'Calle':'Movimientos'
  const es=modo==='Calle'
  if(es&&tomaAccion){
    if(!manual)fundir()
    familia(false);$('#planos').children[0].textContent='Frente'
  }
  marcar('#modos',es?0:1)
  $('#calle').hidden=!es;$('#movimientos').hidden=es
  seleccionar(null);camaraDe(0);ajustarVista()
  if(!es){orbita.enabled=false;if(!desdeAccion)actualizar()}
}
function pausar(b){
  pausa=b;$('#pausa').textContent=b?'▶':'Ⅱ'
  $('#pausa').ariaLabel=b?'Reproducir':'Pausa'
}
function comparar(b){
  doble=b;$('#comparar').classList.toggle('activo',b);actualizar()
}
function hablar(tema){return mundo.hablar(elegida.id,tema)}
function suceso(i,b){
  const tipo=['ruido','golpe','robo','lluvia','escampa'][i]
  const p=mundo.visitante||elegida?.cuerpo||centro
  mundo.suceso({tipo,x:p.x,z:p.z,fuerza:i>=3?5:1.3,autor:mundo.visitante&&i<3?'visitante':null})
  if(i>=3)llueve=i===3
  marcar('#sucesos',llueve?3:-1)
  if(angulo!==2){
    $('#aviso').hidden=false;$('#aviso').textContent=['Se oye un ruido','Ha sonado un golpe','Alguien ha visto un robo','Empieza a llover','Deja de llover'][i]
    clearTimeout(aviso);aviso=setTimeout(()=>$('#aviso').hidden=true,1800)
  }
}
botones('#modos',(_,b)=>ir(b.textContent))
botones('#camaras',camaraDe)
botones('#sucesos',suceso)
botones('#actitudes',i=>{actitud=['normal','saludo','amenaza','manosArriba'][i];marcar('#actitudes',i)})
botones('#temas',i=>hablar(['hola','que_haces','has_visto_algo','adios'][i]))
function cambiarPlano(nombre){
  const i=nombre.toLowerCase()==='auto'?0:['frente','lado','cara','manos'].indexOf(nombre.toLowerCase())
  if(i<0)throw Error('Plano desconocido '+nombre)
  plano=i;marcar('#planos',i)
  if(tomaAccion){
    const t=tomaAccion.tiempo
    const {p,con}=tomaAccion.parejas[0]
    tomaAccion=montar(personas,p,visor.movimientosAccion.find(f=>f.nombre===tomaAccion.nombre),con,doble,plano)
    actores=tomaAccion.actores;tomaAccion.avanzar(t)
  }
}
botones('#planos',(i,b)=>cambiarPlano(b.textContent))
$('#cerrar').onclick=()=>seleccionar(null)
$('#seguir').onclick=()=>{
  if(angulo!==0)camaraDe(0)
  apertura=0
  seguir=!seguir
  $('#seguir').textContent=seguir?'Soltar':'Seguir'
  if(seguir){
    const c=elegida.motor
    centro.set(c.x,c.y+1.15,c.z)
    camara.position.copy(centro).add(new V(Math.sin(c.yaw+.38)*3.3,.28,Math.cos(c.yaw+.38)*3.3))
  }
}
$('#pantalla').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{$('#pantalla').hidden=true}}
calidad.onchange=()=>{maximoAuto=3;cuenta=lentas=duracion=0;nivel=+calidad.value||2;ajustarVista();cambios=4}
selector.onchange=quien.onchange=actualizar
$('#comparar').onclick=()=>comparar(!doble)
$('#huesos').onclick=()=>$('#huesos').classList.toggle('activo',guia=!guia)
$('#pausa').onclick=()=>pausar(!pausa)
$('#paso').onclick=()=>{pausar(true);avanzar(1/60)}
$('#velocidad').oninput=e=>{velocidad=+e.target.value;$('output').value=velocidad.toLocaleString('es-ES')+' ×'}
addEventListener('keydown',e=>teclas.add(e.code))
addEventListener('keyup',e=>teclas.delete(e.code))
addEventListener('blur',()=>teclas.clear())
addEventListener('resize',ajustarVista)
let pulsacion
vista.addEventListener('pointerdown',e=>{
  pulsacion={x:e.clientX,y:e.clientY}
  if(angulo===2)vista.setPointerCapture(e.pointerId)
})
vista.addEventListener('pointermove',e=>{
  if(angulo===2&&e.buttons){
    giro-=e.movementX*.005;inclinacion=acotar(inclinacion-e.movementY*.005,-1.3,1.3)
  }
})
vista.addEventListener('pointerup',e=>{
  if(modo!=='Calle'||!pulsacion||Math.hypot(e.clientX-pulsacion.x,e.clientY-pulsacion.y)>6)return
  const rayo=new T.Raycaster()
  rayo.setFromCamera({x:e.clientX/innerWidth*2-1,y:1-e.clientY/innerHeight*2},camara)
  let cercana=null,min=Infinity
  for(const p of personas){
    const caja=new T.Box3().setFromCenterAndSize(p.raiz.position.clone().add(new V(0,.9,0)),new V(.72,1.85,.62))
    const punto=rayo.ray.intersectBox(caja,new V())
    if(punto&&punto.distanceTo(camara.position)<min){min=punto.distanceTo(camara.position);cercana=p}
  }
  seleccionar(cercana)
})
const mando=$('#palanca')
mando.onpointerdown=e=>{mando.setPointerCapture(e.pointerId);mando.onpointermove(e)}
mando.onpointermove=e=>{
  if(!mando.hasPointerCapture(e.pointerId))return
  const r=mando.getBoundingClientRect()
  palanca.set((e.clientX-r.left-45)/35,(e.clientY-r.top-45)/35).clampLength(0,1)
  mando.firstChild.style.transform='translate('+palanca.x*28+'px,'+palanca.y*28+'px)'
}
mando.onlostpointercapture=()=>{palanca.set(0,0);mando.firstChild.style.transform=''}
function libre(x,z){
  const l=calle.limites
  if(x<l.minX+.3||x>l.maxX-.3||z<l.minZ+.3||z>l.maxZ-.3)return false
  return !calle.obstaculos.some(o=>{
    const a=x-o.x,b=z-o.z,c=Math.cos(o.yaw||0),s=Math.sin(o.yaw||0)
    return o.radio?Math.hypot(a,b)<o.radio+.24:Math.abs(a*c-b*s)<o.ancho/2+.24&&Math.abs(a*s+b*c)<o.fondo/2+.24
  })
}
function pasear(dt,v){
  const corre=teclas.has('ShiftLeft')||teclas.has('ShiftRight')||palanca.length()>.95
  const k=n=>+teclas.has('Key'+n)
  const d=new T.Vector2(k('D')-k('A')+palanca.x,k('S')-k('W')+palanca.y).clampLength(0,1).multiplyScalar(corre?4.6:1.65)
  d.rotateAround(new T.Vector2(),-giro)
  v.vx=libre(v.x+d.x*dt,v.z)?d.x:0
  v.x+=v.vx*dt
  v.vz=libre(v.x,v.z+d.y*dt)?d.y:0
  v.z+=v.vz*dt;v.yaw=giro+Math.PI;v.actitud=corre&&d.length()?'corre':actitud
}
const contexto={suelo,ojos(id){
  const c=personas.find(p=>p.id===id)?.motor
  return c?{x:c.x,y:c.y+c.w[c.b.Head].p[1]+.08,z:c.z}:null
}}
function avanzar(dt){
  if(tomaAccion){tomaAccion.avanzar(dt);return}
  if(modo==='Movimientos'){ensayar(actores,dt);return}
  if(mundo.visitante)pasear(dt,mundo.visitante)
  tiempo+=dt;mundo.paso(dt)
  for(const p of personas){
    sentar(p.orden)
    if(p.orden.asiento)p.banco=p.orden.asiento
    const banco=p.banco
    contexto.libre=(x,z)=>(libre(x,z)||(banco&&Math.hypot(x-banco.x,z-banco.z)<.72))&&personas.every(q=>q===p||Math.hypot(x-q.motor.x,z-q.motor.z)>.41)
    p.motor.ordenActual=p.orden
    p.motor.paso(dt,p.orden,contexto)
    if(banco&&Math.hypot(p.motor.x-banco.x,p.motor.z-banco.z)>1.2)p.banco=null
    Object.assign(p.cuerpo,p.motor.informe())
  }
}
let protagonista,encuadre,azimut,giroPlano
function cineAutomatico(dt){
  cine-=dt
  const marcha=p=>p.motor.v>.45
  if(cine<=0||(encuadre==='pies'&&!marcha(protagonista))){
    encuadre=['cara','pies','grupo'][toma++%3]
    if(encuadre==='pies'&&!personas.some(marcha)){encuadre='grupo';toma++}
    protagonista=encuadre==='pies'?personas.filter(marcha).sort((a,b)=>b.motor.v-a.motor.v)[0]:
      personas.find(p=>p.orden.habla)||personas[Math.floor(toma/3)%4]
    cine=encuadre==='pies'?2.8:encuadre==='cara'?4.1:5.8
    azimut=protagonista.motor.yaw
    giroPlano=0
  }
  const c=protagonista.motor
  azimut+=Math.atan2(Math.sin(c.yaw-azimut),Math.cos(c.yaw-azimut))*(1-Math.exp(-dt*5))
  const cara=encuadre==='cara',pies=encuadre==='pies'
  let d=cara?.92:pies?1.95:5.4
  let a=azimut+(cara?.21:pies?1.26:.58)+.03*cine
  if(cara){
    centro.fromArray(c.w[c.b.Head].p).applyAxisAngle(ejeY,c.yaw).add(desplazamiento.set(c.x,c.y+.058,c.z))
  }else if(pies)centro.set(c.x,c.y+.38,c.z)
  else{
    const conjunto=personas.filter(p=>Math.hypot(p.motor.x-c.x,p.motor.z-c.z)<8)
    centro.set(0,1.05,0)
    for(const {motor:m} of conjunto){
      centro.x+=m.x/conjunto.length
      centro.z+=m.z/conjunto.length
    }
    const radio=Math.max(...conjunto.map(p=>Math.hypot(p.motor.x-centro.x,p.motor.z-centro.z)))
    d=Math.max(5,1.9*radio/Math.min(1,camara.aspect)+2)
    a=.28+.035*cine
  }
  const alto=cara?centro.y+.025:pies?c.y+.29:2.55
  // Buscar una visual libre antes de acercar la cámara.
  for(const giro of [giroPlano,0,.45,-.45,.95,-.95,1.6,-1.6,Math.PI]){
    let paso=.35
    for(;paso<=d;paso+=.18){
      const x=centro.x+paso*Math.sin(a+giro),z=centro.z+paso*Math.cos(a+giro)
      if(!libre(x,z))break
    }
    if(paso<=d)continue
    // En grupo comprobar también las visuales laterales para evitar
    // que una farola tape a quien está en un extremo del plano.
    const cx=centro.x+d*Math.sin(a+giro),cz=centro.z+d*Math.cos(a+giro)
    const tapado=!cara&&!pies&&personas.some(({motor:m})=>{
      if(Math.hypot(m.x-centro.x,m.z-centro.z)>d)return false
      return calle.obstaculos.some(o=>{
        if(o.alto<1.6)return false
        const dx=cx-m.x,dz=cz-m.z
        const t=acotar(((o.x-m.x)*dx+(o.z-m.z)*dz)/(dx*dx+dz*dz||1),0,1)
        return Math.hypot(m.x+t*dx-o.x,m.z+t*dz-o.z)<(o.radio||Math.min(o.ancho,o.fondo)/2)+.18
      })
    })
    if(!tapado){giroPlano=giro;a+=giro;break}
  }
  camara.position.set(centro.x+Math.sin(a)*d,alto,centro.z+Math.cos(a)*d)
  camara.lookAt(centro)
}
const ejeY=new V(0,1,0),desplazamiento=new V()

function encuadrar(dt){
  if(tomaAccion){
    avenida.visible=true;avenida.position.z=0;plaza.visible=false
    tomaAccion.encuadrar(camara,centro,panel.getBoundingClientRect())
    return
  }
  avenida.visible=modo==='Movimientos'&&actores[0].ensayo.enMarcha
  plaza.visible=!avenida.visible
  if(avenida.visible)avenida.position.z=40*Math.round(actores[0].ensayo.z/40)
  if(modo==='Movimientos'){
    const c=actores[0].ensayo,cara=plano===2,lado=plano===1
    centro.set((c.x+actores.at(-1).ensayo.x)/2,.93,c.zVisible)
    const accion=AGARRES[selector.value]
    if(accion&&plano!==2){
      const manos=plano===3
      centro.setScalar(0)
      for(const {ensayo:a} of actores){
        const p=manos&&(a.objetos[accion.objeto]?.p??a.w[a.b['R Hand']].p)
        centro.add(p?new V(...p):new V(0,(a.pel[1]+a.w[a.b.Head].p[1]+.23)*.5,.09))
        centro.add(new V(a.x,a.y,a.zVisible))
      }
      centro.divideScalar(actores.length)
      const d=Math.max(manos?.63:1.75,(doble?2.36:manos?.54:1.15)/camara.aspect,doble?1.86:0)
      const escribir=manos&&selector.value==='escribir_en_el_movil'
      const angulo=lado?(doble?-1.07:-Math.PI/2):escribir?-2.25:manos?(selector.value==='llamar_por_telefono'?-.91:-.64):0
      const altura=escribir?1.12:manos?(selector.value==='tomar_nota'?.83:.22):selector.value==='hacer_una_foto'&&!lado?.31:.08
      camara.position.set(Math.sin(angulo),altura,Math.cos(angulo)).normalize().multiplyScalar(d).add(centro)
    }else{
      if(cara){
        centro.set(0,0,0)
        for(const {ensayo:a} of actores)centro.add(new V().fromArray(a.w[a.b.Head].p).add(new V(a.x,.069,a.zVisible)))
        centro.divideScalar(actores.length)
      }
      const d=cara?(doble?Math.max(1.75,2.6/camara.aspect):.69):Math.max(camara.aspect<1?3.3:4.01,(doble?2.45:1.55)/camara.aspect)
      camara.position.copy(centro).add(lado?new V(d,.13,doble?d*.66:0):new V(0,cara?.018:.11,d))
    }
    camara.lookAt(centro)
  }else if(angulo===2){
    const {x,z}=mundo.visitante
    camara.position.set(x,suelo(x,z)+1.62,z)
    camara.rotation.set(inclinacion,giro,0,'YXZ')
    centro.copy(camara.position).addScaledVector(camara.getWorldDirection(new V()),5)
  }else if(angulo===1){
    cineAutomatico(dt)
  }else{
    if(apertura>0){
      apertura=Math.max(0,apertura-dt)
      const u=T.MathUtils.smoothstep(5-apertura,1.2,5)
      centro.set(.13-.51*u+.84*(1-u)*T.MathUtils.smoothstep(1.28-camara.aspect,0,.52),1.33-.26*u,3.98-.28*u)
      camara.position.set(.71-2.89*u,1.51-.08*u,6.8+2.55*u)
    }
    if(seguir&&elegida){
      const c=elegida.motor
      const delta=new V(c.x,c.y+(c.informe().sentado?.83:1.13),c.z).sub(centro)
      centro.add(delta);camara.position.add(delta)
    }
    camara.position.y=Math.max(.12,camara.position.y)
    orbita.update()
  }
  camara.updateMatrixWorld()
}
function pintar(dt=0){
  encuadrar(dt)
  const calle=modo==='Calle'
  const rotulos=[]
  for(const p of personas){
    const c=calle?p.motor:p.ensayo
    const distancia=c?Math.hypot(c.x-camara.position.x,(c.zVisible??c.z)-camara.position.z):0
    p.accion.grupo.visible=!!tomaAccion&&!!c
    if(p.accion.grupo.visible)p.accion.calidad(nivel)
    p.mostrar(c,distancia,calle?(c.gesto?.visto?c.gesto.nombre:null):tomaAccion?.nombre??selector.value,!calle&&guia)
    const texto=calle&&p.orden.habla?.texto
    if(!texto){if(!p.voz.hidden)p.voz.hidden=true;continue}
    if(texto){
      const a=new V(c.x,c.y+c.w[c.b.Head].p[1]+.32,c.z).project(camara)
      if(Math.abs(a.x)<1&&Math.abs(a.z)<1&&a.y>-.95){
        p.voz.hidden=false;if(p.voz.textContent!==texto)p.voz.textContent=texto
        const compacto=innerHeight<=440
        const margen=compacto?Math.min(116,innerWidth*.24):Math.min(155,innerWidth*.33)
        p.voz.style.left=acotar((1+a.x)*innerWidth/2,margen,innerWidth-margen)+'px'
        let y=Math.max(compacto?72:122,(1-a.y)*innerHeight/2)
        const x=parseFloat(p.voz.style.left)
        for(const r of rotulos)if(Math.abs(r.x-x)<(compacto?2*margen:260)&&Math.abs(r.y-y)<65)y=r.y>182?r.y-62:r.y+62
        rotulos.push({x,y})
        p.voz.style.top=y+'px'
      }else p.voz.hidden=true
    }
  }
  if(elegida&&$('#explica').textContent!==elegida.explica)$('#explica').textContent=elegida.explica
  dibujar(dt,centro,calle&&llueve,avenida.visible,tomaAccion?.luz)
}
// Historial circular de los últimos diez segundos a 120 Hz.
// Las estadísticas se calculan bajo demanda, fuera del camino de dibujo.
const capacidad=1200
const intervalos=new Float32Array(capacidad),pasosCPU=new Float32Array(capacidad),envios=new Float32Array(capacidad)
const marcas=new Uint8Array(capacidad),nivelesUsados=new Uint8Array(capacidad)
let escritos=0,cambios=0,firmas=0,programas=0,anterior=0,cuenta=0,duracion=0,lentas=0
let maximoAuto=3
function registro(){
  const n=Math.min(escritos,capacidad)
  if(!n)return {fotogramas:0}
  const resumen=datos=>{
    const copia=datos.slice(0,n).sort()
    return {mediana:copia[n>>1],p99:copia[Math.ceil(.99*n)-1],maximo:copia[n-1]}
  }
  const lentos=[]
  for(let i=escritos-1;i>=escritos-n;i--){
    const k=i%capacidad
    if(intervalos[k]>=40)lentos.push({ms:intervalos[k],simulacion:pasosCPU[k],envio:envios[k],
      cambioLOD:!!(marcas[k]&1),programaNuevo:!!(marcas[k]&2),ajuste:!!(marcas[k]&4),calidad:nivelesUsados[k]})
  }
  return {fotogramas:n,intervalo:resumen(intervalos),simulacion:resumen(pasosCPU),envio:resumen(envios),lentos}
}
function registrar(real,simulacion,envio){
  const k=escritos++%capacidad
  intervalos[k]=real*1000
  pasosCPU[k]=simulacion
  envios[k]=envio
  nivelesUsados[k]=nivel
  const firma=personas[0].lod+4*personas[1].lod+16*personas[2].lod+64*personas[3].lod
  const cantidad=motor.info.programs.length
  marcas[k]=cambios|(firma!==firmas?1:0)|(cantidad!==programas?2:0)
  cambios=0;firmas=firma;programas=cantidad
  cuenta++;duracion+=real
  if(real>1/53)lentas++
  if(duracion<2)return
  visor.ips=cuenta/duracion
  if(!+calidad.value){
    // Una vez fallada una calidad no volver a probarla cada pocos segundos.
    let nuevo=nivel
    if(nivel>1&&(lentas>cuenta*.23||visor.ips<48)){
      nuevo--
      maximoAuto=nuevo
    }else if(nivel<maximoAuto&&visor.ips>57&&lentas<cuenta*.08)nuevo++
    if(nuevo!==nivel){nivel=nuevo;ajustarVista();cambios=4}
  }
  cuenta=duracion=lentas=0
}
document.addEventListener('visibilitychange',()=>{anterior=cuenta=duracion=lentas=0})
let ultimoCPU=0,ultimoEnvio=0
function bucle(ahora){
  if(manual)return
  const real=anterior?(ahora-anterior)/1000:1/60
  if(anterior&&!document.hidden)registrar(real,ultimoCPU,ultimoEnvio)
  anterior=ahora
  const inicio=performance.now(),dt=Math.min(.14,real)
  const tramo=modo==='Calle'?dt:pausa?0:dt*velocidad
  const pasos=Math.ceil(tramo*60)
  for(let i=0;i<pasos;i++)avanzar(tramo/pasos)
  const envio=performance.now()
  pintar(dt)
  ultimoCPU=envio-inicio;ultimoEnvio=performance.now()-envio
  requestAnimationFrame(bucle)
}
const visor=window.visor={accion,get tomaAccion(){return tomaAccion},plano:cambiarPlano,registro,mundo,personas,camara,escena,motor,calle,ips:0,ir,seleccionar,hablar,reproducir,comparar,avanzar,pintar,
  get encuadre(){return encuadre},get modo(){return modo},get actores(){return actores},get tiempo(){return tiempo},get nivel(){return nivel},
  detener(){manual=true},reanudar(){if(manual){manual=false;anterior=0;requestAnimationFrame(bucle)}}}
async function cargar(){
  const opciones=new URLSearchParams(location.search)
  manual=opciones.has('manual')
  calidad.value=opciones.get('calidad')||'0';calidad.onchange()
  const {modelo}=await leer('Calle')
  modelo.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;superficie(o)}})
  avenida=paseo(modelo)
  plaza.add(modelo)
  barrio(plaza)
  escena.add(plaza,avenida)
  camara.layers.enable(1)
  $('progress').value++
  for(const [i,p] of personas.entries()){
    $('#estado').textContent='Preparando a '+p.nombre
    await vestir(p,i,escena)
    quien.add(new Option(p.nombre,i));$('progress').value++
  }
  $('#estado').textContent='Preparando las distancias'
  for(const j of [1,2])for(const p of personas){
    await p.prepararNivel(j)
    $('progress').value++
  }
  $('#estado').textContent='Preparando las acciones'
  visor.movimientosAccion=iniciarAccion(await binario('Accion'),personas,listaAccion)
  $('#estado').textContent='Ajustando la luz'
  await precalentar()
  $('progress').value++
  visor.movimientos=llenar(personas[0].datos.clips,selector)
  inicio()
  apertura=5
  mundo.hablar(personas[0].id,'hola')
  for(let i=0;i<32;i++)avanzar(1/60)
  pintar()
  $('#carga').hidden=true
  programas=motor.info.programs.length
  visor.listo=true
  if(!manual)requestAnimationFrame(bucle)
}
cargar().catch(e=>{$('#estado').textContent=e.message;console.error(e)})
