import {apoya} from './apoyos.js'
import {creaLinea} from './linea.js'
import {montaEquipo,mandosEquipo,ajustaEspaldaLocal} from './equipo.js'
import {preparaUIP,usaPista} from './uip.js'
import {iniciaObjeto} from './inicio-objeto.js'
import {recorrido,seguimiento,preparaDecorado,despejaVista} from './encuadre.js'
import {familias,porte} from './familias.js'
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

import {creaRadio,separaRadio} from './emisora.js'
import {caraRadio} from './gestos-propios.js'
import {hombrosDe} from './retoques.js'
const $=s=>document.querySelector(s),caja=$('#lienzo');
const VERSIONES={cine:'Cine',LOD0:'Cerca',LOD1:'Media',LOD2:'Lejos',cuerpo:'Cuerpo'};
const GESTOS={reposo:'Reposo',manos_a_la_espalda:'Manos a la espalda',firme_espalda:'Firme, manos atrás',sonreir:'Sonreír',reir:'Reír',reposo_vivo:'Reposo vivo'};
const CARAS={Natural:{sonrisa:.10,entornar:.20,cejas_bajas:.06},Neutra:{},Sonrisa:{sonrisa:.5,entornar:.28,labio_alto:.08,cejas_altas:.12},Seria:{cejas_bajas:.32,entornar:.2},Sorpresa:{ojos_abiertos:.8,cejas_altas:.9,abrir:.35},Enfado:{cejas_bajas:.9,entornar:.35,labios_anchos:.2},Asco:{disgusto:.8,cejas_bajas:.3},Parpadeo:{parpadeo:1}};
const LUCES={Estudio:{fondo:0x6f7276,amb:.62,sol:1.5,color:0xfff4e6,pos:[-2,3.2,3],contra:.9},Calle:{fondo:0xa9bccb,amb:.8,sol:2.2,color:0xfff0d6,pos:[3,4,2],contra:.35},Noche:{fondo:0x14181f,amb:.07,sol:1.1,color:0xffc787,pos:[-1.5,3.4,1.2],contra:.9}};
const OFICIOS={Policia:'Policía'};
const VISTAS=['Cuerpo','Espalda','Perfil','Cara','Pelo','Torso','Cinturón','Manos','Botas'];

const r=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});r.setPixelRatio(Math.min(devicePixelRatio,2));
r.toneMapping=T.NeutralToneMapping;r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;caja.prepend(r.domElement);
const esc=new T.Scene(),cam=new T.PerspectiveCamera(28,1,.02,60),con=new OrbitControls(cam,r.domElement);con.enableDamping=true;con.minDistance=.25;con.maxDistance=14;con.maxPolarAngle=1.62;
const foco=seguimiento(cam,con)
const pm=new T.PMREMGenerator(r);esc.environment=pm.fromScene(new RoomEnvironment(),.04).texture;pm.dispose();
const sol=new T.DirectionalLight(),contra=new T.DirectionalLight(0xcfe0ff);contra.position.set(1.8,2.6,-3);sol.castShadow=true;sol.shadow.mapSize.set(2048,2048);sol.shadow.bias=-.0002;sol.shadow.normalBias=.012;sol.shadow.radius=4;
const suelo=new T.Mesh(new T.CircleGeometry(14,64).rotateX(-Math.PI/2),new T.MeshStandardMaterial({roughness:.95}));suelo.receiveShadow=true;esc.add(sol,sol.target,contra,suelo);esc.fog=new T.Fog(0,3.5,9);esc.background=new T.Color();

let gente=[],firma='',uno=null,grupo=false,actores=[],version='LOD0',luz='Estudio',vista='Cuerpo',gesto='reposo',modo='Color',gira=false,vida=true,cara='Natural',meta={...CARAS.Natural},turno=0,sucio=true;
const pide=()=>{sucio=true},carga=new GLTFLoader(),gris=new T.MeshStandardMaterial({color:0xb9b6b0,roughness:.75}),malla=new T.MeshBasicMaterial({color:0x9fd3c7,wireframe:true});
con.addEventListener('change',pide);
const boton=(texto,puesto,al)=>{const b=document.createElement('button');b.textContent=texto;b.setAttribute('aria-pressed',puesto);b.onclick=al;return b};
const avisa=t=>{$('#aviso').hidden=!t;$('#aviso span').textContent=t||''};

function suelta(a){deja(a);esc.remove(a.raiz);a.raiz.traverse(o=>{if(!o.isMesh||!o.userData.suyo)return;o.geometry.dispose();const m=o.userData.suyo;for(const k in m)m[k]?.isTexture&&m[k].dispose();m.dispose();o.skeleton?.dispose()})}
async function trae(f,v,x=0,id=f.nombre){
  const g=await carga.loadAsync(f.versiones[v].url+'?'+f.versiones[v].fecha),raiz=g.scene;let tri=0;
  raiz.traverse(o=>{if(!o.isMesh)return;const m=o.material;o.castShadow=o.receiveShadow=true;o.frustumCulled=false;tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;
    for(const k of['map','normalMap'])if(m[k])m[k].anisotropy=8;if(m.alphaTest>0)m.alphaToCoverage=true;o.userData.suyo=m});
  ajustaEspaldaLocal(raiz,g.animations)
  raiz.position.x=x;const mez=new T.AnimationMixer(raiz),d=raiz.userData,alto=d.coronilla||new T.Box3().setFromObject(raiz).max.y;
  const pelvis=raiz.getObjectByName('Bip01_Pelvis')||raiz.getObjectByProperty('isSkinnedMesh',true).skeleton.bones.find(o=>/Pelvis$/.test(o.name))
  const actor={f,v,raiz,mez,equipo:montaEquipo(raiz,id),pelvis,origen:pelvis.position.clone(),radio:separaRadio(raiz),torsion:reparte(raiz),vivo:vivo(raiz),clips:g.animations,tri,alto,barbilla:d.barbilla||alto*.875,edad:d.edad}
  await preparaUIP(actor,pideGesto)
  return actor}
// ¿El movimiento ya trae sus parpadeos? Entonces el visor no añade los suyos.
function guina(c,a){const o=a.vivo.m[0]?.o;if(!o)return false;const N=o.morphTargetInfluences.length,k=o.morphTargetDictionary.parpadeo;return c.tracks.some(t=>{if(!t.name.endsWith('morphTargetInfluences'))return false;const n=t.getValueSize();if(n!==N)return false;let m=0;for(let i=k;i<t.values.length;i+=n)m=Math.max(m,t.values[i]);return m>.4})}
function mueve(a){
  const sube=a.biblio?.clip.name==='agacharse'?a.biblio:null
  if(sube)a.biblio=null
  deja(a)
  if(sube){
    a.subida=sube
    for(const x of [...a.mez._actions])if(x!==sube.accion)x.stop()
  }else a.mez.stopAllAction()
  const c=a.clips.find(c=>c.name===gesto)||a.clips.find(c=>c.name==='reposo')||a.clips[0];if(!c)return;a.vivo.parpadeaSolo=gesto!=='manos_a_la_espalda'&&guina(c,a);const k=a.mez.clipAction(c).reset();if(gesto==='manos_a_la_espalda'){k.setLoop(T.LoopOnce);k.clampWhenFinished=true}k.play()
  if(sube)sube.accion.crossFadeTo(k,.45,false)
}
// Gestos de la Biblioteca de Personas 3D. El trabajador los adapta a cada cuerpo; aquí se reproducen con sus objetos.
const SELECCION=['saludar','hablar','hablar_alterado','indicar_el_camino','pedir_calma','encogerse_de_hombros','aplaudir','brazos_cruzados','mirar_la_hora','bostezar','reir','llorar','saludo_militar','alto','radio','sacar_la_radio','dirigir_el_trafico','pedir_la_documentacion','usar_la_linterna','llamar_por_telefono','beber','andar','correr','agacharse','sobresaltarse','directo_derecho','patada_lateral'];
const GRUPOS={sel:'Selección para probar',cotidiano:'Día a día',gestos:'Gestos y reacciones',oficios:'Oficios',acción:'Acción y policía',generales:'Vida diaria y huida',calle:'Calle',armas:'Armas',uip:'Antidisturbios',especiales:'Especiales',vehículos:'Vehículos'};
let biblio=[],haciendo='',seguidos=false,obrero=null,nPedido=0,nCosa=0,vez=0;const pedidos=new Map(),moldes=new Map();
const pideGesto=x=>new Promise((si,no)=>{if(!obrero){obrero=new Worker('./gestos.js',{type:'module'});obrero.onmessage=({data})=>{const p=pedidos.get(data.id);pedidos.delete(data.id);data.error?p?.no(Error(data.error)):p?.si(data)};obrero.onerror=e=>{for(const p of pedidos.values())p.no(Error(e.message||'No arranca'));pedidos.clear();obrero=null}}
  const id=++nPedido;pedidos.set(id,{si,no});obrero.postMessage({...x,id})});
function deja(a){if(a.subida){a.subida.accion.stop();a.mez.uncacheClip(a.subida.clip);a.subida=null}a.radio(false);a.repone?.();a.repone=null;a.seguimiento=null;if(!a.biblio)return;a.biblio.accion.stop();a.mez.uncacheClip(a.biblio.clip);a.biblio.cosas.forEach(o=>o.removeFromParent());a.biblio=null}
function para(){foco.vuelve();vez++;haciendo='';seguidos=false;avisa('')}
// Cara y boca de cada gesto: los movimientos solo traen huesos.
const pulso=(t,a,b)=>suave(T.MathUtils.clamp(t/a,0,1))*(1-suave(T.MathUtils.clamp((t-b+a)/a,0,1)));
const CARA=[[/^sacar_la_radio$/,caraRadio],[/hombros/,(t,D)=>{const p=pulso(t-.05,.3,D-.1);return{cejas_altas:.95*p,labio_bajo:.45*p,labios_anchos:.25*p,entornar:.12*p}}],
  [/bostez/,(t,D)=>{const p=pulso(t-D*.2,D*.16,D*.62);return{abrir:.95*p,entornar:.48*p,cejas_altas:.4*p}}],
  [/^reir|risa/,(t,D)=>({sonrisa:.95,abrir:.25+.1*Math.sin(t*17),entornar:.42,cejas_altas:.2})],
  [/llorar/,()=>({cejas_bajas:.3,cejas_altas:.45,entornar:.45,labio_bajo:.4,mira_abajo:.4})],
  [/alterad|grit|ayuda|plantar_cara|encar|amenaz|discut|ordenes/,t=>({...charla(t,1.5),cejas_bajas:.75,entornar:.15})],
  [/hablar|indicar|explic|coment|pedir|emergencias|telefono|radio|pinganillo|documentacion|calma|contar/,t=>charla(t,1)],
  [/salud|aplaud|dar_la_mano|bailar|baile|salsa/,()=>({sonrisa:.55,entornar:.25,cejas_altas:.15})],
  [/sobresalt|paraliz|boca|explosion|miedo|esconder|suplicar/,()=>({ojos_abiertos:.75,cejas_altas:.8,abrir:.28})],
  [/asco|vomit|toser/,()=>({disgusto:.7,cejas_bajas:.4,entornar:.4})],
  [/direct|patada|gancho|codazo|rodill|guardia|combina|golpe|porra|bate|dolor|herido|recibir|caer/,()=>({cejas_bajas:.8,entornar:.35,labios_anchos:.3})],
  [/firmes|militar|alto|trafico|patrull|apunt|pistola|fusil/,()=>({cejas_bajas:.3,entornar:.12})]];
function charla(t,f){const frase=T.MathUtils.clamp(1.4+2.2*Math.sin(t*1.1)+Math.sin(t*2.3),0,1),s=Math.max(0,Math.sin(t*13+2*Math.sin(t*3.1)));return{abrir:.26*f*frase*s,labios_o:.35*frase*Math.max(0,Math.sin(t*5.3+1)),labios_anchos:.3*frase*Math.max(0,Math.sin(t*4.1+3)),labio_alto:.12*f*frase*s,cejas_altas:.22*Math.max(0,Math.sin(t*1.7))}}
// Objetos sin GLB: la malla de contacto de la Biblioteca, con un color sencillo. Móvil y vaso, hechos aquí.
const TONOS=[[/linterna|porra|esposas|arma|correa/,0x1b1d20,.45],[/bocadillo/,0xd1a267,.8],[/cigarrillo|tarjeta|toalla|trapo/,0xe9e4d8,.8],[/escoba|guitarra|bate/,0xa8763f,.6],[/caja|cartera/,0xa57f56,.8],[/paraguas|abanico/,0x8f2f35,.6],[/herramienta|llave|manilla|asidero|cerradura/,0x9aa1a8,.35]];
async function deMalla(n){
  const g=new T.Group,mat=(color,roughness,m={})=>new T.MeshStandardMaterial({color,roughness,side:T.DoubleSide,...m}),pon=(f,m,...p)=>{const o=new T.Mesh(f,m);o.position.set(...(p.length?p:[0,0,0]));g.add(o)};
  if(n==='peldaños'){
    // Tramo de Accion/objetos.mjs. Su pista ya trae el giro de bajada.
    for(let i=1;i<=6;i++){
      const h=i*.17,l=i===6?1.86:.29,z=(i-1)*.29+l/2
      pon(new T.BoxGeometry(1.44,h-.028,l),mat(0x948e83,.88),0,(h-.028)/2,z)
      pon(new T.BoxGeometry(1.44,.028,l),mat(0xbfb8aa,.84),0,h-.014,z)
      pon(new T.BoxGeometry(1.39,.002,.023),mat(0x635e58,.8),0,h-.001,z-l/2+.033)
    }
    return g
  }
  if(['butaca','sillin','manillar','pedal','estribera','ventanilla'].includes(n)){
    const gris=mat(0x74787b,.84),oscuro=mat(0x4c5052,.76)
    const caja=(an,al,fo,x,y,z,m=gris,r=0)=>pon(new T.BoxGeometry(an,al,fo).rotateX(r),m,x,y,z)
    const barra=(a,b,radio,m=oscuro)=>{
      const v=new T.Vector3(...a),w=new T.Vector3(...b),dir=w.clone().sub(v)
      const geo=new T.CylinderGeometry(radio,radio,dir.length(),16)
      geo.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),dir.normalize()))
      pon(geo,m,...v.lerp(w,.5).toArray())
    }
    if(n==='butaca'){
      caja(.52,.095,.46,0,-.049,.085)
      caja(.48,.62,.075,0,.255,-.189,gris,-.14)
      caja(.25,.135,.087,0,.612,-.239)

    }
    if(n==='ventanilla')caja(.056,.076,.69,0,-.039,0)
    if(n==='pedal')caja(.122,.028,.21,0,-.014,0,oscuro)
    if(n==='estribera')barra([-.073,-.018,0],[.073,-.018,0],.018)
    if(n==='sillin'){
      caja(.178,.076,.42,0,-.038,-.045)
      caja(.134,.31,.254,0,-.231,0,oscuro)
      barra([0,-.244,.034],[0,.043,.402],.043)
    }
    if(n==='manillar'){
      barra([0,0,0],[0,-.183,-.06],.025)
      for(const s of [-1,1]){
        barra([0,0,0],[s*.202,0,0],.014,gris)
        barra([s*.202,0,0],[s*.338,0,0],.016)
      }
    }
    return g
  }
  if(n==='volante'){
    const cuero=mat(0x242528,.72)
    pon(new T.TorusGeometry(.17,.016,16,80),cuero)
    for(const s of [-1,1])pon(new T.BoxGeometry(.132,.029,.022),cuero,.094*s,0,0)
    pon(new T.BoxGeometry(.041,.15,.022),cuero,0,-.091,0)
    pon(new T.CylinderGeometry(.065,.057,.044,32).rotateX(Math.PI/2),cuero,0,0,-.006)
    return g
  }

  if(n==='emisora')return creaRadio()
  if(n==='movil'){pon(new T.BoxGeometry(.072,.148,.009),mat(0x15171a,.35));for(const z of[-1,1])pon(new T.BoxGeometry(.066,.141,.001),mat(z>0?0x0a0d12:0x24282d,z>0?.08:.4),0,0,z*.0046);return g}
  if(n==='vaso'){pon(new T.CylinderGeometry(.036,.03,.112,40,1,true),mat(0xf2efe8,.55));pon(new T.CircleGeometry(.03,32).rotateX(-Math.PI/2),mat(0xf2efe8,.55),0,-.056,0);pon(new T.CircleGeometry(.034,32).rotateX(-Math.PI/2),mat(0x3b2416,.2),0,.04,0);return g}
  const d=(await import('/Biblioteca/mallas6.mjs')).default[n],[p,i]=d.map(a=>Uint8Array.from(atob(a),x=>x.charCodeAt(0)).buffer),f=new T.BufferGeometry;
  f.setAttribute('position',new T.BufferAttribute(Float32Array.from(new Int16Array(p),x=>x/1e4),3));f.setIndex(new T.BufferAttribute(new Uint16Array(i),1));const q=f.toNonIndexed();q.computeVertexNormals();
  const t=TONOS.find(([re])=>re.test(n));pon(q,mat(t?.[1]??0x4a5058,t?.[2]??.6),0,0,0);return g}
function molde(u){if(!moldes.has(u))moldes.set(u,(u.startsWith('malla:')?deMalla(u.slice(6)).then(scene=>({scene})):carga.loadAsync(u)).then(g=>{g.scene.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true});return g.scene}).catch(e=>{moldes.delete(u);throw e}));return moldes.get(u)}
async function hazlo(a,g){
  // La versión sin uniforme carece del casco y la emisora del LOD0.
  const modelo=a.v==='cuerpo'?a.f.versiones.cuerpo:(a.f.versiones.LOD0??a.f.versiones[a.v])
  const x=await pideGesto({url:modelo.url+'?'+modelo.fecha,nombre:g.n,sexo:a.raiz.userData.sexo==='M'?'m':'h',hombros:hombros(a)});
  const familia=familias.get(g.n)??(porte.has(g.n)?x.objetos.find(o=>o.hueso===13)?.nombre:null)
  const origen=[]
  const intervencion=['disparar','asomarse_y_cubrirse','cambiar_a_pistola','usar_la_porra'].includes(g.n)
  const cosas=await Promise.all(x.objetos.map(async(o,i)=>{
    const c=new T.Group
    // Hay nombres coincidentes en Oficios y Acción. Seguir la geometría
    // para la que está definida la pista, sin tocar el catálogo común.
    let ruta=g.o[o.nombre]
    if(a.uip&&g.c==='uip'&&!usaPista(g.n))return c
    // Estas piezas ya viajan con sus huesos. Nunca generar una segunda copia.
    if(a.equipo.piezas.has(o.nombre.toLowerCase()))return c
    if(g.c==='uip'&&['escudo','visera'].includes(o.nombre))return c
    if(g.c==='uip'&&o.nombre==='porra'){
      // Los pilotos llevan el origen 89 mm por debajo de la empuñadura.
      const original=a.raiz.getObjectByName('porra')
      if(original)origen[i]=original
      const vara=new T.Mesh(new T.CylinderGeometry(.016,.017,.52,16),new T.MeshStandardMaterial({color:0x222328}))
      vara.position.y=-.099
      c.add(vara)
      return c
    }
    if(g.c==='uip'&&o.nombre==='correa'){
      const cinta=new T.Mesh(new T.CylinderGeometry(.004,.004,.084,8),new T.MeshStandardMaterial({color:0x232527}))
      cinta.position.y=-.042
      c.add(cinta)
      return c
    }
    if(o.nombre==='emisora'&&x.pecho&&a.raiz.getObjectByName('radio')){
      const pieza=a.raiz.getObjectByName('radio').clone()
      pieza.name='radio_portatil'
      pieza.visible=true
      pieza.rotation.set(0,Math.PI,0)
      pieza.position.set(0,.057,0)
      c.add(pieza)
      return c
    }
    if(familia==='cuchillo'&&o.nombre==='cuchillo')ruta='/Armas-realistas/Modelos/cuchillo_LOD1.glb'
    if(familia==='cintura')ruta='/Armas-realistas/Modelos/pistola_LOD1.glb'
    if(['butaca','sillin','manillar','pedal','estribera','ventanilla','volante'].includes(o.nombre))ruta='malla:'+o.nombre
    if(o.nombre==='escalera'&&['subir_escaleras','bajar_escaleras','correr_escaleras_arriba','correr_escaleras_abajo','caer_por_las_escaleras'].includes(g.n))ruta='malla:peldaños'
    if((g.n==='llevar_una_bolsa'&&o.nombre==='bolsa')||(g.n==='limpiar_cristales'&&o.nombre==='trapo'))ruta='malla:'+o.nombre
    // La funda del uniforme ya viaja con la pelvis. Cuando el personaje
    // carece de ella, la funda genérica queda suspendida junto al muslo.
    if(o.nombre==='funda'&&porte.has(g.n))return c
    if(intervencion||familia==='cintura'){
      if(o.nombre==='funda'&&a.raiz.getObjectByName('funda'))return c
      const nombre={pistola_en_funda:'pistola_en_funda',pistola:'pistola_en_funda',porra:'porra'}[o.nombre]
      const equipo=nombre&&a.raiz.getObjectByName(nombre)
      if(equipo){
        origen[i]=equipo
        const pieza=equipo.clone()
        pieza.name='equipo_en_mano_'+i
        pieza.visible=true
        pieza.quaternion.identity()
        pieza.position.set(0,0,0)
        if(o.nombre==='porra'){
          // La porra extensible está recogida en el tahalí.
          const caja=new T.Box3().setFromObject(pieza)
          pieza.position.y=-(caja.min.y+caja.max.y)/2
          const alto=caja.max.y+pieza.position.y
          const tramo=new T.Mesh(new T.CylinderGeometry(.009,.012,.48-alto,20),new T.MeshStandardMaterial({color:0x242529,roughness:.43}))
          tramo.position.y=(.48+alto)/2
          c.add(tramo)
          if(alto<.07){
            const goma=new T.Mesh(new T.CylinderGeometry(.014,.014,.15,24),new T.MeshStandardMaterial({color:0x1c1c20}))
            c.add(goma)
          }
        }
        c.add(pieza)
        return c
      }
    }
    if(ruta){
      const modelo=(await molde(ruta)).clone()
      // Bastidor fijo. Las bases se prolongan hasta el suelo en cada talla.
      if(o.nombre==='estribera'){
        const tramo=Math.abs(o.p[0])
        const lado=new T.Mesh(new T.BoxGeometry(tramo,.029,.03),new T.MeshStandardMaterial({color:0x595c5f}))
        lado.position.set(-o.p[0]/2,-.019,0)
        modelo.add(lado)
      }
      if(o.nombre==='butaca'||o.nombre==='sillin'){
        const y=o.p[1],gris=new T.MeshStandardMaterial({color:0x626568,roughness:.83})
        const bloque=(an,al,fo,x,h,z)=>{
          const pieza=new T.Mesh(new T.BoxGeometry(an,al,fo),gris)
          pieza.position.set(x,h-y,z)
          modelo.add(pieza)
        }
        if(o.nombre==='butaca'){
          bloque(.34,y-.073,.34,0,(y-.073)*.5,.06)
          bloque(.74,.022,.99,0,.012,.34)
          bloque(.054,.09,.93,.35,.063,.3)
          if(g.n!=='ir_de_pasajero'){
            const aro=x.objetos.find(u=>u.nombre==='volante')
            const alto=aro.p[1]-.04,z=aro.p[2]-o.p[2]
            bloque(.046,alto,.054,0,alto*.5,z+.155)
            bloque(.046,.044,.18,0,alto,z+.094)
          }
        }else{
          bloque(.105,y-.24,.16,0,(y-.24)*.5,0)
          bloque(.34,.028,.54,0,.014,.028)
          bloque(.068,.27,.059,0,y+.11,.407)
        }
      }
      modelo.traverse(o=>{if(o.isMesh)o.userData.suyo=o.material})
      c.add(modelo)
    }
    return c
  }))
  return()=>{const ts=Float32Array.from({length:x.n},(_,i)=>i/60),s=T.PropertyBinding.sanitizeNodeName,k=x.huesos.map((h,j)=>new T.QuaternionKeyframeTrack(s(h)+'.quaternion',ts,x.q[j]));
    const cambiaSaludo=x.sinCasco?puesto=>{
      for(const j of [11,12,13])k[j].values.set(puesto?x.q[j]:x.sinCasco[j])
    }:null
    if(cambiaSaludo){
      for(const j of [11,12,13])k[j].values=k[j].values.slice()
      cambiaSaludo(a.equipo.piezas.has('casco')&&a.equipo.estado.casco)
    }
    k.push(new T.VectorKeyframeTrack(s(x.huesos[0])+'.position',ts,x.pelvis));
    a.uip?.restaura()
    a.repone?.()
    const restaurar=[],seguimiento=[]
    a.seguimiento=seguimiento
    a.repone=()=>restaurar.forEach(f=>f())
    if(familia?.startsWith('pistola')||/^(dos_pistolas_calle_(alzar|apuntar|disparar|bajar)|pistola_ensenar_el_arma)$/.test(g.n)){
      const guardada=a.raiz.getObjectByName('pistola_en_funda')
      if(guardada){
        const estado=guardada.visible
        guardada.visible=false
        restaurar.push(()=>guardada.visible=estado)
      }
    }
    if(!a.uip&&g.c==='uip'&&g.n.includes('visera')){
      const tira=cosas[x.objetos.findIndex(o=>o.nombre==='correa')]
      const porra=cosas[x.objetos.findIndex(o=>o.nombre==='porra')]
      const mano=a.raiz.getObjectByName(s(x.huesos[13]))
      if(mano&&tira&&porra)seguimiento.push(()=>{
        // El cambio de altura de la bisagra también desplaza la correa.
        mano.getWorldPosition(tira.position)
        a.raiz.worldToLocal(tira.position)
        tira.position.x-=.015
        tira.position.z+=.036
        const fin=tira.position.clone().add(new T.Vector3(0,-.084,0).applyQuaternion(tira.quaternion))
        porra.position.copy(fin).add(new T.Vector3(0,-.161,0).applyQuaternion(porra.quaternion))
      })
    }
    x.objetos.forEach((o,i)=>{const c=cosas[i]
      const escudo=a.equipo.piezas.get('escudo')
      if((!a.uip||usaPista(g.n))&&escudo&&o.nombre==='escudo'&&g.c==='uip'){
        // La pista da el plano del tablero en el sistema del personaje.
        // La traslación sigue perteneciendo al anclaje en el antebrazo.
        const {o:tabla,base}=escudo
        const local=new T.Quaternion(),mundo=new T.Quaternion()
        seguimiento.push(()=>{
          tabla.parent.getWorldQuaternion(local).invert()
          a.raiz.getWorldQuaternion(mundo)
          tabla.quaternion.copy(base).slerp(local.multiply(mundo).multiply(c.quaternion),accion.getEffectiveWeight())
        })
        restaurar.push(()=>tabla.quaternion.copy(base))
      }
      const pieza=origen[i]
      if(pieza){
        const estado=pieza.visible
        restaurar.push(()=>pieza.visible=estado)
        seguimiento.push(()=>pieza.visible=estado&&!c.visible)
      }
      // En el cambio de ancla, la pista de visibilidad es discreta.
      // Evitar interpolar la última posición visible hacia el origen.
      for(let j=1;j<x.n;j++)if(o.ve[j-1]&&!o.ve[j]){
        for(const [p,paso] of [[o.p,3],[o.q,4],[o.escala,3]])if(p)
          p.copyWithin(j*paso,(j-1)*paso,j*paso)
      }
      if(g.n==='ametralladora_cadera_recargar'&&o.hueso===13){
        // Guardar la cinta con la caja y esperar a que salga la mano.
        const sale=x.objetos.find(p=>p.hueso===0).ve.indexOf(1)
        const entra=x.objetos.find(p=>p.hueso===36).ve.lastIndexOf(1)
        c.traverse(p=>{
          if(!p.name.startsWith('eslabon_'))return
          p.name+='_cinta_'+(nCosa+1)
          k.push(new T.BooleanKeyframeTrack(p.name+'.visible',ts,Array.from(ts,(_,j)=>j<sale||j>entra+29)))
        })
      }
      if(g.n==='lanzacohetes_pesada_recargar'&&o.hueso===13){
        const sale=x.objetos.find(p=>p.nombre==='modulo_vacio').ve.indexOf(1)
        const entra=x.objetos.find(p=>p.nombre==='cohete').ve.lastIndexOf(1)
        for(const nombre of ['módulo','pieza_cargador']){
          const parte=c.getObjectByName(nombre)
          if(!parte)continue
          parte.name+='_tubo_'+(nCosa+1)
          k.push(new T.BooleanKeyframeTrack(parte.name+'.visible',ts,Array.from(ts,(_,j)=>j<sale||j>entra)))
        }
      }
      if(familia&&g.n.endsWith('_recargar')&&o.hueso===13){
        const dentro=c.getObjectByName('pieza_cargador')
        const cae=x.objetos.find(p=>p.hueso===0&&p.nombre.startsWith('cargador_'))
        const entra=x.objetos.find(p=>p.hueso===36&&p.nombre===cae?.nombre)
        if(dentro&&entra){
          // Ocultar también la pieza fija entre la salida y el relevo.
          dentro.name+='_'+(nCosa+1)
          const inicio=cae.ve.indexOf(1),fin=entra.ve.lastIndexOf(1)
          const puesta=Array.from(ts,(_,j)=>j<inicio||j>fin)
          k.push(new T.BooleanKeyframeTrack(dentro.name+'.visible',ts,puesta))
        }
      }
      if(g.n==='recortada_calle_recargar'||g.n==='revolver_gangster_recargar'){
        const doble=g.n==='recortada_calle_recargar'
        const piezas=doble?['báscula','guardamanos','pieza_cargador']:['pieza_cargador']
        for(const nombre of piezas){
          const pieza=c.getObjectByName(nombre)||c.getObjectByName(nombre+'_'+(nCosa+1))
          if(!pieza||o.hueso!==13)continue
          const rot=[],pos=[],pivote=new T.Vector3(0,.039,.096)
          for(let j=0;j<x.n;j++){
            const u=T.MathUtils.smoothstep(j,10,doble?35:60)*(1-T.MathUtils.smoothstep(j,doble?164:212,doble?190:236))
            const giro=new T.Quaternion().setFromAxisAngle(new T.Vector3(1,0,0),doble?.52*u:0)
            const p=doble?pivote.clone().sub(pivote.clone().applyQuaternion(giro)):new T.Vector3(.056*u,0,0)
            rot.push(...giro.toArray());pos.push(...p.toArray())
          }
          if(nombre!=='pieza_cargador'||!doble)pieza.name+='_movil_'+(nCosa+1)
          k.push(new T.VectorKeyframeTrack(pieza.name+'.position',ts,pos),new T.QuaternionKeyframeTrack(pieza.name+'.quaternion',ts,rot))
        }
      }
      if(familia==='cadena'||g.n==='navaja_calle_cerrar'){
        // Pivotes en coordenadas de la pieza, según lector-calle.mjs.
        const Y=new T.Vector3(0,1,0),tramos=[]
        c.traverse(p=>{
          if(p.name==='hoja'||/^eslabon_\d+$/.test(p.name)&&+p.name.slice(-2)>=2){
            tramos.push({p,j:+p.name.slice(-2)||0,pos:[],rot:[]})
          }
        })
        tramos.sort((a,b)=>a.j-b.j)
        for(let h=0;h<x.n;h++){
          const union=new T.Vector3(0,.0465,0),anterior=Y.clone()
          const giro=new T.Quaternion().fromArray(o.q,4*h)
          const origen=new T.Vector3().fromArray(o.p,3*h)
          for(const tramo of tramos){
            const {j}=tramo
            let q,p
            if(j){
              // Retardo de la punta y caída al cesar el barrido. Conservar
              // 31 mm por unión y limitar la curvatura entre eslabones.
              const u=Math.max(0,h-Math.ceil(j*.65))
              const arrastre=new T.Vector3().fromArray(o.p,3*u).sub(origen)
              arrastre.y-=.03*j
              const dir=arrastre.normalize().applyQuaternion(giro.clone().invert())
              const cambio=new T.Quaternion().setFromUnitVectors(anterior,dir)
              anterior.applyQuaternion(new T.Quaternion().slerp(cambio,Math.min(1,.79/Math.max(.001,2*Math.acos(Math.min(1,cambio.w))))))
              q=new T.Quaternion().setFromUnitVectors(Y,anterior)
              p=union.clone().addScaledVector(anterior,.0155-.031*j)
              union.addScaledVector(anterior,.031)
            }else{
              const t=Math.max(0,Math.min(1,(h/x.n-.22)/.49))
              q=new T.Quaternion().setFromAxisAngle(new T.Vector3(1,0,0),Math.PI*t*t*(3-2*t))
              p=Y.clone().multiplyScalar(.046)
              p.sub(p.clone().applyQuaternion(q))
            }
            tramo.pos.push(...p.toArray())
            tramo.rot.push(...q.toArray())
          }
        }
        for(const {p,pos,rot} of tramos){
          p.name+='_'+(nCosa+1)
          k.push(new T.VectorKeyframeTrack(p.name+'.position',ts,pos),new T.QuaternionKeyframeTrack(p.name+'.quaternion',ts,rot))
        }
      }

      if(o.nombre==='emisora'&&!x.pecho){
        c.position.fromArray(o.p)
        c.quaternion.fromArray(o.q)
        const boton=c.getObjectByName('pulsador')
        boton.name='pulsador_'+(nCosa+1)
        k.push(new T.NumberKeyframeTrack(boton.name+'.position[x]',ts,o.boton))
      }
      iniciaObjeto(T,c,o,seguimiento,()=>accion.getEffectiveWeight())
      c.name='cosa_'+ ++nCosa;a.raiz.add(c);if(o.escala)k.push(new T.VectorKeyframeTrack(c.name+'.scale',ts,o.escala));k.push(new T.VectorKeyframeTrack(c.name+'.position',ts,o.p),new T.QuaternionKeyframeTrack(c.name+'.quaternion',ts,o.q),new T.BooleanKeyframeTrack(c.name+'.visible',ts,Array.from(o.ve,Boolean)))});
    a.radio(g.n==='sacar_la_radio'&&!x.pecho)
    if(x.pecho){
      const aparato=cosas[0]
      aparato.visible=false
      seguimiento.push(()=>{
        const t=accion.time
        aparato.visible=t>=1.15&&t<9.32
        a.radio(aparato.visible)
      })
    }
    const previa=a.biblio,clip=Object.assign(new T.AnimationClip(g.n,x.n/60,k),{conPercha:true}),accion=a.mez.clipAction(clip);
    accion.setLoop(x.bucle?T.LoopRepeat:T.LoopOnce);accion.clampWhenFinished=true;
    // Se mezcla desde lo que estaba haciendo, para que no dé un salto.
    const antes=a.mez._actions.filter(q=>q!==accion&&q.isRunning()||q===previa?.accion);accion.reset().play();for(const q of antes)q.crossFadeTo(accion,.35,false);
    if(previa){const p=previa;p.cosas.forEach(o=>o.removeFromParent());setTimeout(()=>{p.accion.stop();a.mez.uncacheClip(p.clip)},600)}
    a.vivo.parpadeaSolo=false;a.biblio={clip,accion,desdeCuclillas:previa?.clip.name==="agacharse",uip:g.c==='uip',cambiaSaludo,cosas,pelvis:a.pelvis,recorrido:recorrido(x,a.origen),partida:foco.origen(),decorado:preparaDecorado(cosas,x.objetos,restaurar),corr:x.corr,bucle:x.bucle,cara:CARA.find(([re])=>re.test(g.n))?.[1]};a.espera=0;a.equipo.aplica(a.biblio)}}
async function gesticula(g,sigue=false){const v=++vez;haciendo=g.n;seguidos=sigue;muestraGestos();avisa('Preparando «'+g.t+'»…');
  try{const l=await Promise.all(actores.map(a=>hazlo(a,g)));if(v!==vez)return;l.forEach(f=>f());avisa(sigue?g.t:'')}
  catch(e){console.error(g.n,e);if(v===vez){avisa('«'+g.t+'» no se ha podido hacer: '+e.message);if(sigue)setTimeout(()=>v===vez&&siguiente(),900)}}
  muestraGestos();pide()}
const visibles=()=>{const t=$('#g-busca').value.trim().toLowerCase().normalize('NFD').replace(/\p{M}/gu,''),c=$('#g-grupo').value;
  const disponibles=biblio.filter(g=>g.c!=='uip'||actores.some(a=>a.equipo.piezas.has(/visera|senalar_y_ordenar/.test(g.n)?'visera':'escudo')))
  if(t)return disponibles.filter(g=>(g.t+' '+g.n).toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').includes(t));
  return c==='sel'?SELECCION.map(n=>biblio.find(g=>g.n===n)).filter(Boolean):disponibles.filter(g=>g.c===c)};
function siguiente(){const l=visibles(),i=l.findIndex(g=>g.n===haciendo);if(l.length)gesticula(l[(i+1)%l.length],true)}
function muestraGestos(){$('#s-biblio').hidden=!actores.length||!biblio.length;const l=visibles();
  $('#g-lista').replaceChildren(...l.map(g=>boton(g.t,haciendo===g.n,()=>gesticula(g))));if(!l.length)$('#g-lista').textContent=$('#g-grupo').value==='uip'?'Este modelo necesita escudo o visera.':'Ningún gesto con ese nombre.';
  $('#g-lista [aria-pressed=true]')?.scrollIntoView({block:'nearest'});
  $('#g-mandos').replaceChildren(boton('Uno tras otro',seguidos,()=>{if(seguidos){seguidos=false;avisa('');muestraGestos()}else siguiente()}),boton('Parar',false,()=>{para();gesto='reposo';actores.forEach(mueve);pinta()}))}
// Al acabar uno: el siguiente, o un segundo de pausa y otra vez.
function sigueGesto(d){const a=actores[0],b=a?.biblio;if(!b)return;const t=b.accion.time,fin=b.bucle?(a.espera+=d)>Math.min(b.clip.duration,8):b.accion.paused&&(a.espera+=d)>1;
  if(!fin||!seguidos&&/^(subir|bajar)_la_visera/.test(b.clip.name))return;if(seguidos){a.espera=-1e9;siguiente()}else if(!b.bucle){a.espera=0;for(const x of actores)x.biblio?.accion.reset().play()}}
fetch('/gestos.json').then(x=>x.json()).then(l=>{if(!l.some(g=>g.n==='sacar_la_radio'))l.push({n:'sacar_la_radio',t:'Sacar la radio y hablar',c:l.find(g=>g.n==='radio')?.c,o:{emisora:'malla:emisora'}});biblio=l;$('#g-grupo').replaceChildren(...Object.entries(GRUPOS).filter(([k])=>k==='sel'||l.some(g=>g.c===k)).map(([k,t])=>new Option(t+(k==='sel'?'':' ('+l.filter(g=>g.c===k).length+')'),k)));$('#g-grupo').onchange=()=>{$('#g-busca').value='';muestraGestos()};$('#g-busca').oninput=muestraGestos;muestraGestos()});
// Vida: parpadeo, mirada que salta y se posa, cejas y boca que nunca están quietas del todo, respiración y cabeza.
const azar=(a,b)=>a+Math.random()*(b-a),onda=(t,f,p)=>Math.sin(t*f+p)*.6+Math.sin(t*f*2.3+p*1.7)*.4,suave=x=>x*x*(3-2*x);
function vivo(raiz){const h={},m=[];raiz.traverse(o=>{if(o.isBone)for(const[k,re]of[['cabeza',/Head$/],['cuello',/Neck$/],['pecho',/Spine2$/],['lomo',/Spine1$/],['clavD',/R[ _]Clavicle$/],['clavI',/L[ _]Clavicle$/],['brazoD',/R[ _]UpperArm$/],['brazoI',/L[ _]UpperArm$/]])if(re.test(o.name)&&!h[k])h[k]={o,q:o.quaternion.clone(),p:o.position.clone()};if(o.morphTargetDictionary)m.push({o,b:o.morphTargetInfluences.slice()})});
  return{h,m,t:azar(0,60),fase:azar(0,6),guino:azar(.8,2.5),mira:[0,0],va:[0,0],salto:1,actual:{},guinando:9}}
// Reparte el giro del brazo sobre su eje: junto al hombro la piel y la manga no giran y al llegar al codo giran del todo.
// Sin esto, al levantar el brazo toda la torsión cae en la axila y la retuerce.
function reparte(raiz){
  const L=[],mallas=[];raiz.updateMatrixWorld(true);raiz.traverse(o=>{if(o.isSkinnedMesh)mallas.push(o)});if(!mallas.length)return L;
  for(const re of[/R[ _]UpperArm$/,/L[ _]UpperArm$/]){const b=mallas[0].skeleton.bones.find(o=>re.test(o.name)),codo=b?.children.find(o=>/Forearm$/.test(o.name));if(!codo)continue;
    const m=new T.Bone();m.name=b.name+'_reparto';m.position.copy(b.position);m.quaternion.copy(b.quaternion);b.parent.add(m);L.push({b,m,base:b.quaternion.clone(),eje:codo.position.clone().normalize(),largo:codo.position.length()})}
  const v=new T.Vector3(),hechas=new Map();
  for(const o of mallas){const k=o.skeleton,g=o.geometry,extra=L.map(x=>k.bones.indexOf(x.b)),n=k.bones.length;if(extra.some(i=>i<0))continue;
    const inv=[...k.boneInverses,...extra.map(i=>k.boneInverses[i].clone())];
    if(!hechas.has(g)){hechas.set(g,1);const J=g.attributes.skinIndex,W=g.attributes.skinWeight,P=g.attributes.position,j=new Uint16Array(J.count*4),w=new Float32Array(J.count*4);
      for(let i=0;i<J.count;i++){for(let q=0;q<4;q++){j[4*i+q]=J.getComponent(i,q);w[4*i+q]=W.getComponent(i,q)}
        for(const[u,x]of L.entries()){let q=-1,h=0;for(let e=0;e<4;e++){if(j[4*i+e]===extra[u]&&w[4*i+e]>0)q=e;if(w[4*i+e]<w[4*i+h])h=e}if(q<0)continue;
          v.fromBufferAttribute(P,i).applyMatrix4(o.bindMatrix).applyMatrix4(k.boneInverses[extra[u]]);const f=1-suave(T.MathUtils.clamp((v.dot(x.eje)/x.largo-.05)/.8,0,1));if(f<.01)continue;
          if(f>.99||h===q){if(f>.5)j[4*i+q]=n+u;continue}
          // Hace falta un hueco: se usa la influencia más pequeña, que pasa a sumarse al propio brazo.
          const a=w[4*i+q]+w[4*i+h];w[4*i+h]=a*f;j[4*i+h]=n+u;w[4*i+q]=a*(1-f)}}
      g.setAttribute('skinIndex',new T.BufferAttribute(j,4));g.setAttribute('skinWeight',new T.BufferAttribute(w,4))}
    o.bind(new T.Skeleton([...k.bones,...L.map(x=>x.m)],inv),o.bindMatrix)}
  return L}
function destuerce(a){for(const{b,m,base,eje}of a.torsion){const d=base.clone().invert().multiply(b.quaternion),p=d.x*eje.x+d.y*eje.y+d.z*eje.z,t=new T.Quaternion(eje.x*p,eje.y*p,eje.z*p,d.w);
  m.position.copy(b.position);if(t.lengthSq()<1e-6)m.quaternion.copy(b.quaternion);else m.quaternion.copy(b.quaternion).multiply(t.normalize().invert())}}
// Hombros: sube las clavículas y separa los brazos del cuello, sin cambiar hacia dónde apuntan los brazos.
// 1 es la base común. Un modelo que ya la traiga hecha lo dice con extras.percha y aquí no se repite.
let reHombros=0,percha=JSON.parse(localStorage.percha||'{}');const hombros=a=>percha[a.f.nombre]||hombrosDe(a.raiz.userData.sexo,a.raiz.userData.percha);
function giraEnMundo(o,w){const p=o.parent.getWorldQuaternion(new T.Quaternion());o.quaternion.premultiply(p.clone().invert().multiply(w).multiply(p))}
// Los gestos de la Biblioteca ya traen los hombros puestos; aquí solo se suben en lo que falte.
function faltan(a){let t=0,s=0;for(const x of a.mez._actions.slice(0,a.mez._nActiveActions)){const p=x.getEffectiveWeight();t+=p;if(x.getClip().conPercha)s+=p}return t>0?1-s/t:1}
function encaja(a){const k=hombros(a),kk=k*faltan(a),h=a.vivo.h;for(const[c,b,s]of[['clavD','brazoD',-1],['clavI','brazoI',1]]){if(!h[c]||!h[b])continue;h[b].o.position.copy(h[b].p).multiplyScalar(1+.12*Math.max(0,k));if(Math.abs(kk)<.001)continue;const w=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,0,1),s*.17*kk);giraEnMundo(h[c].o,w);giraEnMundo(h[b].o,w.invert())}}
const eul=new T.Euler(),qx=new T.Quaternion();
function late(a,d){const z=a.vivo,t=z.t+=d,s={};
  for(const n of new Set([...Object.keys(meta),...Object.keys(z.actual)])){const v=z.actual[n]||0;z.actual[n]=v+((meta[n]||0)-v)*(1-Math.exp(-d*9))}
  Object.assign(s,z.actual);const suma=(n,v)=>s[n]=(s[n]||0)+v;
  if(vida){
    if(!z.parpadeaSolo&&(z.guino-=d)<0){z.guinando=0;z.guino=Math.random()<.16?.32:azar(2.2,5.2)}
    z.guinando+=d;const g=z.guinando;const par=g<.07?suave(g/.07):g<.10?1:g<.27?1-suave((g-.10)/.17):0;
    if((z.salto-=d)<0){const lejos=Math.random()<.22;z.va=Math.random()<.45?[0,0]:[azar(-1,1)*(lejos?.34:.13),azar(-1,1)*(lejos?.16:.07)];z.salto=azar(.5,lejos?1.5:2.8);if(lejos&&Math.random()<.5)z.guino=Math.min(z.guino,.05)}
    const kv=1-Math.exp(-d*38);z.mira=z.mira.map((v,i)=>v+(z.va[i]-v)*kv);const[x,y]=z.mira;
    suma('mira_izq',Math.max(x,0));suma('mira_der',Math.max(-x,0));suma('mira_arriba',Math.max(y,0));suma('mira_abajo',Math.max(-y,0));
    suma('cejas_altas',.07+.07*onda(t,.55,z.fase)+Math.max(y,0)*.6);suma('sonrisa',.05*onda(t,.38,z.fase+2));suma('entornar',.04*onda(t,.7,z.fase+4));suma('labios_anchos',.03*onda(t,.47,z.fase+1));
    for(const n in s)if(n!=='parpadeo'&&/^(entornar|ojos_abiertos)$/.test(n))s[n]*=1-par;s.parpadeo=Math.max(s.parpadeo||0,par);
    const re=Math.sin(t*1.55),R=(k,rx,ry,rz)=>{const b=z.h[k];if(!b)return;const p=b.o.parent.getWorldQuaternion(qx).clone(),w=new T.Quaternion().setFromEuler(eul.set(rx,ry,rz));b.o.quaternion.premultiply(p.clone().invert().multiply(w).multiply(p))};
    if(!['sacar_la_radio','beber','llamar_por_telefono','emergencias'].includes(a.biblio?.clip.name)){a.raiz.updateMatrixWorld(true);R('lomo',-.004*re,.006*onda(t,.33,z.fase),0);R('pecho',-.008*re,0,.004*onda(t,.29,z.fase));
    R('cuello',.010*onda(t,.41,z.fase+3)+.005*re,x*.09+.022*onda(t,.31,z.fase),0);R('cabeza',.012*onda(t,.53,z.fase+5)-y*.08,x*.13+.028*onda(t,.27,z.fase+1),.016*onda(t,.36,z.fase+2))}
  }
  const ce=a.biblio?.cara?.(a.biblio.accion.time,a.biblio.clip.duration)||{};z.ce??={};for(const n of new Set([...Object.keys(ce),...Object.keys(z.ce)])){const v=z.ce[n]||0;z.ce[n]=v+((ce[n]||0)-v)*(1-Math.exp(-d*(/^(abrir|labio|parpadeo)/.test(n)?26:7)))}
  // Lo del visor se suma a la expresión que traiga el movimiento, y cede cuando esta es fuerte.
  const g=a.biblio,co=g?.corr?.[Math.min(g.corr.length-1,Math.round(g.accion.time*60))];
  // Biblioteca no anima pesos faciales. Desvanecer la última expresión del
  // GLB aunque el mezclador deje el parpadeo anterior a medio cerrar.
  const local=g?1-g.accion.getEffectiveWeight():1
  for(const{o,b}of z.m){const D=o.morphTargetDictionary;let f=0;if(g&&D.corr_espalda!=null)o.morphTargetInfluences[D.corr_espalda]=co*g.accion.getEffectiveWeight();for(const n in D)if(!/^(corr_|mira_|parpadeo)/.test(n))f+=local*b[D[n]]+(z.ce[n]||0);const k=1-Math.min(f*1.5,.85);
    for(const n in D)if(!n.startsWith('corr_'))o.morphTargetInfluences[D[n]]=T.MathUtils.clamp(local*b[D[n]]+(z.ce[n]||0)+(s[n]||0)*(/^(mira_|parpadeo)/.test(n)?1:k),0,1)
    if(D.parpadeo!=null&&D.entornar!=null){
      const pesos=o.morphTargetInfluences
      pesos[D.entornar]*=1-pesos[D.parpadeo]
    }
  }
}
function expresa(n){cara=n;meta={...CARAS[n]};document.querySelectorAll('#mandos input').forEach(i=>i.value=meta[i.name]||0);botonesCara();pide()}
const botonesCara=()=>$('#caras').replaceChildren(...Object.keys(CARAS).map(n=>boton(n,cara===n,()=>expresa(n))),boton('Con vida',vida,()=>{vida=!vida;botonesCara();pide()}));
function CLAVES(){let d={};actores[0]?.raiz.traverse(o=>{if(o.morphTargetDictionary)for(const n in o.morphTargetDictionary)if(!n.startsWith('corr_'))d[n]=1});return d}
function viste(){for(const a of actores)a.raiz.traverse(o=>{if(o.isMesh&&o.userData.suyo)o.material=modo==='Gris'?gris:modo==='Malla'?malla:o.userData.suyo});pide()}

function encuadra(n){foco.vuelve();vista=n;const a=actores[0];if(!a)return;const h=a.alto,c=(h+a.barbilla)/2,z=grupo?actores.length:1;
  const mano=new T.Vector3(0,h*.5,0);if(!grupo){a.raiz.updateMatrixWorld(true);const q=[];a.raiz.traverse(o=>{if(o.isBone&&/[RL][ _]Hand$/.test(o.name))q.push(o.getWorldPosition(new T.Vector3()))});if(q.length)mano.copy(q[0])}
  const P={Cuerpo:[[0,h*.5,0],[0,.02,1],h*1.12],Espalda:[[0,h*.5,0],[0,.02,-1],h*1.12],Perfil:[[0,h*.5,0],[1,.02,0],h*1.12],Cara:[[0,c-.01,.03],[.12,.02,1],.36],Pelo:[[0,c-.02,-.02],[.75,.25,-1],.5],Torso:[[0,h*.73,0],[.25,.05,1],.72],Cinturón:[[0,h*.565,0],[-.45,.12,1],.5],Manos:[[mano.x,mano.y-.05,mano.z],[mano.x<0?-1:1,.1,mano.z<-.05?-1:.55],.36],Botas:[[0,.12,.03],[.5,.35,1],.55]}[n];
  let[t,d,alto]=P;const as=caja.clientWidth/caja.clientHeight,ancho=['Cuerpo','Espalda','Perfil'].includes(n)?.55*h+(z-1)*.95:alto*.8;alto=Math.max(alto,ancho/as);
  if(n==='Manos'&&!grupo&&a.biblio){foco.actualiza(a,false);t=new T.Vector3(...t).sub(foco.origen()).toArray();foco.vuelve()}
  con.target.set(...t);cam.position.copy(con.target).add(new T.Vector3(...d).normalize().multiplyScalar(alto/2/Math.tan(cam.fov*Math.PI/360)));con.update();pinta()}
function ilumina(n){luz=n;const l=LUCES[n];esc.background.set(l.fondo);esc.fog.color.set(l.fondo);suelo.material.color.set(l.fondo);esc.environmentIntensity=l.amb;sol.color.set(l.color);sol.intensity=l.sol;sol.position.set(...l.pos);contra.intensity=l.contra;
  const s=sol.shadow.camera,w=1.3+actores.length*.5;s.left=-w;s.right=w;s.top=2.2;s.bottom=-1.6;s.near=.5;s.far=9;s.updateProjectionMatrix();pinta()}

let linea=null,cargando=false
const panel=document.createElement('aside')
panel.id='linea';panel.hidden=true;$('#vistas').before(panel)
function saleLinea(){
  if(!linea)return
  linea.libera();linea=null
  panel.hidden=true;document.body.classList.remove('en-linea')
  con.enabled=true;caja.hidden=!actores.length&&!$("#foto").hidden;mide();pinta();pide()
}
async function entraLinea(){
  if(cargando||linea)return
  cargando=true;avisa('Formando la línea…')
  try{
    linea=await creaLinea(gente,trae,suelta,pideGesto,destuerce,r,esc.environment,panel,boton,saleLinea)
    con.enabled=false;panel.hidden=false;caja.hidden=false;document.body.classList.add('en-linea')
    avisa('');mide();pinta()
  }catch(e){console.error(e);avisa('No se pudo formar la línea. Comprueba los modelos UIP.')}
  finally{cargando=false}
}
function pinta(){
  mandosEquipo($('#s-equipo'),actores,boton,pinta)
  const n=$('#gente');n.replaceChildren(...gente.map(f=>{const b=boton('',!linea&&!grupo&&uno===f.nombre,()=>elige(f.nombre)),i=f.cara?new Image:document.createElement('i');if(f.cara){i.src=f.cara;i.alt=''}const t=document.createElement('span'),s=document.createElement('small');t.textContent=f.nombre;s.textContent=Object.keys(f.versiones).length?OFICIOS[f.oficio]||f.oficio||'Personaje':'Solo fotos, 3D en camino';t.append(s);b.append(i,t);return b}));
  if(gente.some(f=>f.nombre==='Alvaro'&&f.versiones.LOD1)&&gente.filter(f=>f.oficio==='UIP'&&f.versiones.LOD1).length>1)n.prepend(boton('Línea UIP',!!linea,entraLinea))
  if(gente.filter(f=>f.versiones.LOD0||f.versiones.LOD1).length>1)n.append(boton('Todos juntos',!linea&&grupo,juntos));
  const f=gente.find(f=>f.nombre===uno),vs=f&&!grupo?Object.keys(VERSIONES).filter(v=>f.versiones[v]):[];$('#s-version').hidden=!vs.length;
  $('#s-version .fila').replaceChildren(...vs.map(v=>{return boton(VERSIONES[v],version===v,()=>{version=v;pon()})}));
  const cl=[...new Set(actores.flatMap(a=>a.clips.map(c=>c.name)))];$('#s-gesto').hidden=!cl.length;$('#s-gesto .fila').replaceChildren(...cl.map(c=>boton(GESTOS[c]||c.replaceAll('_',' '),!haciendo&&gesto===c,()=>{para();gesto=c;actores.forEach(mueve);pinta()})));
  $('#luces').replaceChildren(...Object.keys(LUCES).map(l=>boton(l,luz===l,()=>ilumina(l))));
  $('#aspecto').replaceChildren(...['Color','Gris','Malla'].map(m=>boton(m,modo===m,()=>{modo=m;viste();pinta()})),boton('Girar',gira,()=>{gira=con.autoRotate=!gira;pinta()}));
  $('#vistas').replaceChildren(...VISTAS.map(v=>{const b=boton(v,vista===v,()=>encuadra(v));b.disabled=!actores.length;return b}),...(f?.fotos.length&&!grupo&&actores.length?[boton('Foto al lado',!$('#foto').hidden,()=>{$('#foto').hidden=!$('#foto').hidden;pinta();mide();encuadra(vista)})]:[]));
  muestraGestos();const k=Object.keys(CLAVES());$('#s-cara').hidden=!k.length;
  $('#datos').textContent=linea?'Línea UIP · Ocho escudos y un capitán':actores.length?actores.map(a=>`${a.f.nombre}: ${Math.round(a.tri).toLocaleString('es-ES')} triángulos, ${a.f.versiones[a.v].mb.toLocaleString('es-ES')} MB`).join(' · '):'';pide()}
function mandos(){botonesCara();$('#mandos').replaceChildren(...Object.keys(CLAVES()).map(n=>{const l=document.createElement('label'),i=document.createElement('input');i.type='range';i.min=0;i.max=1;i.step=.01;i.value=meta[n]||0;i.name=n;i.oninput=()=>{cara='';meta[n]=+i.value;pide()};l.append(n.replaceAll('_',' '),i);return l}));
  const f=actores[0]?.f,i=$('#hombros');$('#s-postura').hidden=!f||grupo;if(f){i.value=hombros(actores[0]);i.oninput=()=>{percha[f.nombre]=+i.value;localStorage.percha=JSON.stringify(percha);pide();clearTimeout(reHombros);if(haciendo)reHombros=setTimeout(()=>{const g=biblio.find(x=>x.n===haciendo);if(g)gesticula(g,seguidos)},400)}}}
function fotos(f){const s=$('#foto select'),i=$('#foto img');s.replaceChildren(...f.fotos.map(x=>new Option(x.titulo,x.url)));s.onchange=()=>{i.src=s.value};if(f.fotos.length)i.src=f.fotos[0].url}

async function cambia(quien,texto){const t=++turno;avisa(texto);let n;try{n=await quien()}catch(e){console.error(e);if(t===turno)avisa('No se ha podido abrir el modelo. Puede que se esté guardando: prueba dentro de un momento.');return}
  if(t!==turno){n.forEach(suelta);return}const hacia=biblio.find(g=>g.n===haciendo),iba=seguidos;para();actores.forEach(suelta);actores=n;actores.forEach(a=>{esc.add(a.raiz);mueve(a);a.mez.update(0)});avisa('');viste();mandos();ilumina(luz);mide();encuadra(vista);if(hacia)gesticula(hacia,iba)}
async function pon(){const f=gente.find(f=>f.nombre===uno);if(!f)return;fotos(f);const vs=Object.keys(f.versiones);caja.hidden=false;
  if(!vs.length){turno++;actores.forEach(suelta);actores=[];$('#foto').hidden=!f.fotos.length;caja.hidden=!!f.fotos.length;avisa('El 3D aún no está. Aparecerá aquí en cuanto se exporte.');mide();pinta();return}
  if(!f.versiones[version])version=f.versiones.LOD0?'LOD0':vs[0];pinta();const v=version;await cambia(async()=>[await trae(f,v)],`Abriendo a ${f.nombre}…`)}
function elige(n){saleLinea();const f=gente.find(f=>f.nombre===n);if(!f.fotos.length||!actores.length)$('#foto').hidden=true;uno=n;grupo=false;return pon()}
function juntos(){saleLinea();grupo=true;caja.hidden=false;$('#foto').hidden=true;const q=gente.filter(f=>f.versiones.LOD0||f.versiones.LOD1);if(!['Cuerpo','Espalda'].includes(vista))vista='Cuerpo';
  return cambia(async()=>{const l=[];for(const[i,f]of q.entries())l.push(await trae(f,f.versiones.LOD1?'LOD1':'LOD0',(i-(q.length-1)/2)*.95));return l},'Juntando a todos…')}

function mide(){const w=caja.clientWidth,h=caja.clientHeight;if(!w||!h)return;r.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();pide()}
new ResizeObserver(mide).observe(caja);
// Solo se dibuja cuando algo cambia, para no hacer trabajar al equipo en balde.
// Con vida va a 30 imágenes por segundo; al girar la cámara o en un movimiento, a las de la pantalla.
const o_=o=>o.morphTargetInfluences.slice();
function avanza(d){for(const a of actores){a.uip?.restaura();for(const k in a.vivo.h){const b=a.vivo.h[k];b.o.quaternion.copy(b.q)}for(const{o,b}of a.vivo.m)b.forEach((v,i)=>o.morphTargetInfluences[i]=v);a.mez.update(d);apoya(a);a.seguimiento?.forEach(f=>f());for(const k in a.vivo.h){const b=a.vivo.h[k];b.q.copy(b.o.quaternion)}for(const x of a.vivo.m)x.b=o_(x.o);encaja(a);destuerce(a);late(a,d);a.equipo.aplica(a.biblio);if(a.uip){a.uip.aplica(null,d,gesto==="reposo");destuerce(a)}}sigueGesto(d);foco.actualiza(actores[0],grupo)}
function dibuja(){for(const a of actores)despejaVista(a,cam);r.render(esc,cam)}
const reloj=new T.Clock();let pendiente=0;
r.setAnimationLoop(()=>{if(linea){linea.cuadro(Math.min(.08,reloj.getDelta()),sucio);sucio=false;return}pendiente+=reloj.getDelta();con.update(pendiente<.05?pendiente:.016);
  const anda=actores.some(a=>a.mez._actions.some(k=>k.isRunning()&&k.getClip().duration>.05));
  if(!sucio&&!anda&&!(vida&&actores.length&&pendiente>.031))return;
  const d=Math.min(pendiente,.1);pendiente=0;const resto=actores.some(a=>Object.entries(a.vivo.actual).some(([n,v])=>Math.abs(v-(meta[n]||0))>.004));
  avanza(d);
  sucio=resto;dibuja()});
async function mira(){if(linea||cargando)return;let l;try{l=await(await fetch('/lista.json')).json()}catch{return}const s=JSON.stringify(l);if(s===firma)return;const antes=gente.find(f=>f.nombre===uno);firma=s;gente=l;const ahora=gente.find(f=>f.nombre===uno);
  if(!uno){if(gente.length)elige(gente[0].nombre)}else if(!grupo&&ahora&&JSON.stringify(antes?.versiones[version])!==JSON.stringify(ahora.versiones[version]))pon();else if(!grupo&&ahora&&!actores.length)pon();else pinta()}
ilumina(luz);await mira();setInterval(()=>document.hidden||mira(),15000);
window.visor={linea:()=>linea,entraLinea,saleLinea,camara:()=>cam,centro:()=>con.target.clone(),mira:(p,alto)=>{con.target.copy(p);cam.position.copy(p).add(new T.Vector3(0,.02,alto/2/Math.tan(cam.fov*Math.PI/360)));con.update()},biblio:()=>biblio,gesticula,visibles,haciendo:()=>haciendo,estado:()=>({uno,grupo,version,vista,gesto,luz,cara,vida,tri:actores.map(a=>Math.round(a.tri)),alto:actores.map(a=>a.alto)}),actores:()=>actores,avanza,pinta:dibuja};
