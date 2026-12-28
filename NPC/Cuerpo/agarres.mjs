// Ejes del objeto en metros. Pantalla y papel miran al -Z local.
// En la ficha se dan milímetros, después grados de giro y flexión.
import {lim,mas,menos,por,largo,norma,qbase,qentre,qinv,qpor,qrota,qeje,GRADO} from './mates.mjs'
import {vertice,deformado} from './malla.mjs'
export const X=[1,0,0], Y=[0,1,0], Z=[0,0,1]
export const giro=(e,a)=>qeje(e,a*GRADO)
const mano=(punto,giro,pulgar,dedos)=>({punto,giro,pulgar,dedos})
import {encuadre,calibrarFoto} from './fotografia.mjs'
export const AGARRES={
  beber:{objeto:'vaso',referencia:'labio',pos:[0,-100,85],giro:32,
    R:mano([-40,0,20],[0,-65],[-4,21,-41],[[44,49,32],[44,54,30],[48,53,30],[49,46,36]])},
  escribir_en_el_movil:{objeto:'movil',referencia:'ojos',pos:[-36,-334,202],giro:0,
    R:mano([-24,-24,24],[26,-12],[-12,-22,-17],[[12,21,15],[13,18,16],[15,26,18],[22,40,28]])},
  hacer_una_foto:encuadre,
  llamar_por_telefono:{objeto:'movil',referencia:'oreja',pos:[0,-59,0],giro:-45,
    R:mano([-10,-16,34],[48,-19],[-42,36,6],[[23,23,26],[22,22,23],[24,28,30],[27,29,30]])},
  tomar_nota:{objeto:'libreta',referencia:'ojos',pos:[22,-353,160],giro:0,
    L:mano([-46,-33,28],[26,-13],[-50,-18,-21],[[10,14,10],[9,17,12],[12,22,16],[15,25,18]]),
    R:mano([-45,-10,49],[7,-52],[-12,10,0],[[50,60,35],[46,68,31],[55,71,35],[62,76,45]])},
  radio:{objeto:'radio',referencia:'camisa',pos:[45,65,0],giro:0,
    R:mano([-29,-34,40],[19,-6],[-37,-9,0],[[12,26,22],[12,28,21],[14,27,22],[18,33,26]])}
}
export const tamanos={movil:[.072,.148,.012],libreta:[.137,.18,.018],radio:[.056,.082,.032],vaso:[.036,.112],boli:[.005,.13]}
export function distancia(tipo,[x,y,z]){
  const a=tamanos[tipo]
  if(tipo==='boli'||tipo==='vaso'){
    const r=Math.sqrt(x*x+z*z)-a[0],h=Math.abs(y)-a[1]/2
    return r>0&&h>0?Math.sqrt(r*r+h*h):Math.max(r,h)
  }
  const r=tipo==='movil'?.003:.002
  const u=Math.abs(x)-a[0]/2+r,v=Math.abs(y)-a[1]/2+r,w=Math.abs(z)-a[2]/2+r
  return Math.sqrt(Math.max(0,u)**2+Math.max(0,v)**2+Math.max(0,w)**2)+Math.min(0,Math.max(u,v,w))-r
}
export function forma(n,l){
  return n==='tomar_nota'&&l==='R'?'boli':AGARRES[n].objeto
}
// Ajuste en el espacio del útil. La cinemática de los dedos se calcula
// desde la pose de enlace y se contrasta con los vértices ya mezclados.
export function resolver(c,n,l){
  const a=AGARRES[n][l],tipo=forma(n,l),m=c.b[l+' Hand'],s=l==='R'?1:-1
  const h=c.d.huesos, base=c.manoRef[l].base, nudillo=h[m+7].t
  const w=[],dedos=Array.from({length:6},()=>[])
  for(const [nivel,malla] of (c.mallas||[c.d.malla]).entries())for(const parte of malla.partes)for(const i of parte.indices){
    const j=parte.j[i*4]
    if(j<m||j>m+15)continue
    const v=vertice(malla,parte,i);v.nivel=nivel
    if(v.pesos.every(k=>k.j>=(n==='llamar_por_telefono'||n==='hacer_una_foto'?m-1:m)&&k.j<=m+15))dedos[j===m?5:Math.floor((j-m-1)/3)].push(v)
  }
  if(n==='hacer_una_foto')return calibrarFoto(c,l,dedos)
  const q=[],reposo=[]
  for(let i=m;i<=m+15;i++)reposo[i]=i===m?qinv(base):qpor(reposo[h[i].padre],h[i].q)
  const par=[...a.punto,...a.giro,...a.pulgar,0,0,0,...a.dedos.flat()]
  const inicial=par.slice()
  const llamada=n==='llamar_por_telefono',pinza=llamada
  if(n==='escribir_en_el_movil'){par[2]+=13;par[4]=-3;for(let i=11;i<23;i++)par[i]=4}
  let plano
  function muneca(){
    plano=qpor(giro(Z,s*par[3]),giro(Y,s*par[4]))
    const r=qpor(qpor(plano,qbase([s,0,0],[0,0,-1])),qinv(base))
    w[m]={p:menos([s*par[0]/1000,par[1]/1000,par[2]/1000],qrota(r,nudillo)),q:r}
    const antebrazo=qpor(r,qinv(h[m].q))
    w[m-1]={p:menos(w[m].p,qrota(antebrazo,h[m].t)),q:antebrazo}
  }
  function flexiona(j){
    const inicio=m+1+j*3
    let flex=0
    for(let k=0;k<3;k++){
      const i=inicio+k,padre=w[h[i].padre],p=mas(padre.p,qrota(padre.q,h[i].t))
      const repos=qpor(qpor(w[m].q,base),reposo[i])
      let dir
      if(!j){
        const destino=[s*par[5]/1000,par[6]/1000,par[7]/1000]
        dir=norma(menos(destino,p))
        dir=qrota(giro(Y,s*([24,0,-18][k]+par[8+k])),dir)
      }else{
        flex+=par[11+3*(j-1)+k]
        const apertura=pinza?0:(2-j)*.036
        dir=qrota(plano,qrota(giro(Y,s*flex),[s,apertura,0]))
      }
      const r=qpor(qentre(qrota(repos,X),dir),repos)
      q[i]=qpor(qinv(padre.q),r)
      w[i]={p,q:r}
    }
  }
  function medir(j){
    let d=1,distal=1;const min=[1,1,1]
    for(const v of dedos[j]){
      const x=distancia(tipo,deformado(v,w))
      d=Math.min(d,x);min[v.nivel]=Math.min(min[v.nivel],x)
      if((v.a.j[v.i*4]-m)%3===0)distal=Math.min(distal,x)
    }
    return [d*1000,distal*1000,Math.max(...min)*1000]
  }
  function coste(j){
    const [d,t,max]=medir(j)
    const contacto=j<3||j<5&&tipo!=='boli'
    let e=(pinza?160:30)*Math.min(0,d+.67)**2
    // Reservar margen para los vértices compartidos con el antebrazo en pronación.
    if(llamada&&j===5)e+=80*Math.max(0,2.4-d)**2
    if(contacto)e+=(j===0?3:1)*Math.max(0,d-.45)**2
    if(pinza&&contacto&&j<3)e+=4*Math.max(0,t-1)**2
    if(contacto&&j<3)e+=(tipo==='radio'?12:1.8)*Math.max(0,max-2.35)**2
    if(j>0&&j<5&&pinza){
      const f=w[m+3*j+3],punta=mas(f.p,qrota(f.q,X),.02)
      const [x,y,z]=por(punta,1000)
      {
        e+=.35*(Math.max(0,-z-2)**2+Math.max(0,y-74)**2)
        if(j>=2)e+=.29*((x*s-40)**2+z*z)
      }
    }
    if(j===0){
      const f=w[m+3],punta=mas(f.p,qrota(f.q,X),.02)
      const error=menos([s*punta[0]*1000,punta[1]*1000,punta[2]*1000],a.pulgar)
      e+=(pinza?.5:.022)*largo(error)**2+Math.min(400,Math.max(0,t-1)**2)
    }
    return e
  }
  function evaluar(k){
    let e=0
    if(k<5){
      muneca()
      for(let j=0;j<5;j++)flexiona(j)
      for(let j=0;j<6;j++)e+=coste(j)
    }else{
      const j=k<11?0:1+Math.floor((k-11)/3)
      flexiona(j)
      e=coste(j)+(llamada?coste(5):0)
    }
    return e+(k<5?.084:k<11?.012:.006)*(par[k]-inicial[k])**2
  }
  // La yema puede alcanzar la trasera o el canto. Probar ambas aproximaciones
  // y conservar la de menor error en la malla de los tres niveles.
  let mejorPose, minimo=Infinity
  const arranques=llamada?[[48,-19],[50,-11],[44,-14]]:[[par[3],par[4]]]
  const partida=par.slice()
  for(const [angulo,giro] of arranques){
    par.splice(0,par.length,...partida)
    par[3]=angulo;par[4]=giro
    for(const paso of pinza?[8,6,5,4,4,3,3,2,2,1,1,.6,.35,.2,2,1,.6,.35,.2]:[8,6,4,3,2,1,.6,.35,.2]){
      for(const k of [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22]){
        const previo=par[k]
        let mejor=previo,valor=evaluar(k)
        for(const sentido of [-1,1]){
          par[k]=previo+paso*sentido*(k>7?1.6:1)
          if(k>=11&&par[k]<-8)continue
          if(k>=11&&llamada&&(par[k]<20.2||par[k]>39.8))continue
          const e=evaluar(k)
          if(e<valor){mejor=par[k];valor=e}
        }
        par[k]=mejor
        evaluar(k)
      }
    }
    const error=evaluar(0)
    if(error<minimo){minimo=error;mejorPose=par.slice()}
  }
  par.splice(0,par.length,...mejorPose)
  evaluar(0)
  return {...w[m],dedos:q.slice(m+1),distancias:dedos.map((_,j)=>+medir(j)[0].toFixed(2)),par}
}
