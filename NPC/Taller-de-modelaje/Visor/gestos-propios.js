// Pista local en metros, +Y arriba. El marco de la emisora tiene +Z hacia el cuerpo.
import {por,gira} from './reposo.js'
import {colocaBrazo,mundo,palmas,entre,uni,alcanza,inv,mas,menos,mezcla,eje,suave,lee,reparte,limita,percha,agarra,finaliza} from './retoques.js'
const X=[1,0,0],Y=[0,1,0],Z=[0,0,1]
const paso=(t,a,b)=>suave((t-a)/(b-a))
const tramo=(t,a,b,c,d)=>paso(t,a,b)-paso(t,c,d)
const interp=(a,b,f)=>mas(a,menos(b,a),f)
export const pulsa=t=>tramo(t,2.38,2.54,4.87,5.02)+tramo(t,6.69,6.83,7.99,8.12)
const mira=t=>tramo(t,.15,.65,1.31,1.96)+.8*tramo(t,8.22,8.8,9.42,10.05)
const escucha=t=>tramo(t,4.97,5.55,6.15,6.75)
export function caraRadio(t){
  const habla=tramo(t,2.56,2.7,4.67,4.84)+tramo(t,6.86,7,7.8,7.95)
  const voz=habla*(.56+.44*Math.sin(17*t+1.6*Math.sin(5*t)))
  return {abrir:.24*voz,labios_o:.21*voz*(1+Math.sin(9*t)),labios_anchos:.3*habla*(1-voz),
    cejas_altas:.26*voz+.34*escucha(t),mira_abajo:.95*mira(t),mira_der:.58*mira(t),mira_izq:.68*escucha(t)}
}
export function sacarRadio(d,k,base){
  const N=631,q=d.huesos.map(()=>new Float32Array(4*N)),pelvis=new Float32Array(3*N)
  const o={nombre:'emisora',hueso:13,boton:new Float32Array(N),p:new Float32Array(3*N),q:new Float32Array(4*N),ve:new Uint8Array(N).fill(1)}
  const m={nombre:'sacar_la_radio',objetos:[o],contactos:[]}
  const manos=d.quietos?null:palmas(d)
  for(let i=0;i<N;i++){
    const t=i/60,abajo=mira(t),lado=escucha(t),asiente=tramo(t,5.83,6.05,6.06,6.32)
    const peso=tramo(t,.18,1.3,8.94,10.25),respira=Math.sin(t*1.795)
    pelvis.set(base.pelvis.slice(0,3),3*i)
    d.huesos.forEach((h,j)=>q[j].set(([0,1,6,7,8,9,29,30,31,32].includes(j)?null:(d.quietos?.huesos[h.nombre]?.q.slice(0,4)??(j<11?h.q:null)))??lee(base.q,j,0),4*i))
    const w=mundo(d,q,pelvis,i)
    function mueve(j,x,y,z){
      const p=w[d.huesos[j].padre].q,u=por(eje(Y,y),por(eje(X,x),eje(Z,z)))
      q[j].set(por(inv(p),por(u,w[j].q)),i*4)
    }
    mueve(2,(d.quietos?.065:.245)*abajo,-.045*abajo,.045*peso)
    mueve(3,.014*respira+.03*abajo,.05*lado,-.026*peso)
    mueve(4,.085*abajo+.04*asiente+.025*peso,-.065*abajo+.07*lado,-.02*lado)
    mueve(5,(d.quietos?.48:.31)*abajo+.134*asiente+.059*peso,(d.radioPecho?.32:-.48)*abajo+.25*lado,-.048*lado+.018*respira)
    if(!d.quietos){
      // Los modelos antiguos carecen de reposo y traen ambos brazos en guardia.
      for(const l of [0,23]){
        const s=l?1:-1,b=11+l,abre=l?0:tramo(t,.15,.55,9.95,10.32)
        let previo=w[b-1].q
        for(const [j,dir] of [[b,[s*(.15+.23*abre),-1,-.085]],[b+1,[s*.065,-1,.26]]]){
          const antes=uni(menos(w[j+1].p,w[j].p))
          const ahora=por(entre(antes,uni(dir)),w[j].q)
          q[j].set(por(inv(previo),ahora),4*i)
          previo=ahora
        }
        const palma=manos[l?1:0],reposo=por(previo,d.huesos[b+2].q)
        const baja=por(entre(uni(gira(reposo,palma.f)),uni([s*.04,-1,.21])),reposo)
        q[b+2].set(por(inv(previo),baja),4*i)
        for(let j=b+3;j<=b+17;j++)q[j].set(d.huesos[j].q,4*i)
      }
    }else mueve(34,0,0,.03*peso)
  }
  limita(d,m,q,pelvis,N)
  const restaura=percha(d,m,q,pelvis,N,k,[])
  try{
    o.coloca=(i,g,w)=>{
      const t=i/60,mano=tramo(t,.32,1.05,9.42,10.25),cierre=d.radioPecho?tramo(t,.91,1.14,9.33,9.61):tramo(t,.98,1.27,9.2,9.5)
      const separa=tramo(t,1.15,1.35,9.12,9.32)
      const sale=tramo(t,1.26,1.67,8.84,9.2),sube=tramo(t,1.52,2.4,8.06,8.99),lado=escucha(t)
      const H=w[5],boca=mas(H.p,gira(por(H.q,inv(d.r[5].q)),[0,-.034,.113]))
      const ancla=d.radioPecho,torso=ancla&&w[ancla.j]
      const cadera=ancla?mas(torso.p,gira(torso.q,ancla.local)):mas(w[0].p,gira(por(w[0].q,inv(d.r[0].q)),d.caderaRadio))
      const fuera=ancla?mas(cadera,[-.061*sale,.031*sale,.127*sale+.024*separa]):mas(cadera,[-.04*sale-.016*separa,.093*sale,.046*sale+.023*separa])
      const alto=mas(boca,[(ancla?-.067:-.046)-.119*lado,-.068-.088*lado,(ancla?.079:.055)+.086*lado])
      const arco=4*sube*(1-sube)
      const centro=mas(interp(fuera,alto,sube),[-.025*arco,0,.091*arco])
      const giro=ancla?mezcla(por(torso.q,ancla.giro),por(eje(X,.28),por(eje(Y,2.185),eje(Z,-.43))),.48*sale+.52*sube):por(eje(Y,2.535-.35*sube),eje(Z,-.485*sube))
      o.p.set(centro,3*i);o.q.set(giro,4*i)
      const f=20*pulsa(t),j0=Math.min(19,Math.floor(f))
      o.boton[i]=g.recorrido[j0]+(f-j0)*(g.recorrido[j0+1]-g.recorrido[j0])
      // Al deslizar el pulgar por el canto, el muelle cede hasta quedar bajo la yema.
      o.boton[i]-=.0018*tramo(t,1,1.14,1.245,1.32)
        +.0018*tramo(t,9.13,9.23,9.34,9.45)
      if(!mano)return
      const orienta=por(giro,inv(g.q)),meta=menos(centro,gira(orienta,g.c))
      let polo=mas(w[11].p,ancla?[-.32+.21*sube,-.105-.205*sube,.31-.21*sube]:[-.106,-.31,-.085+.04*sube])
      if(ancla&&sube){
        const recta=gira(por(orienta,inv(d.huesos[13].q)),d.huesos[13].t)
        polo=interp(polo,menos(meta,recta),.46*sube)
      }
      const colocar=ancla?colocaBrazo:alcanza
      colocar(d,q,w,i,0,mas(meta,gira(giro,[0,0,-.091*(1-cierre)])),orienta,polo)
      // Al hablar, girar la presa completa alrededor de la carcasa.
      // Recortar sólo la muñeca despegaría la palma.
      if(ancla&&sube){
        for(let k=0;k<3;k++){
          const actual=mundo(d,q,pelvis,i,14),u=lee(q,13,i),base=d.huesos[13].q
          const ang=2*Math.acos(Math.min(1,Math.abs(por(inv(base),u)[3])))
          if(ang<=1.22)break
          const mano=por(actual[12].q,mezcla(base,u,1.22/ang))
          o.q.set(por(mano,g.q),4*i)
          colocaBrazo(d,q,w,i,0,menos(centro,gira(mano,g.c)),mano,polo)
        }
      }
      if(!ancla)reparte(d,q,i,0)
      for(let j=11;j<=13;j++)q[j].set(mezcla(por(inv(w[j-1].q),w[j].q),lee(q,j,i),mano),4*i)
      if(ancla&&mano<1){
        // El antebrazo rodea los portacargadores antes de entrar al pecho.
        const actual=mundo(d,q,pelvis,i,14),arco=4*mano*(1-mano)
        const paso=por(torso.q,inv(d.r[ancla.j].q))
        const destino=mas(meta,gira(giro,[0,0,-.091*(1-cierre)]))
        const ruta=mas(interp(w[13].p,destino,mano),gira(paso,[-.068,.025,.161]),arco)
        const guia=mas(interp(w[12].p,polo,mano),gira(paso,[-.29,0,0]),arco)
        alcanza(d,q,actual,i,0,ruta,actual[13].q,guia)
      }
      g.dedos.forEach((u,j)=>{
        const fin=j<3?mezcla(u,g.pulsado[j],pulsa(t)):u
        q[j+14].set(mezcla(lee(q,j+14,i),fin,tramo(t,.72,1.09,9.38,9.77)),4*i)
      })
    }
    agarra(d,m,q,pelvis,N,[o])
    finaliza(d,m,q,pelvis,N,[o])
  }finally{restaura()}
  return {pecho:!!d.radioPecho,n:N,q,pelvis,corr:new Float32Array(N),objetos:[o]}
}

// Muestras ponderadas de la mano en el marco de cada hueso.
// Se guardan sólo los vértices necesarios, sin retener el GLB completo.
export function preparaRadio(d,buf){
  const n=new DataView(buf).getUint32(12,true)
  const g=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,n)))
  const espesor=g.scenes[g.scene??0]?.extras?.salientePecho
  d.salientePecho=Number.isFinite(espesor)?Math.min(.15,Math.max(0,espesor)):0
  // El origen de la radio militar está junto a los mandos. Localizar
  // el centro de la carcasa sin incluir la antena.
  const nodo=g.nodes.find(o=>o.name==='radio'),ancla=nodo?.extras
  if(ancla?.hueso>0&&d.r[ancla.hueso]&&ancla.reposo?.length===4){
    const j=ancla.hueso,r=d.r[j],matriz=ancla.reposo
    const centro=matriz.slice(0,3).map(f=>f[3]-.057*f[1])
    d.radioPecho={j,local:gira(inv(r.q),menos(centro,r.p)),giro:por(nodo.rotation??inv(r.q),eje(Y,Math.PI))}
    const frente=Math.max(...g.meshes.flatMap(m=>m.primitives.map(p=>
      p.attributes.JOINTS_0!=null&&['tapadera','cincha','oliva'].includes(g.materials[p.material]?.name)
        ?g.accessors[p.attributes.POSITION].max?.[2]??0:0)),centro[2]+.024)
    if(!d.salientePecho)d.salientePecho=Math.min(.15,Math.max(0,frente-r.p[2]-.16))
  }
  const funda=g.nodes.find(p=>p.name==='pistola_en_funda')
  if(funda?.extras?.hueso===0&&funda.translation&&funda.rotation)
    d.fundaPropia={p:funda.translation,q:funda.rotation}
  const mapa=g.skins[0].joints.map(i=>d.huesos.findIndex(h=>h.nombre===g.nodes[i].name))
  const datos=i=>{
    const a=g.accessors[i],b=g.bufferViews[a.bufferView],T={5121:Uint8Array,5123:Uint16Array,5126:Float32Array}[a.componentType]
    return new T(buf,28+n+(a.byteOffset||0)+(b.byteOffset||0),a.count*(a.type==='VEC3'?3:4))
  }
  const bisagra=g.nodes.find(o=>o.name==='visera')
  if(bisagra?.translation)d.bisagra=gira(d.r[5].q,bisagra.translation)
  const casco=g.nodes.find(o=>o.name==='casco')
  if(casco?.mesh!=null){
    // Borde delantero derecho, sin incluir las correas de la barbilla.
    let mejor=Infinity
    for(const p of g.meshes[casco.mesh].primitives){
      const puntos=datos(p.attributes.POSITION)
      for(let i=0;i<puntos.length;i+=3){
        const x=puntos[i],y=puntos[i+1],z=puntos[i+2]
        if(x>-.07||z<.065||y<0)continue
        const error=Math.hypot(x+.091,z-.102,y-.04)
        if(error<mejor){
          mejor=error
          d.bordeCasco=mas(casco.translation??[0,0,0],gira(casco.rotation??[0,0,0,1],[x,y,z]))
        }
      }
    }
  }
  const piel=Array.from({length:52},()=>[]),vistos=new Set()
  // Perfil frontal del pantalón justo bajo el cinturón. Dejar libre el
  // costado cuando hay una funda adelantada o una emisora en esa zona.
  let tela=0,borde=0,estuche=0
  let radio=false,ancho=0,labio=0,oreja=0
  for(const m of g.meshes)for(const {attributes:a,material} of m.primitives){
    if(a.JOINTS_0==null||vistos.has(a.POSITION))continue
    vistos.add(a.POSITION)
    const p=datos(a.POSITION),j=datos(a.JOINTS_0),w=datos(a.WEIGHTS_0),nombre=g.materials?.[material]?.name
    for(let i=0;i<j.length;i+=4){
      const h=3*i/4,x=p[h],y=p[h+1],z=p[h+2]
      if(x<-.048&&x>-.10&&z>0&&z<.21){
        const altura=y-d.r[0].p[1]
        if(nombre==='cuero2'&&altura>.01&&altura<.074)estuche=Math.max(estuche,z-d.r[0].p[2])
        if(nombre==='sarga'&&altura>-.065&&altura<.018)tela=Math.max(tela,z-d.r[0].p[2])
        if(nombre==='nailon'&&altura>.027&&altura<.075)borde=Math.max(borde,z-d.r[0].p[2])
      }
      if(nombre==='cabeza'){
        const [u,v,w]=menos([x,y,z],d.r[5].p)
        if(Math.abs(u)<.007&&v>-.041&&v<-.035)labio=Math.max(labio,w)
        if(Math.abs(w)<.02&&v>.012&&v<.029)oreja=Math.max(oreja,-u)
      }
      if(nombre==='plastico2'&&Math.abs(x+.151)<.021&&Math.abs(y-1.04)<.016&&Math.abs(z-.133)<.015)radio=true
      if(nombre==='nailon'&&Math.abs(y-d.r[0].p[1]-.06)<.05)ancho=Math.max(ancho,-x)
      let k=i
      for(let u=i+1;u<i+4;u++)if(w[u]>w[k])k=u
      const b=mapa[j[k]]
      if(!(b>=13&&b<=28)&&!(b>=36&&b<=51))continue
      const fila=[],punto=[x,y,z]
      let suma=0
      for(let u=i;u<i+4;u++)if(w[u]>0){
        const l=mapa[j[u]],r=d.r[l]
        if(!r)continue
        suma+=w[u]
        fila.push([l,w[u],gira(inv(r.q),menos(punto,r.p))])
      }
      for(const v of fila)v[1]/=suma
      piel[b].push(fila)
    }
  }
  if(estuche<=borde+.008)estuche=0
  const adelantada=funda?.extras?.reposo?.[2]?.[3]>.04
  d.bolsillo={fondo:tela||.121,canto:borde||.133,borde:Math.max(estuche,borde||tela||.133),estuche,adelantada,ocupado:radio||adelantada}
  d.labio=[0,-.037,labio||.11]
  d.oreja=[-(oreja||.081),.023,-.003]
  d.pielRadio=piel
  const talla=ancho?ancho/.17:d.r[0].p[1]/.95
  d.caderaRadio=radio?[-.141825,.05817,.10248]:ancho?[-.078*talla,.062,.174*talla]:[-.15*talla,.058,.13*talla]
}
