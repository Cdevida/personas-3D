// Adaptación del equipo rígido en la pose que ya ha mezclado el visor.
// Todo en metros, en el espacio del personaje antes de colocarlo en fila.
import {pierna} from './linea.js'
import * as T from 'three'
import {por,gira} from './reposo.js'
import {mundo,inv,mas,menos,mezcla,eje,suave,uni,entre,colocaBrazo,orientaPalma} from './retoques.js'
const X=[1,0,0],Y=[0,1,0],Z=[0,0,1],I=[0,0,0,1]
const interp=(a,b,t)=>mas(a,menos(b,a),t)
// Las pistas que necesitan otro plano (p. ej. cubrirse por arriba) conservan la animación original.
export const usaPista=n=>/^(cubrirse_de_objetos|golpe_bajo_de_porra)/.test(n)
const cache=new Map()
export async function preparaUIP(a,pide){
  const r=a.raiz
  if(r.userData.servicio!=='UIP'||!r.getObjectByName('visera'))return
  const f=a.f.versiones[a.v],url=f.url+'?'+f.fecha
  if(!cache.has(url))cache.set(url,pide({url,sexo:r.userData.sexo==='M'?'m':'h',nombre:'equipo_uip'}).catch(e=>{cache.delete(url);throw e}))
  const d=await cache.get(url)
  if(cache.size>24)cache.delete(cache.keys().next().value)
  const huesos=d.huesos.map(h=>r.getObjectByName(T.PropertyBinding.sanitizeNodeName(h.nombre)))
  const q=huesos.map(()=>new Float32Array(4)),pelvis=new Float32Array(3)
  const tabla=r.getObjectByName('escudo'),defensa=r.getObjectByName('porra')
  const posicion=tabla?.position.clone(),base=tabla?.quaternion.clone()
  const original=defensa?.getObjectByName('defensa')
  const vara=original?.clone()
  if(vara){vara.traverse(o=>{if(o.isMesh)o.userData.suyo=o.material});vara.name='defensa_movil';vara.visible=false;r.add(vara)}
  let cinta
  if(vara){
    const material=new T.MeshStandardMaterial({color:0x151619,roughness:.88})
    cinta=new T.Mesh(new T.CylinderGeometry(.005,.005,1,6),material)
    cinta.name='fiador';cinta.userData.suyo=material;cinta.visible=false
    r.add(cinta)
  }
  // Medir el canto del GLB, incluido su grosor. El origen está en el asa.
  const limites=new T.Box3()
  tabla?.traverse(o=>{
    if(!o.isMesh)return
    if(!o.geometry.boundingBox)o.geometry.computeBoundingBox()
    limites.union(o.geometry.boundingBox)
  })
  // En el marco del asa el tablero mira a +X y su ancho corre por Z.
  const centroCanto=-(limites.min.z+limites.max.z)/2
  const ancho=limites.max.z-limites.min.z
  const alto=limites.max.y-limites.min.y
  let recogida=0,flexion=0
  const previas=huesos.map(b=>b.quaternion.clone())
  const modificados=new Set()
  function restaura(){
    if(flexion){a.pelvis.position.y=pelvis[1];flexion=0}
    for(const j of modificados)huesos[j].quaternion.copy(previas[j])
    modificados.clear()
    if(tabla){tabla.position.copy(posicion);tabla.quaternion.copy(base)}
    if(vara){if(vara.visible)defensa.visible=true;vara.visible=false;cinta.visible=false}
  }
  function fija(j,u){
    if(!modificados.has(j))previas[j].copy(huesos[j].quaternion)
    modificados.add(j)
    huesos[j].quaternion.fromArray(u)
  }
  function aplica(estado,dt=0,reposo=false){
    const b=a.biblio,n=b?.clip.name||'',t=b?.accion.time||0
    if(!estado)recogida=T.MathUtils.clamp(recogida+(reposo&&!b?-dt:dt)/1.15,0,1)
    const avance=estado?.recogida??recogida
    const descanso=tabla?.visible&&avance<1
    const pista=b?.uip&&usaPista(n)
    if(pista&&!descanso)return
    const entrega=pista?suave((avance-.68)/.32):0
    const plano=pista?tabla.quaternion.clone():null
    const fase=t/(b?.clip.duration||1),accion=descanso&&b?.uip?1:b?.accion.getEffectiveWeight()??1
    const orden=/^senalar_y_ordenar/.test(n)
    const visera=/^(bajar|subir)_la_visera/.test(n)
    const policial=b?.uip||estado||descanso&&!b
    const escudo=tabla?.visible
    if(!escudo&&!policial)return
    for(let i=0;i<huesos.length;i++)huesos[i].quaternion.toArray(q[i])
    a.pelvis.position.toArray(pelvis)
    let w=mundo(d,q,pelvis,0,37)
    const V=por(w[3].q,inv(d.r[3].q)),z=gira(V,Z)
    const yaw=estado?0:Math.atan2(z[0],z[2])*(policial?.22:.67)*suave((avance-.56)/.44)
    const frente=eje(Y,yaw),v=u=>gira(frente,u)
    function brazo(l,p,giro,codo,dedos,peso=1){
      colocaBrazo(d,q,w,0,l,p,giro,codo)
      for(let j=11+l;j<=13+l;j++)fija(j,mezcla(huesos[j].quaternion.toArray(),q[j],peso))
      if(dedos)for(let k=0;k<15;k++){
        const j=14+l+k
        fija(j,mezcla(huesos[j].quaternion.toArray(),dedos[k],peso))
      }
    }
    const empuje=estado?.empuje??(/empujar/.test(n)?.07*Math.sin(Math.PI*fase)**4:0)
    const golpe=estado?.golpe??(/golpear_el_escudo/.test(n)?Math.sin(Math.PI*fase)**6:0)
    let asa
    if(escudo){
      const hombro=w[34].p
      const baja=suave((1.26-hombro[1])/.35)
      // Centrar delante del esternón. La muñeca sigue a un lado del tablero.
      const objetivo=mas(hombro,v([-.204-centroCanto+.083*baja,0,.341+.050*baja+empuje]))
      const menton=w[5].p[1]+a.barbilla-d.r[5].p[1]
      const rodilla=Math.min(w[7].p[1],w[30].p[1])
      const arriba=menton+.021-limites.max.y
      const abajo=rodilla-.018-limites.min.y
      objetivo[1]=Math.max(-limites.min.y+.009,arriba-.5*Math.max(0,arriba-abajo))
      const giro=por(frente,por(eje(Y,.36),eje(X,Math.PI)))
      const mano=por(giro,inv(d.asa.q))
      const toma=suave((avance-.06)/.49),levanta=suave((avance-.56)/.44)
      const pie=[hombro[0]+ancho*.5+.016-centroCanto,-limites.min.y+.0004,(estado?.164:.116)+.080*suave((1.53-hombro[1])/.16)]
      // Con la tabla en tierra el asa queda por debajo del alcance de la
      // muñeca. Bajar la pelvis lo que falte sin desplazar los tobillos.
      if(descanso&&avance>.08){
        const [x,y,z]=menos(hombro,menos(pie,gira(mano,d.asa.c)))
        const radio=Math.hypot(...d.huesos[35].t)+Math.hypot(...d.huesos[36].t)-.018
        const falta=y-Math.sqrt(Math.max(0,radio*radio-x*x-z*z))
        flexion=T.MathUtils.clamp(falta,0,alto*.46)*suave((avance-.08)/.41)*suave((1-avance)/.4)
        if(flexion>0){
          a.pelvis.position.y-=flexion
          const anterior=w
          w=mundo(d,q,a.pelvis.position.toArray(new Float32Array(3)),0,37)
          for(const j of [6,29]){
            for(let k=j;k<=j+2;k++)fija(k,q[k])
            pierna(d,huesos,w,j,anterior[j+2].p,anterior[j+2].q)
          }
        }
      }
      const ancla=interp(pie,objetivo,levanta)
      ancla[2]+=.088*4*levanta*(1-levanta)
      let meta=menos(ancla,gira(mano,d.asa.c)),rot=mano,dedos=d.asa.dedos
      if(toma<1){
        const p=d.palmas[1]
        const palma=orientaPalma(p,[0,-1,0],[.12,0,1])
        const borde=mas(pie,[centroCanto,limites.max.y+.002,limites.max.x-.005])
        const inicio=menos(borde,gira(palma,p.c))
        meta=mas(interp(inicio,meta,toma),[.082,.04,-.105],4*toma*(1-toma))
        meta[1]+=.042*Math.sin(Math.PI*Math.min(1,toma*4))
        rot=mezcla(palma,mano,toma)
        dedos=d.asa.dedos.map((f,i)=>{
          const neutro=d.huesos[37+i].q
          const dobla=i<3?.12:[.28,.6,.35][i%3]
          return mezcla(por(neutro,eje(Z,dobla*(1-suave(toma*5)))),f,suave((toma-.69)/.31))
        })
      }
      const polo=mas(hombro,v(interp([.15,-.255,-.19],[.17,-.255,.23],toma)))
      // Al soltar el canto, dejar que la mano siga el antebrazo antes de
      // cerrarse otra vez. Interpolar sólo las dos presas doblaba la muñeca.
      if(toma>0&&toma<1){
        colocaBrazo(d,q,w,0,23,meta,rot,polo)
        const neutra=por(por(por(w[33].q,q[34]),q[35]),d.huesos[36].q)
        rot=mezcla(rot,neutra,.68*suave(toma/.26)*suave((1-toma)/.2))
      }
      brazo(23,meta,rot,polo,dedos,1-entrega)
      const codo=por(w[33].q,q[34]),ante=por(codo,q[35])
      const punto=mas(w[34].p,gira(codo,d.huesos[35].t))
      const local=mas(d.huesos[36].t,gira(q[36],d.asa.c))
      asa=mas(punto,gira(ante,local))
      // El escudo permanece inmóvil mientras la mano baja hasta el asa.
      tabla.position.fromArray(descanso?gira(inv(ante),menos(interp(ancla,asa,levanta),punto)):local)
      tabla.quaternion.fromArray(por(inv(ante),por(frente,eje(Y,-Math.PI/2))))
    }
    if(pista){
      tabla.position.lerp(posicion,entrega)
      tabla.quaternion.slerp(plano,entrega)
      return
    }
    if(!policial)return
    const S=w[11].p,abierta=d.abierta,centro=w[3].p
    const libre=()=>brazo(23,mas(w[34].p,v([.09,-.49,.082])),orientaPalma(d.palmas[1],v([-1,0,0]),v([0,-1,.16])),mas(w[34].p,v([.14,-.27,-.11])),d.libre,accion)
    if(!escudo)libre()
    if(orden||estado?.capitan){
      const manda=estado?.manda??suave(fase/.26)*suave((1-fase)/.28),alto=estado?.alto??0
      const peso=manda+alto
      const dir=interp([-.16,-.95,.16],[-.32,.08,.94],manda)
      const p=interp(dir,[-.3,.46,.74],alto)
      const normal=interp(interp([1,0,0],[.22,-1,0],manda),[0,0,1],alto)
      const dedos=interp(p,[0,1,0],alto)
      brazo(0,mas(S,v(p),.51),orientaPalma(d.palmas[0],v(normal),v(dedos)),mas(S,v([-.19,-.29,.032])),abierta,accion)
      return
    }
    const toca=estado?.toca??(visera?suave((fase-.04)/.28)*suave((.97-fase)/.32):0)
    const bajo=mas(S,v([-.111,-.455,.132]))
    if(descanso&&!estado){
      const f=1-suave(avance)
      bajo[1]-=.039*f
      bajo[2]+=.031*f
    }
    if(!vara&&!toca&&!visera)return
    const apoyo=asa??mas(centro,v([-.045,-.09,.427]))
    const destino=mas(apoyo,v([-.047,.13,.119]))
    const inicio=mas(bajo,v([.012,-.014,-.094]))
    const meta=mas(interp(inicio,mas(apoyo,v([-.211,-.109,-.202])),golpe),v([-.034,0,-.146]),4*golpe*(1-golpe))
    const abajo=uni(v(interp([-.15,-.88,-.43],[-.045,-1,.025],descanso&&!estado?1-suave(avance):0)))
    const dir=uni(menos(destino,mas(apoyo,v([-.211,-.109,-.202]))))
    // Girar el puño y la defensa en bloque, sin retorcer la muñeca en mitad del arco.
    const orienta=(e,angulo)=>por(entre(v([0,-1,0]),e),por(frente,eje(Y,angulo)))
    let giro=mezcla(orienta(abajo,2.1),orienta(dir,4.99),golpe)
    // Recoger el arco por el interior para librar el escudo del vecino.
    giro=por(eje(Y,.36*4*golpe*(1-golpe)),giro)
    let ejeVara=gira(giro,[0,-1,0])
    const enMano=por(giro,inv(d.mango.q))
    const conVara=estado||!visera
    let mano=conVara?enMano:orientaPalma(d.palmas[0],v([1,0,0]),v([0,-1,.12]))
    let ruta=conVara?menos(meta,gira(mano,d.mango.c)):bajo
    let dedos=conVara?d.mango.dedos:d.pinza
    let polo=v([-.19,-.271,-.077])
    if(toca){
      const h=w[5],visor=a.equipo.piezas.get('visera').o
      const rot=por(h.q,visor.quaternion.toArray())
      const borde=mas(mas(h.p,gira(h.q,visor.position.toArray())),gira(rot,[-.103,-.126,.108]))
      const pinza=orientaPalma(d.palmas[0],v([1,0,.12]),v([.15,.85,-.44]))
      const p=menos(borde,gira(pinza,d.palmas[0].c))
      ruta=mas(interp(ruta,p,toca),v([-.106,0,.256]),4*toca*(1-toca))
      const puente=orientaPalma(d.palmas[0],v([1,0,0]),v([0,.31,1]))
      mano=toca<.48?mezcla(mano,puente,toca/.48):mezcla(puente,pinza,(toca-.48)/.52)
      dedos=dedos.map((q,i)=>mezcla(q,d.pinza[i],suave(toca*4)))
      polo=interp(polo,v([-.28,-.125,.095]),toca)
    }
    brazo(0,ruta,mano,mas(S,polo),dedos,accion)
    if(!vara||!conVara)return
    const u=por(w[10].q,q[11]),f=por(u,q[12]),m=por(f,q[13])
    const centroReal=mas(mas(mas(S,gira(u,d.huesos[12].t)),gira(f,d.huesos[13].t)),gira(m,d.mango.c))
    // Al abrir la mano para la visera, la defensa cuelga de la muñequera.
    const cuelga=suave(toca*5)
    ejeVara=uni(interp(ejeVara,v([-.16,-1,.06]),cuelga))
    if(cuelga)giro=orienta(ejeVara,2.1)
    vara.position.fromArray(interp(mas(centroReal,ejeVara,.076),mas(ruta,v([-.053,-.122,0])),cuelga))
    vara.quaternion.fromArray(giro)
    if(cuelga>0){
      const extremo=new T.Vector3().fromArray(mas(vara.position.toArray(),ejeVara,-.103))
      const muneca=new T.Vector3().fromArray(mas(mas(S,gira(u,d.huesos[12].t)),gira(f,d.huesos[13].t)))
      cinta.position.copy(extremo).lerp(muneca,.5)
      cinta.scale.y=extremo.distanceTo(muneca)
      cinta.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),extremo.sub(muneca).normalize())
      cinta.visible=true
    }
    vara.visible=accion>.52;defensa.visible=!vara.visible
  }
  a.uip={restaura,aplica,d,huesos}
}
