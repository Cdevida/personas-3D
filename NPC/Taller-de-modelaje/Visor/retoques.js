import {familias,porte} from './familias.js'
// Correcciones sobre los movimientos de la Biblioteca: brazo libre junto al cuerpo, mano a la espalda al hablar y palmadas que se tocan.
import {por,gira} from './reposo.js';
const R=180/Math.PI,inv=q=>[-q[0],-q[1],-q[2],q[3]],mas=(a,b,k=1)=>a.map((x,i)=>x+b[i]*k),menos=(a,b)=>a.map((x,i)=>x-b[i]),pto=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],largo=a=>Math.hypot(...a),uni=a=>{const l=largo(a)||1;return a.map(x=>x/l)},cruz=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const lim=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),suave=x=>{x=lim(x);return x*x*(3-2*x)},mezcla=(a,b,f)=>{const g=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3]<0?-f:f,r=[0,1,2,3].map(k=>a[k]*(1-f)+b[k]*g),l=Math.hypot(...r);return r.map(x=>x/l)};
const entre=(a,b)=>{const c=cruz(a,b),q=[...c,1+pto(a,b)],l=Math.hypot(...q);return l<1e-5?[0,0,0,1]:q.map(x=>x/l)},parte=(q,f)=>mezcla([0,0,0,1],q,f);
const lee=(q,j,i)=>Array.from(q[j].subarray(4*i,4*i+4)),brazo=l=>Array.from({length:19},(_,k)=>10+l+k);
function mundo(d,q,pelvis,i,hasta=54){const w=[];for(let j=0;j<hasta;j++){const h=d.huesos[j],a=w[h.padre],u=lee(q,j,i);w[j]=a?{p:mas(gira(a.q,h.t),a.p),q:por(a.q,u)}:{p:Array.from(pelvis.subarray(3*i,3*i+3)),q:u}}return w}
// Los objetos de escena tienen la trayectoria en el mundo. Aunque no
// cuelguen del hueso, tampoco se puede dejar caer el brazo que los mueve.
const escena=(m,l)=>m.objetos.some(o=>o[l?'izq':'der']!=null)||
  m.objetos.some(o=>!(o.hueso>0)&&o.claves)&&!m.objetos.some(o=>o.hueso===13||o.hueso===36)
const ocupada=(m,j)=>escena(m,j-13)||m.objetos.some(o=>o.hueso===j)||m.presas?.some(p=>p.j===j)||m.contactos.some(c=>c.hueso===j);

// Giros de brazos y manos de una animación del modelo, con el peso de su corrección de ropa.
export function animacion(buf,nombre){
  const v=new DataView(buf),n=v.getUint32(12,true),g=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,n))),a=g.animations?.find(a=>a.name===nombre);if(!a)return null;
  const datos=i=>{const o=g.accessors[i],b=g.bufferViews[o.bufferView],c=o.count*{SCALAR:1,VEC3:3,VEC4:4}[o.type];return o.componentType===5126?Float32Array.from({length:c},(_,k)=>v.getFloat32(28+n+(b.byteOffset??0)+(o.byteOffset??0)+4*k,true)):null};
  const s={huesos:{},corr:null,dura:0};
  for(const c of a.channels){const x=a.samplers[c.sampler],nodo=g.nodes[c.target.node];if(x.interpolation==='CUBICSPLINE')continue;
    if(c.target.path==='rotation'){const t=datos(x.input),q=datos(x.output);if(t&&q){s.huesos[nodo.name]={t,q};s.dura=Math.max(s.dura,t.at(-1))}}
    else if(c.target.path==='weights'&&!s.corr){const N=g.meshes[nodo.mesh].extras?.targetNames??[],k=N.indexOf('corr_espalda'),q=datos(x.output);if(k>=0&&q)s.corr={t:datos(x.input),v:q.filter((_,i)=>i%N.length===k)}}}
  // Los huesos que la animación no mueve se quedan como están en el esqueleto.
  for(const i of g.skins[0].joints){const x=g.nodes[i];s.huesos[x.name]??={t:new Float32Array(1),q:Float32Array.from(x.rotation??[0,0,0,1])}}
  return s}
const tramo=(t,x)=>{let i=0;while(i<t.length-2&&t[i+1]<x)i++;return[i,t.length>1?lim((x-t[i])/(t[i+1]-t[i])):0]};
const giroEn=(k,x)=>{const[i,f]=tramo(k.t,x),a=Array.from(k.q.subarray(4*i,4*i+4));return f?mezcla(a,Array.from(k.q.subarray(4*i+4,4*i+8)),f):a};

// El brazo que no hace nada se queda a lo largo del cuerpo. Si en todo el gesto no sube, se relaja entero; si sube a ratos, solo cuando cuelga.
export function relaja(d,m,q,pelvis,N,quieto){
  if(!quieto||/bolsillo|cinturon|manos_atras|mano_en_la_barriga/.test(m.nombre)||m.velocidad||m.lateral||m.silla)return;
  const baja=x=>1-suave(x),altura=d.huesos[0].t[1];
  for(const l of[0,23]){
    const mano=13+l;if(ocupada(m,mano)||l&&porte.has(m.nombre))continue;
    const peso=new Float32Array(N);let tope=0,agacha=1;
    for(let i=0;i<N;i++){const w=mundo(d,q,pelvis,i,38),a=(x,y)=>{const v=menos(w[y].p,w[x].p);return Math.acos(lim(-v[1]/largo(v),-1,1))*R},s=a(11+l,12+l),c=a(12+l,mano),alto=suave((pelvis[3*i+1]/altura-.86)/.08);
      peso[i]=baja((s-24)/18)*baja((c-38)/26)*alto;tope=Math.max(tope,w[mano].p[1]-w[0].p[1]);agacha=Math.min(agacha,alto)}
    const libre=tope<.14&&agacha>.95;
    for(let i=0;i<N;i++){let f=.95;if(!libre){let s=0,c=0;for(let k=-8;k<=8;k++){const t=i+k;if(t>=0&&t<N){s+=peso[t];c++}}f=.92*s/c}if(f<.002)continue;
      for(const j of brazo(l)){const b=quieto.huesos[d.huesos[j].nombre];if(b)q[j].set(mezcla(lee(q,j,i),Array.from(b.q.subarray(0,4)),f),4*i)}}
  }}

// Al hablar o atender, unas veces mueve la mano y otras se la lleva a la espalda, por el recorrido que trae el modelo.
const CHARLA=/hablar|escuchar|indicar|comentar|pedir_(calma|la_doc)|pensar|esperar$|mirar_alrededor|inquieto|cambiar_el_peso|negar|asentir/,azar=(a,b)=>a+Math.random()*(b-a);
export function espalda(d,m,q,N,clip,corr){
  if(clip&&m.nombre==='manos_atras'){
    for(let i=0;i<N;i++){
      for(const l of [0,23])for(const j of brazo(l)){
        const k=clip.huesos[d.huesos[j].nombre]
        if(k)q[j].set(giroEn(k,clip.dura),4*i)
      }
      corr[i]=clip.corr?.v.at(-1)??0
    }
    return
  }
  // En el comentario breve el turno ocuparía toda la pista y dejaría
  // la mano fija en la culata. Conservar el acompañamiento original.
  if(!clip||!CHARLA.test(m.nombre)||m.velocidad||m.nombre==='comentar')return;
  const libres=[0,23].filter(l=>!ocupada(m,13+l));if(!libres.length)return;
  const D=clip.dura,E=.55,turnos=[];
  if(N/60<9){if(Math.random()<.5)turnos.push({l:libres[Math.floor(azar(0,libres.length))],a:-99,b:999})}
  else{let t=azar(1.5,3),l=libres[Math.floor(azar(0,libres.length))];
    while(1){const queda=azar(2.8,5.5),fin=t+E+D+queda+D+E;if(fin>N/60-.5)break;const dos=libres.length>1&&Math.random()<.2;for(const k of dos?libres:[l])turnos.push({l:k,a:t,b:fin});if(libres.length>1)l=23-l;t=fin+azar(1.5,3.5)}}
  for(const{l,a,b}of turnos)for(let i=Math.max(0,Math.ceil(a*60));i<Math.min(N,b*60);i++){
    const t=i/60,f=suave(Math.min(t-a,b-t)/E),x=lim(Math.min(t-a-E*.6,b-t-E*.6),0,D);
    for(const j of brazo(l)){const k=clip.huesos[d.huesos[j].nombre];if(k)q[j].set(mezcla(lee(q,j,i),giroEn(k,x),f),4*i)}
    if(clip.corr){const[k,u]=tramo(clip.corr.t,x),v=clip.corr.v;corr[i]=Math.max(corr[i],f*(v[k]*(1-u)+(v[k+1]??v[k])*u))}}
}

// Palmadas: en cada acercamiento las palmas llegan a tocarse, enfrentadas y sin cruzarse.
function palmas(d){return[0,23].map(l=>{
  const h=d.huesos,j=13+l,en=k=>{let p=h[k].t,a=h[k].padre;while(a!==j){p=mas(gira(h[a].q,p),h[a].t);a=h[a].padre}return p},raices=[4,7,10,13].map(k=>en(j+k)),punta=[6,9,12,15].map(k=>en(j+k)),medio=a=>a.reduce((s,p)=>mas(s,p,1/a.length),[0,0,0]);
  const f=uni(medio(raices)),s=menos(raices[3],raices[0]);let n=uni(cruz(f,s));if(pto(n,menos(medio(punta),medio(raices)))<0)n=n.map(x=>-x);
  // Grosor de la palma: los puntos de piel de la mano que más sobresalen hacia ese lado.
  const c=mas([0,0,0],medio(raices),.72),g=Math.max(.008,...(d.suela[j]??[]).filter(p=>largo(menos(p,mas(c,n,pto(menos(p,c),n))))<.045).map(p=>pto(menos(p,c),n)));
  return{j,f,n,c:mas(c,n,Math.min(g,.03))}})}
function alcanza(d,q,w,i,l,meta,giro,polo){
  const s=11+l,c=12+l,m=13+l,a=w[s].p,b=w[c].p,A=largo(d.huesos[c].t),B=largo(d.huesos[m].t),v=menos(meta,a),D=lim(largo(v),Math.abs(A-B)+.001,A+B-.001),e=uni(v),x=(A*A-B*B+D*D)/(2*D),po=menos(polo??b,a),pl=uni(mas(po,e,-pto(po,e))),codo=mas(mas(a,e,x),pl,Math.sqrt(Math.max(0,A*A-x*x))),fin=mas(a,e,D);
  const qs=por(entre(uni(menos(b,a)),uni(menos(codo,a))),w[s].q),b2=mas(gira(qs,d.huesos[c].t),a),qc0=por(entre(uni(menos(b,a)),uni(menos(codo,a))),w[c].q),m0=mas(gira(qc0,d.huesos[m].t),b2),qc1=por(entre(uni(menos(m0,b2)),uni(menos(fin,b2))),qc0);
  // La mitad del giro de la mano la hace el antebrazo, para que la muñeca no se retuerza.
  const eje=uni(d.huesos[m].t),dl=por(por(inv(qc1),giro),inv(d.huesos[m].q)),tw=[...eje.map(x=>x*pto(dl,eje)),dl[3]],tl=Math.hypot(...tw),qc=tl>.01?por(qc1,parte(tw.map(x=>x/tl),.5)):qc1;
  q[s].set(por(inv(w[d.huesos[s].padre].q),qs),4*i);q[c].set(por(inv(qs),qc),4*i);q[m].set(por(inv(qc),giro),4*i)}
// Desfase de las palmas a lo ancho de la mano. Igualamos la piel de ambas
// en la zona de solape sin juntar los centros de las muñecas.
function apoyoPalmas(d,P){
  const nubes=P.map((p,k)=>{
    const s=k?1:-1,q=orientaPalma(p,[-s,0,0],[0,.72,.7])
    const puntos=d.pielRadio[p.j].flatMap(f=>f.length===1?[f[0][2]]:[])
    return (puntos.length?puntos:d.suela[p.j]).map(a=>mas(gira(q,menos(a,p.c)),[0,s*.021,-s*.021]))
  })
  let tope=-.012
  for(const a of nubes[0])for(const b of nubes[1]){
    const r=(a[1]-b[1])**2+(a[2]-b[2])**2
    if(r<.000064)tope=Math.max(tope,a[0]-b[0]-r*18)
  }
  return lim(tope/2-.0006,-.005,.005)
}
export function aplaude(d,m,q,pelvis,N){
  if(!/aplaud|palmas/.test(m.nombre))return null;
  const P=palmas(d),F=[],D=new Float32Array(N);
  for(let i=0;i<N;i++){const w=mundo(d,q,pelvis,i,54),x=P.map(p=>({c:mas(gira(w[p.j].q,p.c),w[p.j].p),n:gira(w[p.j].q,p.n),f:gira(w[p.j].q,p.f)}));F.push({w,x});D[i]=largo(menos(x[1].c,x[0].c))}
  const golpes=[];for(let i=0;i<N;i++){let ok=D[i]<.3;for(let k=Math.max(0,i-6);ok&&k<=Math.min(N-1,i+6);k++)if(D[k]<D[i]||D[k]===D[i]&&k<i)ok=false;if(ok)golpes.push(i)}
  if(!golpes.length)return{golpes,D,P};
  const palmasDeFrente=['aplaudir','palmas_de_pie'].includes(m.nombre)
  const separacion=palmasDeFrente?apoyoPalmas(d,P):0
  for(let i=0;i<N;i++){let k=golpes.findIndex(g=>g>=i);const b=golpes[k<0?golpes.length-1:k],a=golpes[k<0?golpes.length-1:Math.max(0,k-1)],u=b>a?lim((i-a)/(b-a)):0,base=D[a]*(1-u)+D[b]*u,lejos=Math.max(golpes[0]-i,i-golpes.at(-1),0),e=1-suave(lejos/24);if(!e)continue;
    const{w,x:[r,z]}=F[i],hueco=D[i]-Math.min(base,D[i])*e,cerca=(1-suave(hueco/.16))*e,dir=uni(menos(z.c,r.c)),frente=uni(menos(r.n,z.n)),eje=uni(mas(dir.map(x=>x*(1-.6*cerca)),frente,.6*cerca)),M=mas(r.c,z.c).map(x=>x/2),dedos=uni(mas(r.f,z.f));
    for(const[k,h]of[r,z].entries()){const p=P[k],l=k*23,s=k?1:-1,g=por(parte(entre(h.n,eje.map(x=>-s*x)),cerca),w[p.j].q),f=gira(g,p.f),pl=v=>uni(mas(v,eje,-pto(v,eje))),g2=por(parte(entre(pl(f),pl(dedos)),.75*cerca),g),c=mas(M,eje,s*hueco/2),meta=menos(c,gira(g2,p.c));
      if(palmasDeFrente){
        const V=por(w[3].q,inv(d.r[3].q)),v=a=>gira(V,a)
        const mano=orientaPalma(p,v([-s,0,0]),v([0,.72,.7]))
        const centro=mas(w[3].p,v([s*(separacion+Math.min(.18,hueco*.49)),.026+s*.021,.336-s*.021+d.salientePecho+(d.radioPecho?.016:0)]))
        const destino=menos(centro,gira(mano,p.c))
        colocaBrazo(d,q,w,i,l,destino,mano,mas(w[p.j-2].p,v(d.radioPecho?[s*.38,-.145,.27]:[s*.115,-.26,.085])))
        for(let j=p.j-2;j<=p.j;j++)q[j].set(mezcla(por(inv(w[j-1].q),w[j].q),lee(q,j,i),e),4*i)
      }else alcanza(d,q,w,i,l,mas(w[p.j].p,menos(meta,w[p.j].p),e),g2);
      // Los dedos se estiran al chocar, para que dé con la palma y no con el puño.
      for(let j=p.j+4;j<=p.j+15;j++){const o=lee(q,j,i);q[j].set(mezcla(o,palmasDeFrente?por(d.huesos[j].q,[0,0,Math.sin(-.085),Math.cos(.085)]):d.huesos[j].q,(palmasDeFrente?1:.7)*cerca),4*i)}}}
  for(let v=0;v<4;v++)for(const l of[0,23])for(const j of[11+l,12+l,13+l])for(let i=1;i<N-1;i++){const a=lee(q,j,i-1),b=lee(q,j,i),c=lee(q,j,i+1),g=(x,y)=>2*Math.acos(Math.min(1,Math.abs(x.reduce((s,u,k)=>s+u*y[k],0))))*R;if(g(a,b)>11||g(b,c)>11)q[j].set(mezcla(b,mezcla(a,c,.5),.5),4*i)}
  return{golpes,D,P}}

// Encogerse de hombros: suben de verdad, con los codos doblados, las palmas hacia arriba y la cabeza ladeada.
export function encoge(d,m,q,pelvis,N){
  if(m.nombre!=='encogerse_de_hombros')return;
  const P=palmas(d),Z=(q,j,i,padre,eje,a)=>{const s=Math.sin(a/2),r=[...eje.map(x=>x*s),Math.cos(a/2)];q[j].set(por(por(por(inv(padre),r),padre),lee(q,j,i)),4*i)},T=(N-1)/60;
  for(let i=0;i<N;i++){const t=i/60,e=suave((t-.08)/.34)*(1-suave((t-T+.62)/.5));if(!e)continue;
    let w=mundo(d,q,pelvis,i,54);
    Z(q,5,i,w[4].q,[0,0,1],.13*e);Z(q,4,i,w[3].q,[1,0,0],.07*e);
    for(const l of[0,23])Z(q,10+l,i,w[d.huesos[10+l].padre].q,[0,0,1],(l?1:-1)*.42*e);
    w=mundo(d,q,pelvis,i,54);
    for(const[k,p]of P.entries()){const s=k?1:-1,l=k*23,a=w[11+l].p,L=largo(d.huesos[12+l].t)+largo(d.huesos[p.j].t),n=uni([s*.25,1,.3]),f0=[s*.62,-.1,.78],f=uni(mas(f0,n,-pto(f0,n))),h=w[p.j].q,g=por(entre(uni(gira(h,p.n)),n),h),pf=uni(gira(g,p.f)),pl=uni(mas(pf,n,-pto(pf,n)));
      const giro=mezcla(h,por(entre(pl,f),g),e),meta=mas(w[p.j].p,menos(mas(a,[s*.36*L,-.55*L,.42*L]),w[p.j].p),e);
      alcanza(d,q,w,i,l,meta,giro)}}
}

// Brazos cruzados: cada mano coge el brazo contrario por fuera, encima del codo, y un antebrazo descansa sobre el otro.
function grueso(d,l,donde,hacia){const j=11+l,L=largo(d.huesos[j+1].t),e=uni(d.huesos[j+1].t),o=[];
  for(const s of d.superficies)for(let i=0;i<s.p.length/3;i++){let k=4*i;for(let u=k+1;u<4*i+4;u++)if(s.w[u]>s.w[k])k=u;const h=s.indice[s.j[k]];if(h!==j&&h!==j+1)continue;
    const p=gira(inv(d.r[j].q),menos([s.p[3*i],s.p[3*i+1],s.p[3*i+2]],d.r[j].p)),x=pto(p,e);if(Math.abs(x-donde*L)>.022)continue;const r=mas(p,e,-x),n=largo(r);if(n<.09&&pto(r,hacia)/n>.8)o.push(n)}
  o.sort((a,b)=>a-b);return o.length?o[Math.floor(o.length*.85)]:.048}
// Hallado probando 10.000 posturas: los antebrazos se apoyan sin meterse uno en otro ni en el pecho.
export const AJUSTE={alto:[.57,.645],lado:[.627,.15],px:[.452,.408],py:[-.134,-.194],pz:[.5,.267],hombro:.038,cierre:.6};
export function orientaPalma(p,n,f){
  n=uni(n)
  const g=entre(p.n,n),u=uni(mas(f,n,-pto(n,f)))
  return por(entre(uni(gira(g,p.f)),u),g)
}
// Con el casco, acercar la punta del dedo medio al borde de la calota.
// Conservar también el saludo original para quitarlo sin reiniciar el gesto.
export function ajustaEquipo(d,m,q,pelvis,N){
  if(m.nombre==='saludo_militar'&&d.bordeCasco){
    const antes={11:q[11].slice(),12:q[12].slice(),13:q[13].slice()}
    for(let i=0;i<N;i++){
      const w=mundo(d,q,pelvis,i,23),h=w[5],mano=w[13]
      const f=suave((i-33)/13)*suave((N-32-i)/13)
      if(!f)continue
      const borde=mas(h.p,gira(h.q,d.bordeCasco))
      const punta=mas(w[22].p,uni(menos(w[22].p,w[21].p)),.022)
      const destino=mas(mano.p,menos(borde,punta))
      colocaBrazo(d,q,w,i,0,destino,mano.q,w[12].p)
      for(const j of [11,12,13])q[j].set(mezcla(lee(antes,j,i),lee(q,j,i),f),4*i)
    }
    return antes
  }
  if(/^(subir|bajar)_la_visera/.test(m.nombre)){
    const palma=palmas(d)[0]
    for(let i=0;i<N;i++){
      const t=i/(N-1),peso=suave((t-.05)/.26)-suave((t-.65)/.3)
      if(!peso)continue
      const w=mundo(d,q,pelvis,i),h=w[5],V=por(h.q,inv(d.r[5].q))
      const u=suave((t-.33)/.3),abre=m.nombre.startsWith('subir')?u:1-u
      const arco=eje([1,0,0],-96*abre/R)
      const borde=mas(h.p,gira(V,mas(d.bisagra??[0,.108,0],gira(arco,[-.11,-.146,.14]))))
      const giro=orientaPalma(palma,gira(V,[1,0,0]),gira(V,[0,.92,-.38]))
      const meta=menos(borde,gira(giro,palma.c))
      colocaBrazo(d,q,w,i,0,meta,giro,mas(w[11].p,gira(V,[-.25,-.13,.14])))
      for(let j=11;j<=13;j++)q[j].set(mezcla(por(inv(w[j-1].q),w[j].q),lee(q,j,i),peso),4*i)
    }
  }
  if(d.radioPecho&&m.nombre==='manos_atras'){
    for(let i=0;i<N;i++){
      const w=mundo(d,q,pelvis,i),atras=gira(por(w[0].q,inv(d.r[0].q)),[0,0,-1])
      for(const l of [0,23]){
        const mano=w[13+l]
        brazoCalle(d,q,w,i,l,mas(mano.p,atras,.037),mano.q,mas(w[12+l].p,atras,.037),78)
      }
    }
  }
}
// Superficie ya doblada. En el codo la sección de la manga deja de ser
// circular y puede haber varios centímetros entre la tela y el bíceps.
function mangaDoblada(d,w,j,centro){
  const nube=[]
  for(const s of d.superficies)for(let i=0;i<s.p.length/3;i++){
    let k=4*i
    for(let b=k+1;b<4*i+4;b++)if(s.w[b]>s.w[k])k=b
    const h=s.indice[s.j[k]]
    if(h!==j&&h!==j+1)continue
    const v=[s.p[3*i],s.p[3*i+1],s.p[3*i+2]]
    let punto=[0,0,0]
    for(let b=4*i;b<4*i+4;b++)if(s.w[b]){
      const l=s.indice[s.j[b]],r=d.r[l]
      if(!w[l])continue
      const local=gira(inv(r.q),menos(v,r.p))
      punto=mas(punto,mas(w[l].p,gira(w[l].q,local)),s.w[b])
    }
    if(largo(menos(punto,centro))<.173)nube.push(punto)
  }
  return p=>{
    let m=.01
    for(const v of nube){
      const x=v[0]-p[0],y=v[1]-p[1],z=v[2]-p[2]
      m=Math.min(m,x*x+y*y+z*z)
    }
    return Math.sqrt(m)
  }
}
// Cada palma busca la manga contraria. La izquierda rodea el codo,
// la derecha se apoya más arriba. Conservar los polos del cruce original.
function posaManos(d,q,pelvis,i,P,perfil){
  const inicial=mundo(d,q,pelvis,i,37)
  const X=uni(menos(inicial[34].p,inicial[11].p)),Z=uni(cruz(X,[0,1,0])),Y=cruz(Z,X)
  perfil??=[{},{}]
  for(let paso=0;paso<3;paso++)for(const k of [1,0]){
    const p=P[k],l=k*23,j=34-l,s=k?-1:1,datos=perfil[k]
    const w=mundo(d,q,pelvis,i,37),a=w[j].p,b=w[j+1].p,u=menos(b,a)
    const n=uni(mas(mas(Z,X,s*(k?.58:.62)),Y,k?.07:.25))
    if(!datos.radios)datos.radios=[.55,.76,.95].map(t=>grueso(d,23-l,t,gira(inv(w[j].q),n)))
    const [alto,medio,bajo]=datos.radios
    const centro=mas(a,u,k?1.01:.62)
    const dir=uni(mas(X.map(x=>s*x),Y,k?.72:.24))
    const giro=orientaPalma(p,n.map(x=>-x),dir)
    const mano=menos(mas(centro,n,k?bajo-(d.salientePecho?.011:.018):alto+.002),gira(giro,p.c))
    colocaBrazo(d,q,w,i,l,mano,giro,inicial[12+l].p)
    if(paso<2)continue
    if(!datos.dedos){
      const cerca=mangaDoblada(d,w,j,centro)
      const distancia=P=>{
        const r=menos(P,a),t=pto(r,u)/pto(u,u)
        const radio=alto+(medio-alto)*lim((t-.55)/.21)+(bajo-medio)*lim((t-.76)/.19)
        return largo(mas(r,u,-lim(t)))-radio
      }
      const dedos=[]
      for(let h=17+l;h<=26+l;h+=3){
        let coste=Infinity,mejor
        for(let z=0;z<=25;z++){
          const f=z/25
          const giros=[-.19+.99*f,.08+.82*f,.04+.47*f].map((x,b)=>por(d.huesos[h+b].q,eje([0,0,1],x)))
          const hueco=[.1,.1,.1]
          let punta=.1
          for(const [b,v] of pielDedo(d,[0,0,0,1],[0,0,0],h,giros))
            {
              const punto=mas(mano,gira(giro,v))
              hueco[b]=Math.min(hueco[b],distancia(punto))
              if(b===2)punta=Math.min(punta,cerca(punto))
            }
          const nota=4*punta**2+.00008*f*f+hueco.reduce((s,x)=>s+Math.min(0,x+.004)**2,0)
          if(nota<coste){coste=nota;mejor=giros}
        }
        dedos.push(...mejor)
      }
      datos.dedos=dedos
    }
    datos.dedos.forEach((g,b)=>q[17+l+b].set(g,4*i))
  }
  return perfil
}
function cruzaBajo(d,q,pelvis,N){
  let perfil
  const P=palmas(d)
  const margen=d.radioPecho?Math.max(.11,d.salientePecho-.038):d.salientePecho
  for(let i=0;i<N;i++){
    // Adelantar también la clavícula. Si sólo se eleva el codo,
    // la muñeca vuelve hacia la emisora al apoyarse en la otra manga.
    if(d.salientePecho){
      const pose=mundo(d,q,pelvis,i,37)
      const arriba=uni(cruz(uni(cruz(menos(pose[34].p,pose[11].p),[0,1,0])),menos(pose[34].p,pose[11].p)))
      for(const b of [10,33]){
        const a=Math.asin(lim(.72*margen/largo(d.huesos[b+1].t),0,.41))
        const rot=por(eje(arriba,b===10?a:-a),pose[b].q)
        q[b].set(por(inv(pose[d.huesos[b].padre].q),rot),4*i)
      }
    }
    const w=mundo(d,q,pelvis,i),X=uni(menos(w[34].p,w[11].p)),Z=uni(cruz(X,[0,1,0])),Y=cruz(Z,X)
    const v=(x,y,z)=>mas(mas(X.map(a=>a*x),Y,y),Z,z)
    const escala=largo(menos(w[34].p,w[11].p))/.37
    // Un antebrazo por encima del otro. El codo contrario sirve de referencia a la palma.
    const codos=P.map((p,k)=>{
      const s=k?1:-1,A=w[p.j-2].p
      const extra=margen
      const dir=uni(v(-s*(k?.121:.063), (k?-.23:-.147)+.52*extra,(k?.203:.24)+extra))
      return mas(A,dir,largo(d.huesos[p.j-1].t))
    })
    for(let k=0;k<2;k++){
      const p=P[k],l=k*23,s=k?1:-1,h=p.j
      const op=w[34-l].p,fin=codos[1-k],L=largo(d.huesos[h].t)
      const apoyo=mas(op,menos(fin,op),k?1.04:.56)
      const f=uni(v(-s,k?1.26:.2,-.48)),normal=uni(v(s*.34,k?-.14:-.19,-1))
      const giro=orientaPalma(p,normal,f)
      const meta=menos(mas(apoyo,normal,-(k?.056:.098)*escala),gira(giro,p.c))
      const u=uni(menos(d.salientePecho?mas(meta,Z,d.radioPecho?-.012:d.salientePecho*.6):meta,codos[k]))
      const mano=mas(codos[k],u,L)
      // El antebrazo inferior pasa por fuera y la mano remonta hacia la manga.
      const agarre=k?orientaPalma(p,v(.49,-.33,-1),v(-.64,1.26,-.77)):giro
      colocaBrazo(d,q,w,i,l,mano,agarre,codos[k])
      for(let j=1;j<=15;j++){
        const a=j<4?.1:[.12,.25,.19][(j-4)%3]
        q[h+j].set(por(d.huesos[h+j].q,eje([0,0,1],a)),4*i)
      }
    }
    perfil=posaManos(d,q,pelvis,i,P,perfil)
  }
}

// La mano activa conserva un destino delante del cuerpo mientras la libre rodea el equipo.
function destino(d,m,q,pelvis,N){
  const pide=m.nombre==='pedir_la_documentacion',indica=m.nombre==='indicar_el_camino'
  const llora=m.nombre==='llorar',bosteza=m.nombre==='bostezar'
  if(!(pide||indica||llora||bosteza))return
  const P=palmas(d)
  for(let i=0;i<N;i++){
    const t=i/60,u=i/(N-1),w=mundo(d,q,pelvis,i,37)
    const V=por(w[3].q,inv(d.r[3].q)),H=por(w[5].q,inv(d.r[5].q))
    for(const k of llora?[0,1]:[indica?1:0]){
      const p=P[k],s=k?1:-1,h=p.j,S=w[h-2].p,L=largo(d.huesos[h-1].t)+largo(d.huesos[h].t)
      const a=llora||bosteza?H:V,v=x=>gira(a,x)
      const pulso=(x,b,c,r)=>suave((x-b)/r)*suave((c-x)/r)
      let meta,giro,peso
      if(pide||indica){
        peso=pide?pulso(u,.015,.99,.27):Math.max(pulso(t,1.3,4.7,.74),pulso(t,6.6,10.2,.81))
        meta=mas(S,v(indica?[L*.48,L*(-.13+.032*Math.sin(3*t)),L*.81]:[.062,L*(-.38+.04*Math.sin(7*t)),L*.72]))
        giro=orientaPalma(p,v(indica?[.15,-1,-.12]:[.24,1,.12]),v(indica?[.56,.04,.96]:[.13,.1,1]))
      }else{
        peso=llora?1:pulso(u,.23,.69,.135)
        const centro=mas(w[5].p,v(llora?[s*.05,-.032+.009*Math.sin(t*5+k),d.labio[2]+.041]:[-.018,-.081,d.labio[2]+.05]))
        giro=orientaPalma(p,v(llora?[-s*.38,.1,-1]:[.1,.08,-1]),v(llora?[-s*.14,1,.12]:[.75,.7,0]))
        meta=menos(centro,gira(giro,p.c))
      }
      if(peso<=0)continue
      colocaBrazo(d,q,w,i,23*k,meta,giro,mas(S,gira(V,[s*.086,-.27,.14])))
      for(let j=h-2;j<=h;j++)q[j].set(mezcla(por(inv(w[j-1].q),w[j].q),lee(q,j,i),peso),4*i)
      for(let j=1;j<=15;j++){
        const flex=j<4?.06:indica&&j>6?.64:indica?-.21:pide?-.04:[.11,.22,.11][(j-4)%3]
        q[h+j].set(mezcla(lee(q,h+j,i),por(d.huesos[h+j].q,eje([0,0,1],flex)),peso),4*i)
      }
    }
  }
}

const charlaConApoyo=n=>/^(hablar(_alterado|_relajado)?|esperar|comentar)$/.test(n)
function despeja(d,m,q,pelvis,N){
  const charla=charlaConApoyo(m.nombre)
  if(!charla&&!['pedir_calma','pedir_la_documentacion','indicar_el_camino'].includes(m.nombre))return
  const P=palmas(d)
  for(const [k,p] of P.entries()){
    const l=23*k,s=k?1:-1,h=p.j
    const pesos=new Float32Array(N),atras=new Float32Array(N)
    for(let i=0;i<N;i++){
      const w=mundo(d,q,pelvis,i,37),g=giroHombro(d,w,l)
      const V=por(w[3].q,inv(d.r[3].q))
      const [x,y,z]=gira(inv(V),menos(w[h].p,w[3].p))
      const radio=Math.hypot(x/.205,z/.19)
      const peligro=suave((1.28-radio)/.38)*suave((.1-y)/.11)
      const raro=suave((Math.abs(g.fuera)-60)/13)*suave((g.flex-8)/15)
      const detras=suave((.025-z)/.105)*suave((.02-y)/.12)
      atras[i]=detras
      pesos[i]=Math.max(peligro,raro,detras*suave((.27-x*s)/.1))
    }
    for(let i=0;i<N;i++){
      let e=0,b=0
      for(let t=Math.max(0,i-35);t<=Math.min(N-1,i+35);t++){
        const f=1-suave((Math.abs(i-t)-9)/26)
        e=Math.max(e,pesos[t]*f)
        b=Math.max(b,atras[t]*f)
      }
      if(e<.001)continue
      const w=mundo(d,q,pelvis,i,37),V=por(w[3].q,inv(d.r[3].q))
      const v=x=>gira(V,x)
      const S=w[h-2].p
      const L=largo(d.huesos[h-1].t)+largo(d.huesos[h].t)
      // Los gestos con el apoyo bajo necesitan librar también la funda.
      const bajo=['esperar','comentar','hablar_relajado'].includes(m.nombre)
      const meta=mas(S,v([s*(.113-.147*b),L*(-.90+.235*b),.079-(bajo?.333:.277)*b]))
      const polo=mas(S,v([s*.102,-.26,-.045-.107*b]))
      const giro=orientaPalma(p,v([-s*(1-b),0,-b]),v([-s*.65*b,-1,.18]))
      colocaBrazo(d,q,w,i,l,meta,giro,polo)
      for(let j=h-2;j<=h;j++)q[j].set(mezcla(por(inv(w[j-1].q),w[j].q),lee(q,j,i),e),4*i)
      frena(q,h,i,d.huesos[h].q,76)
    }
  }
}

export function cruza(d,m,q,pelvis,N){
  if(m.nombre==='brazos_cruzados')return cruzaBajo(d,q,pelvis,N)
  if(!/brazos_cruzados|cruzarse_de_brazos/.test(m.nombre))return;
  const P=palmas(d),radio=[];
  for(let i=0;i<N;i++){
    // Al cruzarlos, los hombros van un poco hacia delante.
    {const w=mundo(d,q,pelvis,i,38),e=suave((pto(menos(w[13].p,w[36].p),uni(menos(w[34].p,w[11].p)))+.02)/.12);if(e)for(const l of[0,23]){const a=(l?-1:1)*AJUSTE.hombro*e/2,p=w[d.huesos[10+l].padre].q;q[10+l].set(por(por(por(inv(p),[0,Math.sin(a),0,Math.cos(a)]),p),lee(q,10+l,i)),4*i)}}
    for(let v=0;v<5;v++){const w=mundo(d,q,pelvis,i,54),X=uni(menos(w[34].p,w[11].p)),Y=[0,1,0],Zf=uni(cruz(X,Y));
      if(!v){const c=pto(menos(w[13].p,w[36].p),X);w.e=suave((c+.02)/.12)}
      if(!v)P.e=w.e;if(!P.e)break;
      for(const[k,p]of P.entries()){const l=k*23,s=k?1:-1,op=23-l,a=w[11+op].p,b=w[12+op].p,eje=uni(menos(b,a)),L=largo(menos(b,a)),f=AJUSTE.alto[k];
        let o=mas(X.map(x=>-s*x*AJUSTE.lado[k]),Zf,1);o=uni(mas(o,eje,-pto(o,eje)));
        radio[k]??=grueso(d,op,f,gira(inv(w[11+op].q),o));
        let t=cruz(eje,o);if(pto(t,Zf)>0)t=t.map(x=>-x);const fin=uni(mas(t,eje,-.22)),n=o.map(x=>-x),h=w[p.j].q,g=por(entre(uni(gira(h,p.n)),n),h),pf=uni(gira(g,p.f)),pl=uni(mas(pf,n,-pto(pf,n))),fo=uni(mas(fin,n,-pto(fin,n)));
        const giro=por(entre(pl,fo),g),c=mas(mas(a,eje,f*L),o,radio[k]),meta=menos(c,gira(giro,p.c)),S=w[11+l].p,po=mas(mas(mas(S,X,s*AJUSTE.px[k]),Y,AJUSTE.py[k]),Zf,AJUSTE.pz[k]);
        alcanza(d,q,w,i,l,mas(w[p.j].p,menos(meta,w[p.j].p),P.e),mezcla(h,giro,P.e),mas(w[12+l].p,menos(po,w[12+l].p),P.e))}}
    if(P.e)for(const[k,p]of P.entries()){const g=(d.moldes?.[p.j]??{}).grueso?.giros;for(let u=1;u<=15;u++){const j=p.j+u,b=g?mezcla(d.huesos[j].q,g[u-1],AJUSTE.cierre):d.huesos[j].q;q[j].set(mezcla(lee(q,j,i),b,P.e),4*i)}}}
  return radio}

// Agarre de móvil y vaso: el objeto se apoya en la palma y cada falange se cierra hasta tocarlo.
const base=(x,y,z)=>{const t=x[0]+y[1]+z[2];let q;if(t>0){const s=2*Math.sqrt(t+1);q=[(y[2]-z[1])/s,(z[0]-x[2])/s,(x[1]-y[0])/s,s/4]}else if(x[0]>y[1]&&x[0]>z[2]){const s=2*Math.sqrt(1+x[0]-y[1]-z[2]);q=[s/4,(y[0]+x[1])/s,(z[0]+x[2])/s,(y[2]-z[1])/s]}else if(y[1]>z[2]){const s=2*Math.sqrt(1+y[1]-x[0]-z[2]);q=[(y[0]+x[1])/s,s/4,(z[1]+y[2])/s,(z[0]-x[2])/s]}else{const s=2*Math.sqrt(1+z[2]-x[0]-y[1]);q=[(z[0]+x[2])/s,(z[1]+y[2])/s,s/4,(x[1]-y[0])/s]}return q};
const eje=(v,a)=>[...v.map(x=>x*Math.sin(a/2)),Math.cos(a/2)];
export const FORMA={emisora:p=>{
  const v=[Math.abs(p[0])-.023,Math.abs(p[1])-.05,Math.abs(p[2])-.0105]
  return Math.min(Math.max(...v),0)+Math.hypot(...v.map(x=>Math.max(x,0)))-.006
},vaso:p=>{const r=Math.hypot(p[0],p[2])-(.033+.027*p[1]),y=Math.abs(p[1])-.056;return Math.min(Math.max(r,y),0)+Math.hypot(Math.max(r,0),Math.max(y,0))},
  movil:p=>{const v=[Math.abs(p[0])-.034,Math.abs(p[1])-.072,Math.abs(p[2])-.0025];return Math.min(Math.max(...v),0)+Math.hypot(...v.map(x=>Math.max(x,0)))-.002}};
// Contacto con la carcasa en el marco de la emisora. Las muestras de piel
// están en el espacio de cada falange, igual que las de las suelas.
function ajustaEmisora(d,q,c,dedos,hace){
  const h=d.huesos, F=FORMA.emisora
  const posiciones=(b,giros)=>pielDedo(d,q,c,b,giros)
  let semilla=91
  const azar=()=>2*(semilla=semilla*16807%2147483647)/2147483647-1
  let reposo
  function busca(b,aprieta=false){
    const pulgar=b===14
    const postura=([a,u,v,z,r])=>{
      if(pulgar){
        const g=hace([a,z,u,v])
        g[1]=por(g[1],eje([0,1,0],r))
        return g
      }
      return [
      por(por(h[b].q,eje([0,1,0],z)),eje([0,0,1],a)),
      por(h[b+1].q,eje([0,0,1],u)),por(h[b+2].q,eje([0,0,1],v))]
    }
    const nota=x=>{
      const g=postura(x),puntos=posiciones(b,g)
      let coste=0,cerca=100,apoyo=100,boton=100
      for(const [k,p] of puntos){
        let e=F(p)*1000
        if(p[2]<0&&Math.abs(p[0])<.021&&Math.abs(p[1]-.026)<.014)e-=1.9
        if(pulgar&&p[0]>.02&&Math.abs(p[2]-.001)<.007&&Math.abs(p[1]-.018)<.014)
          e=Math.min(e,p[0]*1000-(aprieta?30:32))
        if(pulgar)e=Math.min(e,Math.max(p[0]*1000-(aprieta?30:32),-p[2]*1000-17))
        else e=Math.min(e,Math.max(-p[0]*1000-29,-p[2]*1000-16.5))
        if(e<1.1)coste+=12*(1.1-e)**2
        if(k===2){
          cerca=Math.min(cerca,Math.abs(e-.5))
          if(!pulgar)boton=Math.min(boton,Math.hypot(p[0]*1000+33,p[2]*1000-7,.8*(p[1]*1000-25+(b-17)*6.5)))
          if(pulgar)boton=Math.min(boton,1000*largo(menos(p,[aprieta?.0305:.033,.022,.001])))
        }
        if(k===1)apoyo=Math.min(apoyo,Math.abs(e-.5))
      }
      return coste+cerca**2+apoyo**2*.17+(pulgar?boton**2*9+22*(x[1]-.65)**2+15*(x[2]-.5)**2:boton**2*.8)+
        (aprieta?x.reduce((s,u,k)=>s+600*(u-reposo[k])**2,0):0)+2*(x[0]-.52)**2+2*(x[1]-1.12)**2+2*(x[2]-.66)**2+9*x[3]**2
    }
    const min=pulgar?[-1.5,-.1,-.05,-1.5,-.55]:[-.6,.02,0,-.24],max=pulgar?[1.5,1.2,.83,1.4,.50]:[1.4,1.78,1.23,.24]
    let x=aprieta?reposo:pulgar?[.55,.65,.25,.16,0]:[-.3,.15,.4,0],mejor=nota(x)
    for(let i=0;i<(pulgar?950:340);i++){
      const v=x.map((a,j)=>pulgar&&!aprieta&&i<220?
        min[j]+(max[j]-min[j])*(azar()+1)/2:
        lim(a+azar()*(pulgar?.55:.36)*(1-i/(pulgar?960:350))**2,min[j],max[j]))
      const coste=nota(v)
      if(coste<mejor){mejor=coste;x=v}
    }
    if(pulgar&&!aprieta)reposo=x
    return postura(x)
  }
  for(const b of [17,20,23,26])dedos.splice(b-14,3,...busca(b))
  dedos.splice(0,3,...busca(14))
  const pulsado=busca(14,true)
  // Profundidad real del pulsador bajo la yema, con el recorrido limitado por la carcasa.
  const recorrido=Array.from({length:21},(_,i)=>{
    const g=pulsado.map((u,j)=>mezcla(dedos[j],u,i/20))
    let x=.035
    for(const [,p] of posiciones(14,g)){
      if(Math.abs(p[1]-.018)<.013&&Math.abs(p[2]-.001)<.0065)x=Math.min(x,p[0])
    }
    return lim(x-.002,.028,.033)
  })
  return {pulsado,recorrido}
}
export function prensa(d,l,nombre){
  const p=palmas(d)[l?1:0],h=d.huesos,j0=13+l,F=FORMA[nombre],raiz=k=>{let v=h[k].t,a=h[k].padre;while(a!==j0){v=mas(gira(h[a].q,v),h[a].t);a=h[a].padre}return v};
  let arriba=menos(raiz(j0+4),raiz(j0+13));arriba=uni(mas(arriba,p.n,-pto(arriba,p.n)));arriba=uni(mas(arriba,p.f,-pto(arriba,p.f)));
  const vaso=nombre==='vaso',y=vaso||nombre==='emisora'?arriba:uni(mas(arriba,p.f,.32)),x=uni(cruz(y,p.n)),q=nombre==='emisora'?por(base(x,y,p.n),eje([0,0,1],.32)):base(x,y,p.n),dedos=Array.from({length:15},(_,k)=>h[j0+1+k].q);
  let c;const pon=(a,f,u)=>mas(mas(mas(p.c,p.n,a),p.f,f),arriba,u),dentro=v=>F(gira(inv(q),menos(v,c)));
  const cadena=(b,g)=>{const o=[];let P=[0,0,0],Q=[0,0,0,1];for(let k=0;k<3;k++){P=mas(gira(Q,h[b+k].t),P);Q=por(Q,g[k]);const v=k<2?h[b+k+1].t:h[b+2].t.map(a=>a*.85);for(let u=1;u<=5;u++)o.push([k,dentro(mas(P,gira(Q,v),u/5))])}return o};
  const MIN=[-20,0,0],MAX=[80,100,65],RADIO=.0085;
  // Cierra un dedo falange a falange y dice cuánto le falta o le sobra para tocar, y cuánto se ha doblado.
  const cierra=(b,paso)=>{const g=[0,1,2].map(k=>h[j0+b+k].q),dob=[];
    for(let k=0;k<3;k++){const q0=g[k];let bien=null;for(let a=MIN[k];a<=MAX[k];a+=paso){g[k]=por(q0,eje([0,0,1],a/R));if(cadena(j0+b,g).some(([n,e])=>n===k&&e<RADIO)){if(bien!==null)break}else bien=a}dob[k]=bien??MIN[k];g[k]=por(q0,eje([0,0,1],dob[k]/R))}
    let mete=0,lejos=0;const o=cadena(j0+b,g);for(const[,e]of o)mete+=Math.max(0,RADIO-.001-e);for(const k of[1,2])lejos+=Math.max(0,Math.min(...o.filter(e=>e[0]===k).map(e=>e[1]))-RADIO);
    return{g,dob,mal:mete*3+lejos}};
  // Se busca el sitio del objeto en el que tocan los cuatro dedos, ninguno se mete y todos se doblan parecido.
  const valora=(cc,paso)=>{c=cc;const D=[4,7,10,13].map(b=>cierra(b,paso)),t=D.map(e=>e.dob[0]+e.dob[1]);let n=D.reduce((a,e)=>a+e.mal,0);for(let k=1;k<4;k++)n+=Math.abs(t[k]-t[k-1])*.00012;const hueco=dentro(p.c);return{n:n+Math.abs(hueco-.001)*2,D}};
  let mejor=nombre==='emisora'?{}:null
  if(!mejor)for(const a of vaso?[.03,.034,.038,.042,.046]:[.005,.009,.013])for(const f of vaso?[0,.01,.02,.03,.04]:[0,.012,.024,.036])for(const u of vaso?[0,.02]:[0,.016,.03]){const cc=pon(a,f,u),v=valora(cc,6);if(!mejor||v.n<mejor.n)mejor={n:v.n,cc,v:[a,f,u]}}
  if(nombre==='emisora'){
    let a=.019
    const palma=d.pielRadio[13].filter(f=>f.length===1)
    for(let i=0;i<4&&palma.length;i++){
      c=pon(a,.023,.006)
      const minimo=Math.min(...palma.map(f=>dentro(f[0][2])))
      a=lim(a+.00215-minimo,.009,.032)
    }
    if(!d.quietos)a+=.002
    mejor.cc=pon(a,.023,.006)
    mejor.v=[a,.023,.006]
  }
  if(nombre!=='emisora')valora(mejor.cc,2).D.forEach((e,k)=>e.g.forEach((v,u)=>dedos[3*k+3+u]=v));
  else c=mejor.cc
  // El pulgar busca el lado contrario: se prueban posturas y queda la que toca sin meterse.
  let s=11;const al=()=>(s=s*16807%2147483647)/2147483647*2-1,q0=[1,2,3].map(k=>h[j0+k].q),hace=v=>[por(por(eje(p.f,v[0]),eje(p.n,v[1])),q0[0]),por(q0[1],eje([0,0,1],v[2])),por(q0[2],eje([0,0,1],v[3]))],nota=v=>{const o=cadena(j0+1,hace(v));let t=0;for(const[k,e]of o){const m=.0095-e;if(m>0)t+=m*60;if(k===2)t+=Math.max(0,-m)*7}if(nombre==='emisora'){
  let P=[0,0,0],Q=[0,0,0,1]
  const g=hace(v)
  for(let k=0;k<3;k++){P=mas(gira(Q,h[j0+1+k].t),P);Q=por(Q,g[k])}
  P=mas(P,gira(Q,h[j0+3].t),.7)
  t+=45*largo(menos(gira(inv(q),menos(P,c)),[.04,.022,.005]))
}if(vaso){const g=hace(v);let P=[0,0,0],Q=[0,0,0,1];for(let k=0;k<3;k++){P=mas(gira(Q,h[j0+1+k].t),P);Q=por(Q,g[k])}P=mas(gira(Q,h[j0+3].t.map(a=>a*.85)),P);t+=6*largo(menos(P,mas(mas(c,uni(mas(p.n.map(x=>x*.75),p.f,-.65)),.045),arriba,.012)))}return t+.05*(v[0]**2+v[1]**2+v[2]**2+v[3]**2)+(v[2]<-.2?1:0)+(v[3]<-.1?1:0)};
  let m=[0,0,0,0],n=nota(m);for(let i=0;nombre!=='emisora'&&i<2600;i++){const f=1.2*(1-i/2700),v=m.map(x=>lim(x+al()*f,-1.3,1.3)),t=nota(v);if(t<n){m=v;n=t}}
  hace(m).forEach((v,k)=>dedos[k]=v);
  const {pulsado,recorrido}=nombre==='emisora'?ajustaEmisora(d,q,c,dedos,hace):{}
  return{q,c,dedos,p,pulsado,recorrido,nota:n,sitio:mejor.v,contacto:[1,4,7,10,13].map(b=>Math.min(...cadena(j0+b,dedos.slice(b-1,b+2)).map(x=>x[1])))}}
// obj son los objetos ya colocados en el mundo. El vaso conserva su recorrido hasta la boca y es la mano la que va a él; el móvil va a la oreja si está cerca.
function pielDedo(d,q,c,b,giros){
    const h=d.huesos
    let Q=inv(q),P=gira(Q,c).map(v=>-v)
    const puntos=[],marcos={[b>36?36:13]:{P,Q}}
    for(let i=0;i<3;i++){
      const j=b+i
      P=mas(P,gira(Q,h[j].t))
      Q=por(Q,giros[i])
      marcos[j]={P,Q}
    }
    for(let i=0;i<3;i++){
      const j=b+i
      if(!d.pielRadio[j].length){
        const {P,Q}=marcos[j]
        for(const v of d.suela[j]??[])puntos.push([i,mas(P,gira(Q,v))])
      }
      for(const fila of d.pielRadio[j]){
        let p=[0,0,0]
        for(const [h,peso,v] of fila){
          const m=marcos[h]
          if(!m){p=null;break}
          p=mas(p,mas(m.P,gira(m.Q,v)),peso)
        }
        if(p)puntos.push([i,p])
      }
    }
    return puntos
  }
// Piel de la palma y de las cinco cadenas contra el objeto en coordenadas locales.
export function sujeta(d,nombre,margen=0,l=0,radio=.016){
  const arma=nombre==='arma',luz=nombre==='linterna'||nombre==='mango',vaso=nombre==='vaso',p=palmas(d)[l?1:0],h=d.huesos
  const y=uni(cruz(p.f,p.n)),x=uni(cruz(y,p.n))
  const q=por(base(x,y,p.n),arma?eje([0,1,0],-Math.PI/2):eje([0,0,1],luz?.13:vaso?.74:1.88))
  // Empuñadura de la utilería de rendición, en su marco inclinado.
  const mango=p=>{
    const [x,y,z]=gira(eje([1,0,0],-.19),p)
    const u=[Math.abs(x)-.0165,Math.abs(y)-.0575,Math.abs(z)-.0255]
    return Math.min(Math.max(...u),0)+Math.hypot(...u.map(x=>Math.max(0,x)))
  }
  const cartera=p=>{
    const v=p.map((x,j)=>Math.abs(x)-[.0435,.053,.0075][j])
    return Math.hypot(...v.map(x=>Math.max(0,x)))+Math.min(0,Math.max(...v))
  }
  const F=nombre==='cartera'?cartera:arma?mango:luz?r=>Math.hypot(r[0],r[2])-radio:FORMA[nombre],dedos=[]
  const centro=a=>mas(mas(mas(p.c,p.n,a),p.f,arma?.016:luz?.015:vaso?.019:.025),y,arma?-.012:vaso?.005:0)
  let a=arma?.017:luz?radio:vaso?.034:.005
  const palma=d.pielRadio[13+l].filter(f=>f.length===1)
  for(let i=0;i<5&&palma.length;i++){
    const c=centro(a)
    a+=.0006-Math.min(...palma.map(f=>F(gira(inv(q),menos(f[0][2],c)))))
  }
  const c=centro(a+margen)
  let semilla=72
  const azar=()=>2*(semilla=semilla*16807%2147483647)/2147483647-1
  for(const raiz of [14,17,20,23,26]){
    const b=raiz+l,pulgar=raiz===14
    const postura=([u,v,w,z,r])=>pulgar?[
      por(por(eje(p.f,u),eje(p.n,z)),h[b].q),
      por(por(h[b+1].q,eje([0,1,0],r)),eje([0,0,1],v)),
      por(h[b+2].q,eje([0,0,1],w))]:[
      por(por(h[b].q,eje([0,1,0],z)),eje([0,0,1],u)),
      por(h[b+1].q,eje([0,0,1],v)),por(h[b+2].q,eje([0,0,1],w))]
    const nota=v=>{
      const g=postura(v),puntos=pielDedo(d,q,c,b,g)
      let coste=0,punta=100,medio=100
      for(const [k,r] of puntos){
        const e=F(r)*1000
        if(e<.6)coste+=22*(.6-e)**2
        if(k===1)medio=Math.min(medio,Math.abs(e-.5))
        if(k!==2)continue
        const lado=(pulgar?1:-1)
        const meta=arma?[.012,pulgar?.01:.026-(raiz-17)*.006,pulgar?-.022:.022]:luz?[lado*.012,(pulgar?.018:.032-(raiz-17)*.007)*(l?-1:1),.012]:vaso?[lado*.032,pulgar?.018:.034-(raiz-17)*.006,.009]:
          [pulgar?.035:(b-21)*.005,pulgar?.012:.047,-.002]
        punta=Math.min(punta,(e-.45)**2+.09*(1000*largo(menos(r,meta)))**2)
      }
      return coste+punta+.22*medio**2+3*(v[1]-.65)**2+3*(v[2]-.42)**2+3*v[3]**2
    }
    const min=pulgar?[-1.45,-.1,-.05,-1.45,-.55]:[-.6,0,0,-.3],max=pulgar?[1.45,1.3,.96,1.45,.55]:[1.4,1.78,1.2,.3]
    let v=pulgar?[.5,.4,.3,0,0]:[.15,.42,.3,0],mejor=nota(v)
    const N=pulgar?950:480
    for(let i=0;i<N;i++){
      const u=v.map((t,j)=>i<N*.24?min[j]+(max[j]-min[j])*(azar()+1)/2:lim(t+azar()*.5*(1-i/N)**1.4,min[j],max[j]))
      const coste=nota(u)
      if(coste<mejor){mejor=coste;v=u}
    }
    dedos.push(...postura(v))
  }
  return {c,q,dedos}
}

// El codo se resuelve desde la referencia común para que no herede giros de la pista antigua.
export function colocaBrazo(d,q,w,i,l,meta,giro,polo){
  const j=11+l,V=por(w[3].q,inv(d.r[3].q)),u=w.slice()
  for(let b=j;b<=j+2;b++)u[b]={q:por(V,d.r[b].q),p:mas(w[j].p,gira(V,menos(d.r[b].p,d.r[j].p)))}
  alcanza(d,q,u,i,l,meta,giro,polo)
  const brazo=por(w[j-1].q,lee(q,j,i)),F=por(brazo,lee(q,j+1,i))
  const ideal=por(giro,inv(d.huesos[j+2].q)),e=uni(d.huesos[j+2].t)
  const nuevo=por(entre(gira(ideal,e),gira(F,e)),ideal)
  q[j+1].set(por(inv(brazo),nuevo),4*i)
  q[j+2].set(por(inv(nuevo),giro),4*i)
}
// Cámara en vertical y teléfono de emergencia. La altura de la mano libre
// sigue el borde del móvil y el pulgar entra de lado al pulsar.
function camara(d,q,pelvis,N,o){
  const g=sujeta(d,'movil',.0036),izq=palmas(d)[1]
  for(let i=0;i<N;i++){
    const w=mundo(d,q,pelvis,i,37),t=i/60,u=i/(N-1)
    const V=por(w[3].q,inv(d.r[3].q)),va=a=>gira(V,a)
    const X=uni(menos(w[34].p,w[11].p)),Z=uni(cruz(X,[0,1,0])),Y=cruz(Z,X)
    const recto=base(X,Y,Z),e=suave((u-.04)/.21)*suave((.98-u)/.2)
    const punto=mas(w[3].p,gira(recto,[-.052+.015*Math.sin(t*1.52),.06+.167*e+.012*Math.sin(2.4*t),.455+.031*e]))
    const rot=por(recto,por(eje([1,0,0],.44-.32*e),eje([0,1,0],Math.PI)))
    const giro=por(rot,inv(g.q)),meta=menos(punto,gira(giro,g.c))
    colocaBrazo(d,q,w,i,0,meta,giro,mas(w[11].p,va([-.125,-.29,.19])))
    g.dedos.forEach((v,k)=>q[14+k].set(v,4*i))
    const h=mundo(d,q,pelvis,i,14)[13],centro=mas(h.p,gira(h.q,g.c))
    o.p.set(centro,3*i);o.q.set(por(h.q,g.q),4*i)
    // La yema del índice toca el disparador en la pantalla, por debajo del pulgar derecho.
    const pulsa=suave((u-.34)/.13)*suave((.54-u)/.053)
    const pantalla=por(h.q,g.q),v=a=>gira(pantalla,a)
    const palma=orientaPalma(izq,v([-.41,0,-1]),v([.82,.48,-.4]))
    for(let j=1;j<=15;j++){
      const arco=j<4?.08:j<=6?-.10:[.48,.78,.35][(j-7)%3]
      q[36+j].set(por(d.huesos[36+j].q,eje([0,0,1],arco)),4*i)
    }
    let punta=[0,0,0],r=palma
    for(let j=40;j<=42;j++){
      punta=mas(punta,gira(r,d.huesos[j].t))
      r=por(r,lee(q,j,i))
    }
    const piel=d.suela[42]??[]
    const extremo=piel.length?Math.max(...piel.map(p=>pto(gira(r,p),v([0,0,-1])))):.012
    const apoyo=mas(centro,v([-.008-.056*(1-pulsa),-.047-.043*(1-e),extremo+.005+.036*(1-pulsa)]))
    colocaBrazo(d,q,w,i,23,menos(apoyo,punta),palma,mas(w[34].p,va([.13,-.29,.16])))
  }
}

function acerca(d,m,q,pelvis,N,o){
  const vaso=o.nombre==='vaso',g=sujeta(d,o.nombre,m.nombre==='emergencias'?.0036:0)
  for(let i=0;i<N;i++){
    if(!vaso)for(const j of [4,5])q[j].set(mezcla(d.huesos[j].q,lee(q,j,i),.55),4*i)
    const w=mundo(d,q,pelvis,i,29),t=i/60,H=w[5],V=por(H.q,inv(d.r[5].q))
    const local=p=>mas(H.p,gira(V,p)),S=w[11].p
    let pos,rot,polo
    if(vaso){
      const f=suave((t-.26)/.94)*(1-suave((t-1.9)/.75))
      const inclinacion=.39+.29*suave((t-1.15)/.65)
      const sorbo=por(V,eje([1,0,0],-inclinacion))
      const cerca=menos(local(d.labio),gira(sorbo,[0,.056,-.036]))
      const bajo=mas(S,[.04,-.156+.009*Math.sin(t*2),.322])
      pos=mas(mas(bajo,menos(cerca,bajo),f),[0,0,.065*4*f*(1-f)])
      rot=por(mezcla([0,0,0,1],sorbo,f),eje([0,1,0],2.1+.63*f))
      polo=mas(S,[-.12-.18*f,-.28+.18*f,.085+.15*f])
    }else{
      rot=por(V,por(eje([1,0,0],-.59),eje([0,1,0],Math.PI/2)))
      pos=menos(local(d.oreja),gira(rot,[0,.051,.0045]))
      polo=mas(S,[-.20,-.32,.24])
      if(m.nombre==='emergencias'){
        const f=suave((t-.18)/.83)
        const T=por(w[3].q,inv(d.r[3].q)),v=p=>gira(T,p)
        const bajo=mas(S,v([-.089,-.264,.335]))
        pos=mas(mas(bajo,menos(pos,bajo),f),v([-.075,0,.15]),4*f*(1-f))
        rot=mezcla(por(T,por(eje([1,0,0],.52),eje([0,1,0],Math.PI/2))),rot,f)
      }
    }
    const giro=por(rot,inv(g.q)),meta=menos(pos,gira(giro,g.c))
    const natural=uni(gira(por(giro,inv(d.huesos[13].q)),d.huesos[13].t))
    const recta=mas(meta,natural,-.24)
    colocaBrazo(d,q,w,i,0,meta,giro,mas(recta,menos(polo,recta),vaso?.18:.34))
    // Mientras asciende, el móvil sigue la inclinación natural de la mano.
    // Liberar el giro antes de que el auricular llegue a la oreja.
    if(m.nombre==='emergencias')frena(q,13,i,d.huesos[13].q,29+51*suave((t-.3)/.61))
    g.dedos.forEach((v,k)=>q[14+k].set(v,4*i))
    const h=mundo(d,q,pelvis,i,14)[13]
    o.p.set(mas(h.p,gira(h.q,g.c)),3*i);o.q.set(por(h.q,g.q),4*i)
  }
}

export function agarra(d,m,q,pelvis,N,obj){
  for(const o of obj){if(!FORMA[o.nombre])continue;const h=o.hueso;if(h!==13&&h!==36)continue;
    if(m.nombre==='hacer_una_foto'&&o.nombre==='movil'&&h===13){camara(d,q,pelvis,N,o);continue}
    if(h===13&&(['beber','llamar_por_telefono','emergencias'].includes(m.nombre))){
      acerca(d,m,q,pelvis,N,o)
      continue
    }
    const l=h-13,g=prensa(d,l,o.nombre),s=l?1:-1,invG={q:inv(g.q)};let antes=null;
    if(o.nombre==='emisora'){
      for(let i=0;i<N;i++)o.coloca(i,g,mundo(d,q,pelvis,i))
      delete o.coloca
      continue
    }
    for(let i=0;i<N;i++){if(!o.ve[i])continue;const w=mundo(d,q,pelvis,i,54);let op=Array.from(o.p.subarray(3*i,3*i+3)),oq=Array.from(o.q.subarray(4*i,4*i+4)),giro=w[h].q,mano=w[h].p;
      if(o.nombre==='vaso'){{const H=w[5],T=v=>gira(por(H.q,inv(d.r[5].q)),v),boca=mas(H.p,T(BOCA)),u=gira(oq,[0,1,0]),R0=mas(op,u,.056),v=menos(boca,R0),b=mas(R0,uni(mas(v,u,-pto(v,u))),.036),f=menos(boca,b);
          // Al acercarse a la cara, el borde del vaso va a los labios.
          op=mas(op,f,1-suave((largo(f)-.09)/.12))}
        let mejor=-2;for(let k=0;k<48;k++){const a=por(por(oq,eje([0,1,0],k/48*2*Math.PI)),invG.q),v=Math.abs(a.reduce((t,x,u)=>t+x*w[h].q[u],0))+(antes?.6*Math.abs(a.reduce((t,x,u)=>t+x*antes[u],0)):0);if(v>mejor){mejor=v;giro=a}}antes=giro;mano=menos(op,gira(giro,g.c));alcanza(d,q,w,i,l,mano,giro)}
      else{const H=w[5],oreja=mas(H.p,gira(por(H.q,inv(d.r[5].q)),[s*.084,OREJA[1],OREJA[2]])),e=1-suave((largo(menos(w[h].p,oreja))-.17)/.1);
        if(e>0){const T=v=>gira(por(H.q,inv(d.r[5].q)),v),z=uni(T([-s,-.05,-.12])),y0=uni(T([-s*.14,.80,-.52])),y=uni(mas(y0,z,-pto(y0,z))),oq2=base(uni(cruz(y,z)),y,z),op2=mas(oreja,y,-.05),g2=mezcla(w[h].q,por(oq2,invG.q),e),meta=menos(op2,gira(por(oq2,invG.q),g.c));const S=w[11+l].p,po=mas(w[12+l].p,menos(mas(S,T([s*.16,-.30,.13])),w[12+l].p),e);alcanza(d,q,w,i,l,mas(w[h].p,menos(meta,w[h].p),e),g2,po)}}
      for(let k=0;k<15;k++)q[h+1+k].set(g.dedos[k],4*i);
      const v=mundo(d,q,pelvis,i,54)[h];o.p.set(mas(gira(v.q,g.c),v.p),3*i);o.q.set(por(v.q,g.q),4*i)}}}
// Topes del hombro: con el codo junto al cuerpo el brazo gira hacia fuera unos 45°, y hasta 90° si está abierto de lado; hacia dentro, unos 85°.
// Lo que se pasa se recoge girando el brazo sobre su propio eje. No toca los brazos que sujetan algo o se apoyan.
export function giroHombro(d,w,l){
  const T=w[3],V=inv(por(T.q,inv(d.r[3].q))),a=uni(gira(V,menos(w[12+l].p,w[11+l].p))),b=uni(gira(V,menos(w[13+l].p,w[12+l].p))),flex=Math.acos(lim(pto(a,b),-1,1))*R,ref=gira(entre([0,-1,0],a),[0,0,1]),pb=mas(b,a,-pto(b,a)),s=l?1:-1;
  return{a,b,flex,s,fuera:-s*Math.atan2(pto(cruz(ref,pb),a),pto(ref,pb))*R}}
const EQUILIBRIO={saltar_la_valla:{l:23,desde:.42,hasta:1.24,a:[.72,-.5,.48],b:[.62,-.05,.78]}};
export function limita(d,m,q,pelvis,N){
  let tope=0;const E=EQUILIBRIO[m.nombre];
  if(E)for(let i=0;i<N;i++){const t=i/60,e=suave((t-E.desde)/.18)*(1-suave((t-E.hasta+.2)/.2));if(e<=0)continue;
    const w=mundo(d,q,pelvis,i,54),l=E.l,s=l?1:-1,V=por(w[3].q,inv(d.r[3].q)),va=v=>gira(V,uni([s*v[0],v[1],v[2]])),S=w[11+l].p,a0=uni(menos(w[12+l].p,S)),b0=uni(menos(w[13+l].p,w[12+l].p)),a=uni(mas(a0,menos(va(E.a),a0),e)),b=uni(mas(b0,menos(va(E.b),b0),e)),codo=mas(S,a,largo(d.huesos[12+l].t));
    alcanza(d,q,w,i,l,mas(codo,b,largo(d.huesos[13+l].t)),por(entre(b0,b),w[13+l].q),codo)}
  for(const l of[0,23]){if(escena(m,l)||m.objetos.some(o=>o.hueso>=13+l&&o.hueso<=28+l)||(m.pareja??[]).length)continue;
    const toca=(m.contactos??[]).filter(c=>c.hueso>=12+l&&c.hueso<=28+l);
    for(let i=0;i<N;i++){const t=i/60;let libre=1;for(const c of toca)libre=Math.min(libre,suave(Math.max(c.desde-t,t-c.hasta)/.2));if(libre<=0)continue;
      const w=mundo(d,q,pelvis,i,54),g=recoge(d,w,q,i,l,giroHombro(d,w,l),libre),p=libre*suave((g.flex-20)/30)*(1-suave((g.a[1]-0)/.35));if(p<=0)continue;
      const T=45+45*lim(g.a[0]*g.s/.8),dentro=-85,x=g.fuera,y=x>T?T:x<dentro?dentro+(x-dentro)*.3:x,dl=(y-x)*p*(1-suave((Math.abs(x)-140)/30));if(Math.abs(dl)<.05)continue;
      tope=Math.max(tope,Math.abs(dl));const e=uni(menos(w[12+l].p,w[11+l].p)),n=por(eje(e,-g.s*dl/R),w[11+l].q);q[11+l].set(por(inv(w[10+l].q),n),4*i)}}
  return tope}
// Los hombres llevan los hombros la mitad de altos que la base común.
export const hombrosDe=(sexo,hecha)=>(sexo==='M'?1:.5)-(hecha||0);
// Hombros con percha: sube las clavículas y separa los brazos ANTES de buscar agarres y contactos; lo que va en la mano sube con ella.
// Con k negativo solo bajan: no se estrechan.
// Devuelve cómo dejar el cuerpo como estaba, porque se reutiliza para otros gestos.
export function percha(d,m,q,pelvis,N,k,obj){
  const t0=[11,34].map(b=>d.huesos[b].t);if(!k)return()=>{};
  const antes=[13,36].map(b=>Array.from({length:N},(_,i)=>mundo(d,q,pelvis,i,54)[b].p));
  [11,34].forEach((b,u)=>d.huesos[b].t=t0[u].map(x=>x*(1+.12*Math.max(0,k))));
  for(let i=0;i<N;i++){const w=mundo(d,q,pelvis,i,54);for(const[c,b,s]of[[10,11,-1],[33,34,1]]){const peso=m.nombre==="saltar_la_valla"||m.objetos.length||m.contactos.some(o=>[12,13,35,36].includes(o.hueso))||m.presas?.length||/encogerse|aplaud|palmas|brazos_cruzados/.test(m.nombre)?1:aporte(d,w,b)
    const g=eje([0,0,1],s*.17*k*peso),n=por(g,w[c].q);q[c].set(por(inv(w[d.huesos[c].padre].q),n),4*i);q[b].set(por(inv(n),w[b].q),4*i)}
    const v=mundo(d,q,pelvis,i,54);for(const o of obj){const h=o.hueso,u=[13,36].indexOf(h);if(u>=0)o.p.set(mas(Array.from(o.p.subarray(3*i,3*i+3)),menos(v[h].p,antes[u][i])),3*i)}}
  return()=>[11,34].forEach((b,u)=>d.huesos[b].t=t0[u])}
// Labios respecto al hueso de la cabeza.
const BOCA=[0,-.034,.113];
// Centro de la oreja respecto al hueso de la cabeza, en metros.
const OREJA=[0,.023,-.003];
export {mundo,palmas,entre,uni,alcanza,inv,mas,menos,mezcla,eje,suave,lee,reparte};

// El ángulo se mide en el tórax aunque el personaje esté inclinado o de lado.
// Entra con pendiente uno a 42° y se acerca a 47° sin frenar en seco.
function recoge(d,w,q,i,l,g,libre){
  const ang=Math.asin(lim(-g.a[2],-1,1))*R
  if(ang<=42)return g
  const tope=42+5*Math.tanh((ang-42)/5)
  const frente=gira(por(w[3].q,inv(d.r[3].q)),[0,0,1])
  const j=11+l,a=uni(menos(w[j+1].p,w[j].p))
  const giro=eje(uni(cruz(a,frente)),libre*(ang-tope)/R)
  w[j].q=por(giro,w[j].q)
  q[j].set(por(inv(w[j-1].q),w[j].q),4*i)
  for(const k of [j+1,j+2]){
    w[k].p=mas(w[k-1].p,gira(w[k-1].q,d.huesos[k].t))
    w[k].q=por(giro,w[k].q)
  }
  return giroHombro(d,w,l)
}

// La clavícula ya acompaña al brazo cuando se eleva o retrocede.
function aporte(d,w,b){
  const {a}=giroHombro(d,w,b-11)
  const alto=suave((a[1]+.65)/.85),atras=suave((-a[2]-.32)/.43)
  const delta=menos(w[b].p,w[b-1].p)
  const subida=suave((delta[1]/largo(delta)+.1)/.32)
  const extra=.65*suave(delta[1]/largo(delta)/.32)
  return (1-alto)*(1-atras)*(1-subida)-extra
}

// En el agua no hay suelo a la altura de la pelvis. Recuperar las
// rotaciones locales originales con la base del personaje, sin apoyar
// las botas. Desplazar el conjunto una sola vez para verlo en el estudio.
export function agua(d,m,q,pelvis,N){
  let bajo=Infinity
  for(let i=0;i<N;i++){
    for(let j=0;j<54;j++){
      const h=d.huesos[j],a=m.giros[j],k=a.length===4?0:i*4
      const giro=Array.from(a.slice(k,k+4)),norma=Math.hypot(...giro)||1
      q[j].set(por(por(inv(d.r[h.padre]?.q??[0,0,0,1]),giro.map(v=>v/norma)),d.r[j].q),4*i)
    }
    for(let k=0;k<3;k++)pelvis[3*i+k]=d.huesos[0].t[k]+m.raiz[3*i+k]*d.L
    const w=mundo(d,q,pelvis,i)
    bajo=Math.min(bajo,...w.map(o=>o.p[1]))
  }
  for(let i=0;i<N;i++)pelvis[3*i+1]+=.15-bajo
}

// Devuelve al antebrazo la parte axial del giro sobrante. Los dos giros
// se anulan en la mano y el eje pasa por la muñeca, de modo que no se
// desplazan los dedos ni se pierde el contacto con un objeto.
function reparte(d,q,i,l){
  const j=13+l,h=lee(q,j,i),r=por(h,inv(d.huesos[j].q))
  const ang=2*Math.acos(lim(Math.abs(r[3])))*R
  if(ang<=70)return
  const e=uni(d.huesos[j].t),u=pto(e,r)*Math.sign(r[3])
  const giro=2*Math.atan2(u,Math.abs(r[3]))
  const f=suave((ang-70)/12)*(1-suave((Math.abs(giro)*R-155)/25))
  const t=eje(e,.75*giro*f)
  q[j-1].set(por(lee(q,j-1,i),t),4*i)
  q[j].set(por(inv(t),h),4*i)
}

// Conservar la velocidad por debajo de la franja de entrada al límite.
function frena(q,j,i,base,tope){
  const h=lee(q,j,i),r=por(h,inv(base)),ang=2*Math.acos(lim(Math.abs(r[3])))*R
  if(ang<=tope-5)return
  const a=tope-5+5*Math.tanh((ang-tope+5)/5)
  q[j].set(por(eje(uni(r.slice(0,3)),Math.sign(r[3])*a/R),base),4*i)
}

// Coste de desplazar el codo alrededor del eje hombro-mano. Los
// candidatos mantienen exactamente el alcance y la orientación del puño.
function eligePlano(d,w,l,e,polo){
  const j=11+l,s=l?1:-1,S=w[j].p,M=w[j+2].p,C=w[j+1].p
  const T=por(w[3].q,inv(d.r[3].q)),local=p=>gira(inv(T),menos(p,S))
  const v=local(M),a=local(C),L=largo(v),u=uni(v),x=pto(a,u),r=largo(mas(a,u,-x))
  const f=por(w[j+2].q,inv(d.huesos[j+2].q))
  const neutro=uni(gira(por(inv(T),f),d.huesos[j+2].t))
  const base=por(inv(T),w[j-1].q),original=uni(mas(a,u,-x)),dir=gira(base,polo)
  const valora=p=>{
    const c=mas(u.map(t=>t*x),p,r),brazo=uni(c),ante=uni(menos(v,c))
    const ang=Math.acos(lim(pto(neutro,ante),-1,1))*R
    const dentro=Math.max(0,-s*c[0]-.045)*suave((.24-c[2])/.14)
    const atras=Math.max(0,-brazo[2]-.75)
    const alto=Math.max(0,c[1]-v[1]-.06)*suave(v[2]/.25)
    return 1-pto(dir,p)+.12*(1-pto(original,p))+180*dentro*dentro+20*atras*atras+8*alto*alto+.004*Math.max(0,ang-74)**2
  }
  let mejor=dir,coste=valora(dir)
  if(coste<.01)return polo
  for(let paso=1;paso<=16;paso++)for(const signo of [-1,1]){
    const p=gira(eje(u,signo*paso*Math.PI/16),dir),n=valora(p)
    if(n<coste){coste=n;mejor=p}
  }
  return gira(inv(base),mejor)
}

// Los saltos del solucionador suelen cambiar a la vez el plano del
// codo y el reparto del giro. Solo se interpola alrededor del salto.
// En el marco de la clavícula se conserva la posición y el giro de la
// mano, reconstruyendo el codo en la circunferencia de alcance.
function continuidad(d,q,N,l,pelvis){
  const b=11+l,c=b+1,h=b+2
  const arco=(a,b)=>2*Math.acos(lim(Math.abs(pto(a,b)+a[3]*b[3])))*R
  const peso=new Float32Array(N)
  let cambia=false
  for(let i=1;i<N;i++){
    const salto=Math.max(...[b,c,h].map(j=>arco(lee(q,j,i-1),lee(q,j,i))))
    if(salto<=28)continue
    cambia=true
    for(let k=Math.max(0,i-7);k<Math.min(i+7,N);k++)
      peso[k]=Math.max(peso[k],suave((salto-28)/15)*suave((7-Math.abs(k-i+.5))/3))
  }
  if(!cambia)return
  const u=d.huesos[c].t,v=d.huesos[h].t
  if(N<3)return
  const A=Array.from({length:N},(_,i)=>lee(q,b,i)),B=A.map((a,i)=>por(a,lee(q,c,i)))
  const M=A.map((_,i)=>lee(q,h,i)),H=B.map((a,i)=>por(a,M[i]))
  const P=B.map((a,i)=>mas(gira(A[i],u),gira(a,v)))
  const E=P.map(uni),plano=(o,e)=>uni(mas(o,e,-pto(o,e)))
  const polos=A.map((a,i)=>plano(gira(a,u),E[i]))
  // Interpolar el ángulo del plano, incluso si las dos soluciones
  // están en lados opuestos y su media cartesiana se anularía.
  for(let paso=0;paso<34;paso++){
    if(paso===18)for(let i=0;i<N;i++)if(peso[i]>.5)polos[i]=eligePlano(d,mundo(d,q,pelvis,i,37),l,E[i],polos[i])
    const ant=polos.slice()
    for(let i=0;i<N;i++)if(peso[i]){
      const e=E[i],a=ant[i],giro=k=>{
        const p=plano(ant[k]??a,e)
        return Math.atan2(pto(cruz(a,p),e),pto(a,p))
      }
      polos[i]=gira(eje(e,.4*peso[i]*(giro(i-1)+giro(i+1))),a)
    }
  }
  for(const pista of [A,M]){
    for(let paso=0;paso<18;paso++){
      const antes=pista.slice()
      for(let i=0;i<N;i++)if(peso[i]){
        const a=antes[i],mitad=mezcla(antes[i-1]??a,antes[i+1]??a,.5)
        pista[i]=mezcla(a,mitad,.48*peso[i])
      }
    }
  }
  for(let i=0;i<N;i++)if(peso[i]){
    const p=P[i],e=uni(p),x=(pto(u,u)-pto(v,v)+pto(p,p))/(2*largo(p))
    const polo=gira(A[i],u),normal=polos[i]
    const codo=mas(e.map(t=>t*x),normal,Math.sqrt(Math.max(0,pto(u,u)-x*x)))
    const a=por(entre(uni(polo),uni(codo)),A[i])
    const f=por(H[i],inv(M[i])),g=por(entre(uni(gira(f,v)),uni(menos(p,codo))),f)
    q[b].set(a,4*i)
    q[c].set(por(inv(a),g),4*i)
    q[h].set(por(inv(g),H[i]),4*i)
  }
}

// Reflejar la componente invertida de la rodilla alrededor de la
// recta cadera-tobillo. Se conserva el apoyo y el giro de la bota.
function pierna(d,q,i,l){
  const j=6+l,h=d.huesos,a=lee(q,j,i),b=lee(q,j+1,i),c=lee(q,j+2,i)
  const v=gira(b,h[j+2].t),ref=d.r[j].q
  if(gira(ref,v)[2]<-.025)return
  const p=mas(h[j+1].t,v),e=uni(p),z=gira(inv(ref),[0,0,1])
  const normal=uni(mas(z,e,-pto(z,e))),k=h[j+1].t
  const t=pto(k,normal),margen=.018
  if(t>=margen)return
  const nuevo=mas(k,normal,t<=-margen?-2*t:(margen-t)**2/(2*margen))
  const r=entre(uni(k),uni(nuevo)),s=entre(uni(v),uni(menos(p,nuevo)))
  q[j].set(por(a,r),4*i)
  q[j+1].set(por(por(inv(r),s),b),4*i)
  q[j+2].set(por(por(por(inv(b),inv(s)),b),c),4*i)
}

// El pie libre puede volver a su amplitud natural. En apoyo se
// respeta el plano de la suela calculado por la biblioteca.
function tobillo(d,q,pelvis,i,l){
  const j=8+l,h=d.huesos[j],a=lee(q,j,i)
  if(Math.abs(por(a,inv(h.q))[3])>.92388)return
  const w=mundo(d,q,pelvis,i,j+2)
  let altura=Infinity
  for(const k of [j,j+1])for(const p of d.suela[k]??[])
    altura=Math.min(altura,w[k].p[1]+gira(w[k].q,p)[1])
  if(altura<=.008)return
  frena(q,j,i,h.q,50)
  q[j].set(mezcla(a,lee(q,j,i),suave((altura-.008)/.06)),4*i)
}

// En un agarre no se puede recoger el brazo girando desde el hombro.
// Se busca otro codo sobre la circunferencia de alcance, manteniendo
// la mano en el mismo sitio con su orientación original.
function ajustaAlcance(d,q,pelvis,i,l){
  const j=11+l,w=mundo(d,q,pelvis,i,j+3),S=w[j].p,M=w[j+2].p,C=w[j+1].p
  const brazo=menos(C,S),ante=menos(M,C),e=uni(menos(M,S))
  const frente=gira(por(w[3].q,inv(d.r[3].q)),[0,0,1])
  const base=por(w[j+2].q,inv(d.huesos[j+2].q)),neutral=uni(gira(base,d.huesos[j+2].t))
  const extension=v=>Math.asin(lim(-pto(uni(v),frente),-1,1))*R
  const arco=v=>Math.acos(lim(pto(uni(v),neutral),-1,1))*R
  const giro=2*Math.acos(lim(Math.abs(por(lee(q,j+2,i),inv(d.huesos[j+2].q))[3])))*R
  const atraso=extension(brazo)
  if(atraso<=50&&giro<=80)return
  const paso=(a)=>{
    const u=gira(eje(e,a/R),brazo),v=menos(menos(M,S),u)
    const exceso=Math.max(0,extension(u)-48),mano=Math.max(0,arco(v)-77)
    return exceso*exceso*2+mano*mano+.025*a*a
  }
  let ang=0,coste=paso(0)
  for(let a=-90;a<=90;a+=3){
    const t=paso(a)
    if(t<coste){coste=t;ang=a}
  }
  const peso=suave(Math.max((atraso-50)/6,(giro-80)/8))
  const u=gira(eje(e,ang*peso/R),brazo),v=menos(menos(M,S),u)
  const A=por(entre(uni(brazo),uni(u)),w[j].q)
  const B=por(entre(uni(ante),uni(v)),w[j+1].q)
  const ideal=por(entre(neutral,uni(v)),base)
  const F=mezcla(B,ideal,peso)
  q[j].set(por(inv(w[j-1].q),A),4*i)
  q[j+1].set(por(inv(A),F),4*i)
  q[j+2].set(por(inv(F),w[j+2].q),4*i)
}

// Reparación de picos residuales. La ventana se cierra progresivamente
// a ambos lados del pico. Un objeto unido a la mano conserva su matriz
// local incluso cuando cambia el giro de la muñeca.
function suaviza(d,m,q,pelvis,N,l,objetos,residual=false){
  const h=13+l,brazo=[h-2,h-1,h],peso=new Float32Array(N)
  const arco=(a,b)=>2*Math.acos(lim(Math.abs(pto(a,b)+a[3]*b[3])))*R
  let pico=0
  for(let i=1;i<N;i++){
    const salto=Math.max(...brazo.map(j=>arco(lee(q,j,i-1),lee(q,j,i))))
    if(salto<=(residual?60:35))continue
    for(let k=Math.max(0,i-6);k<Math.min(i+6,N);k++)
      peso[k]=Math.max(peso[k],suave((salto-35)/12)*suave((6-Math.abs(k-i+.5))/3))
    pico=Math.max(pico,salto)
  }
  if(!pico)return
  const anclados=objetos.filter(o=>o.hueso===h)
  const antes=Array.from(peso,(p,i)=>p?mundo(d,q,pelvis,i,h+1)[h]:null)
  for(const j of brazo){
    const pista=Array.from({length:N},(_,i)=>lee(q,j,i))
    for(let paso=0;paso<18;paso++){
      const copia=pista.slice()
      for(let i=0;i<N;i++)if(peso[i]){
        const a=copia[i],b=mezcla(copia[i-1]??a,copia[i+1]??a,.5)
        // Si hay casi media vuelta, elegir el hemisferio de cada
        // vecino respecto al fotograma central evita otro salto de 180°.
        pista[i]=residual?mezcla(mezcla(a,copia[i-1]??a,.48*peso[i]),mezcla(a,copia[i+1]??a,.48*peso[i]),.5):mezcla(a,b,.48*peso[i])
      }
    }
    for(let i=0;i<N;i++)if(peso[i])q[j].set(pista[i],4*i)
  }
  for(let i=0;i<N;i++)if(peso[i]){
    const a=antes[i],b=mundo(d,q,pelvis,i,h+1)[h]
    if(!anclados.length&&(m.objetos.length||ocupada(m,h))){
      // En un útil fijo hay que conservar el punto de contacto.
      const w=mundo(d,q,pelvis,i,h+1)
      alcanza(d,q,w,i,l,a.p,residual?mezcla(a.q,b.q,peso[i]):a.q)
      continue
    }
    const giro=por(b.q,inv(a.q))
    for(const o of anclados)if(o.ve[i]){
      const p=Array.from(o.p.subarray(3*i,3*i+3))
      o.p.set(mas(b.p,gira(giro,menos(p,a.p))),3*i)
      o.q.set(por(giro,Array.from(o.q.subarray(4*i,4*i+4))),4*i)
    }
  }
}

// Las manos que buscan la nuca no pueden tomar como destino el centro de la cabeza.
// El codo apunta al exterior, con holgura para la gorra y la trenza.
function alrededorCabeza(d,m,q,pelvis,N){
  const nuca=m.nombre==='nuca'
  if(!nuca&&m.nombre!=='estirar')return
  const P=palmas(d)
  for(let i=0;i<N;i++){
    const w=mundo(d,q,pelvis,i,37),T=por(w[3].q,inv(d.r[3].q))
    const V=nuca?por(w[5].q,inv(d.r[5].q)):T
    const v=a=>gira(V,a)
    for(const [k,p] of P.entries()){
      const s=k?1:-1,S=w[p.j-2].p,L=largo(d.huesos[p.j-1].t)+largo(d.huesos[p.j].t)
      const onda=Math.sin(i/60*3.1+k*.34)
      const f=suave((i/60-(nuca?.65:.28))/(nuca?.94:.54))
      if(!f)continue
      const mano=nuca?mas(w[5].p,v([s*.131,-.036+.006*onda,-.088])):
        mas(S,v([-s*.08,L*(.935+.031*onda),.118]))
      const giro=nuca?orientaPalma(p,v([-s*.61,0,1]),v([-s,.27,-.55])):
        orientaPalma(p,v([.17*s,0,1]),v([-s*.33,1,0]))
      const polo=mas(S,gira(T,nuca?[s*.29,.055,.042]:[s*.185,.23,.06]))
      colocaBrazo(d,q,w,i,23*k,mano,giro,polo)
      for(let j=p.j-2;j<=p.j;j++)q[j].set(mezcla(por(inv(w[j-1].q),w[j].q),lee(q,j,i),f),4*i)
      for(let j=1;j<=15;j++){
        const a=j<4?.06:nuca?.065:-.11
        q[p.j+j].set(mezcla(lee(q,p.j+j,i),por(d.huesos[p.j+j].q,eje([0,0,1],a)),f),4*i)
      }
    }
  }
}
// Banco de Biblioteca. El asiento queda a 429,6 mm del suelo en el modelo.
// Ajuste único para toda la pista a partir de la piel bajo la pelvis y ambos muslos.
function asiento(d,q,pelvis,N,o){
  // El clip de escena trae el origen elevado. Poner las botas en el suelo
  // antes de medir la altura, sin alargar los reposabrazos hasta los hombros.
  let suelo=Infinity
  for(let i=0;i<N;i++){
    const pose=mundo(d,q,pelvis,i,33)
    for(const j of [8,9,31,32])for(const a of d.suela[j]??[])
      suelo=Math.min(suelo,pose[j].p[1]+gira(pose[j].q,a)[1])
    if(i===0&&!Number.isFinite(suelo))return
  }
  for(let i=0;i<N;i++)pelvis[i*3+1]+=.002-suelo
  const w=mundo(d,q,pelvis,N>>1,30),[x,y,z]=w[0].p
  let alto=y-.075
  for(const j of [0,6,29])for(const a of d.suela[j]??[]){
    const p=mas(w[j].p,gira(w[j].q,a))
    if(Math.abs(p[2]-z)<.12&&Math.abs(p[0]-x)<.18)alto=Math.min(alto,p[1])
  }
  o.escala=new Float32Array(3*N)
  for(let i=0;i<N;i++){
    o.p.set([x,0,z+.402],3*i)
    o.q.set([0,0,0,1],4*i)
    o.escala.set([1,(alto+.005)/.4296,1],3*i)
  }
}

// Conservar la mano como ancla hasta el instante de suelta de la pista fuente.
// La parábola conserva su giro y su aterrizaje. Se corrige el origen sin saltos.
function entrega(d,q,pelvis,N,o){
  const suelta=Math.round(.31*N),g=sujeta(d,'arma')
  const vieja=Array.from(o.p.slice(3*suelta,3*suelta+3))
  const inicial=Array.from(o.q.slice(4*suelta,4*suelta+4))
  let delta,giro
  for(let i=0;i<N;i++){
    const w=mundo(d,q,pelvis,i,14),h=w[13],t=i/N
    const f=1-suave((t-.285)/.062)
    for(let k=0;k<15;k++)q[14+k].set(mezcla(lee(q,14+k,i),g.dedos[k],f),4*i)
    if(i<=suelta){
      const p=mas(h.p,gira(h.q,g.c)),u=por(h.q,g.q)
      o.p.set(p,3*i);o.q.set(u,4*i)
      if(i===suelta){delta=menos(p,vieja);giro=por(u,inv(inicial))}
    }else{
      const k=1-suave((i-suelta)/Math.max(1,60*Math.sqrt(2*(vieja[1]-.018)/9.81)))
      if(!k)break
      o.p.set(mas(Array.from(o.p.slice(3*i,3*i+3)),delta,k),3*i)
      o.q.set(por(parte(giro,k),o.q.slice(4*i,4*i+4)),4*i)
    }
  }
}

// Eje local y radio en mm. Las medidas proceden de Oficios/objetos*.py
// y Accion/objetos.mjs. El ancla de cada mano está en la pista de Biblioteca.
export const mangos={
  cavar_con_azada:{azada:[1,15]},echar_paja_con_horca:{horca:[1,15]},
  apretar_una_rueda:{llave_cruz:[0,12,[-.174,0,0],[.174,0,0]]},
  cerradura:{herramienta:[1,13,[0,0,0]]},
  empujar_la_camilla:{camilla_rodante:[2,21]},empujar_la_carretilla_de_carga:{carretilla_carga:[2,19]},
  tomar_nota:{boligrafo:[1,6,[0,-.068,0]]},palear:{pala:[1,18]},vaciar_un_cubo:{cubo:[2,16]},
  lanzar_una_bolsa_al_camion:{bolsa:[1,19]},alisar_con_llana:{llana:[2,18]},
  repartir_pienso:{cubo:[2,16]},arrastrar_la_manguera:{lanza:[1,18]},
  abrir_puerta_con_hacha:{hacha:[1,18]},usar_el_extintor:{extintor:[2,25,[0,.012,-.082]],boquilla:[2,18]},
  trabajar_bajo_el_coche:{carraca:[1,17]},cortar_en_tabla:{cuchillo:[2,16]},
  saltear_en_sarten:{sarten:[2,18]},usar_la_porra:{porra:[1,14,[0,0,0]]},
  llevar_una_bolsa:{bolsa:[2,14,[0,0,0]]},barrer:{escoba:[1,14,[0,1.34,0],[0,1.135,0]]},
  limpiar_cristales:{trapo:[1,14,[0,0,0]]},reparar_un_coche:{llave_inglesa:[1,14,[0,0,0]]},
  echar_gasolina:{manguera_de_surtidor:[1,14,[0,0,0]]},
  sacar_el_bate:{bate:[1,14,[0,0,0],[0,-.104,0]]},
  guardia_con_bate:{bate:[1,14,[0,0,0],[0,-.104,0]]},
  batazo_de_arriba:{bate:[1,14,[0,0,0],[0,-.104,0]]},
  direccion:{volante:[1,16,[-.17,0,0],[.17,0,0]]},
  cambiar_a_pistola:{fusil:[2,25,null,[0,.026,.267]]},
  andar_con_traje:{Maletin:[0,15,[0,.217,0]]},
  avanzar_tendido_con_fusil:{fusil:[2,19,[0,-.026,0],[0,-.01,.22]]},
  ariete:{Ariete:[2,18,[0,.158,-.188],[0,.158,.188]]},
  usar_pertiga:{Pertiga:[2,23,[0,0,.012],[0,0,.43]]},
  andar_con_traje_2:{Maletin:[0,15,[0,.217,0]]}
}
function fotograma(o,i){
  return {p:Array.from(o.p.subarray(3*i,3*i+3)),q:Array.from(o.q.subarray(4*i,4*i+4))}
}
const tramoSuave=(x,a,b)=>suave((x-a)/(b-a))
export function pesoMango(n,t,l){
  if(n==='lanzar_una_bolsa_al_camion')return 1-tramoSuave(t,.535,.623)
  if(n==='echar_gasolina')return tramoSuave(t,.045,.128)*(1-tramoSuave(t,.901,.964))
  if(n==='sacar_el_bate')return l?tramoSuave(t,.61,.89):tramoSuave(t,.055,.23)
  return 1
}
// El codo se mueve en la circunferencia de alcance. Elegir el giro de palma
// junto con el codo evita perder la barra cuando esta cambia de inclinación.
function buscaApoyo(d,w,l,toma,axis,g,previo,debajo=false){
  const j=11+l,s=l?1:-1,S=w[j].p
  const V=por(w[3].q,inv(d.r[3].q)),local=p=>gira(inv(V),p)
  const A=largo(d.huesos[j+1].t),B=largo(d.huesos[j+2].t)
  const normal=uni(gira(inv(d.huesos[j+2].q),d.huesos[j+2].t))
  const inicial=previo?por(entre(previo.axis,axis),previo.giro):por(entre(gira(g.q,[0,1,0]),axis),[0,0,0,1])
  let mejor
  function prueba(a){
    const giro=por(eje(axis,a),inicial),mano=menos(toma,gira(giro,g.c))
    const recta=gira(giro,normal),vec=menos(mano,S),r=largo(vec),e=uni(vec)
    const D=lim(r,Math.abs(A-B)+.001,A+B-.001)
    const x=(A*A-B*B+D*D)/(2*D),h=Math.sqrt(Math.max(0,A*A-x*x))
    const centro=mas(S,e,x)
    const po=mas(menos(mano,centro),recta,-B)
    const lateral=gira(V,[s*.226,-.435,-.187])
    const polo=mas(lateral,po,.41)
    const dir=uni(mas(polo,e,-pto(polo,e)))
    const codo=mas(centro,dir,h),v=uni(menos(mano,codo))
    const [u,y,z]=local(menos(codo,S)),n=local(gira(giro,gira(g.q,[0,0,1])))
    const penaliza=t=>Math.max(0,t)**2
    const coste=(debajo?400*penaliza(mano[1]-toma[1]+.045):0)+1400*(r-D)**2+150*penaliza(.148-r)+2.5*(1-pto(recta,v))+
      150*penaliza(.028-s*u)+65*penaliza(-.159-z)+9*penaliza(y+.15)+
      6*(u-s*.074)**2+2*(z-.064)**2+.21*n[1]+.23*s*n[0]+
      (previo?.16*a*a+6*largo(menos(codo,previo.codo))**2:0)
    if(!mejor||coste<mejor.coste)mejor={coste,giro,mano,codo,axis,a}
  }
  const salto=previo?.06:Math.PI/12
  for(let k=previo?-5:-12;k<=(previo?5:11);k++)prueba(k*salto)
  const a=mejor.a
  for(let k=-3;k<=3;k++)prueba(a+k*salto/4)
  return mejor
}
// Pinza de escritura. El eje local Y apunta desde la punta hacia el capuchón.
// El índice y el pulgar se oponen, el medio sostiene y los otros dos descansan.
function pinzaEscritura(d){
  const p=palmas(d)[0],h=d.huesos
  const palma=orientaPalma(p,[1,-.08,.015],[.06,-.12,1])
  const lapiz=por(eje([0,0,1],.63),eje([1,0,0],-.59))
  const q=por(inv(palma),lapiz)
  const y=uni(cruz(p.f,p.n))
  const c=mas(mas(mas(p.c,p.f,.05),p.n,.043),y,.016)
  const dedos=[]
  let semilla=71
  const azar=()=>2*(semilla=semilla*16807%2147483647)/2147483647-1
  for(const b of [14,17,20,23,26]){
    const pulgar=b===14
    const postura=([u,v,w,z,r])=>pulgar?[
      por(por(eje(p.f,u),eje(p.n,z)),h[b].q),
      por(por(h[b+1].q,eje([0,1,0],r)),eje([0,0,1],v)),
      por(h[b+2].q,eje([0,0,1],w))]:[
      por(por(h[b].q,eje([0,1,0],z)),eje([0,0,1],u)),
      por(h[b+1].q,eje([0,0,1],v)),por(h[b+2].q,eje([0,0,1],w))]
    const meta=b===14?[.006,.004,-.003]:b===17?[-.006,0,.002]:[.003,-.009,.006]
    const nota=v=>{
      let coste=0,contacto=1e5
      for(const [k,r] of pielDedo(d,q,c,b,postura(v))){
        const e=1000*Math.hypot(r[0],r[2])-6
        if(e<.25)coste+=24*(.25-e)**2
        if(k===2&&b<=20)contacto=Math.min(contacto,(e-.25)**2+.26e6*largo(menos(r,meta))**2)
      }
      return coste+(b<=20?contacto:0)+6*(v[0]-.42)**2+5*(v[1]-.92)**2+7*(v[2]-.5)**2+5*v[3]**2
    }
    const min=pulgar?[-1.4,-.14,-.1,-1.5,-.85]:[-.43,.05,.04,-.42]
    const max=pulgar?[1.5,1.3,1.2,1.5,.85]:[1.4,1.75,1.25,.42]
    let v=pulgar?[.65,.4,.32,0,0]:[.4,.95,.48,0],mejor=nota(v)
    const N=pulgar?1400:b<=20?850:0
    for(let i=0;i<N;i++){
      const u=v.map((t,j)=>i<N*.22?min[j]+(max[j]-min[j])*(azar()+1)/2:lim(t+azar()*.45*(1-i/N)**1.4,min[j],max[j]))
      const coste=nota(u)
      if(coste<mejor){mejor=coste;v=u}
    }
    dedos.push(...postura(v))
  }
  return {c,q,dedos}
}

function herramienta(d,m,q,pelvis,N,objetos){
  const tabla=mangos[m.nombre]
  if(!tabla)return
  const cache=new Map()
  // El bate tiene dos pistas visibles por turnos. Transportar el giro y
  // el punto de contacto por la entrega, sin recalcular la otra cara del mango.
  const continuidad=new Map()
  for(const [k,o] of objetos.entries()){
    if(!tabla[o.nombre])continue
    const [ejeLocal,mm,der,izq]=tabla[o.nombre]
    const origen=m.objetos[k]
    const manos=[der??origen?.der,izq??origen?.izq]
    const anterior=continuidad.get(o.nombre)??[null,null]
    continuidad.set(o.nombre,anterior)
    const ejeObjeto=[0,0,0];ejeObjeto[ejeLocal]=1
    for(let i=0;i<N;i++){
      if(!o.ve[i])continue
      const w=mundo(d,q,pelvis,i,37),f=fotograma(o,i)
      for(const [lado,ancla] of manos.entries()){
        if(!ancla)continue
        const l=lado*23,b=13+l,peso=pesoMango(m.nombre,i/(N-1),l)
        if(!peso)continue
        const clave=mm+':'+l
        if(!cache.has(clave))cache.set(clave,o.nombre==='boligrafo'?pinzaEscritura(d):sujeta(d,'mango',.001,l,mm*.001))
        const g=cache.get(clave)
        const toma=mas(f.p,gira(f.q,ancla))
        let signo=anterior[lado]?.signo??1
        const base=gira(f.q,ejeObjeto)
        let axis=base.map(x=>signo*x)
        let r=buscaApoyo(d,w,l,toma,axis,g,anterior[lado])
        if(!anterior[lado]&&o.nombre!=='boligrafo'){
          const opuesto=buscaApoyo(d,w,l,toma,axis.map(x=>-x),g,null)
          if(opuesto.coste<r.coste){r=opuesto;signo=-1}
        }
        r.signo=signo
        anterior[lado]=r
        colocaBrazo(d,q,w,i,l,r.mano,r.giro,r.codo)
        if(o.nombre==='llana'){
          const real=mundo(d,q,pelvis,i,14)[13]
          o.p.set(mas(real.p,gira(real.q,g.c)),i*3)
        }
        if(peso<1)for(let j=b-2;j<=b;j++)
          q[j].set(mezcla(por(inv(w[j-1].q),w[j].q),lee(q,j,i),peso),4*i)
        g.dedos.forEach((v,k)=>q[b+1+k].set(mezcla(lee(q,b+1+k,i),v,peso),4*i))
      }
    }
  }
  // Corregir sólo picos de giro del antebrazo. El útil tiene dos apoyos,
  // por lo que se conserva el centro de cada muñeca al suavizar.
  if(['sacar_el_bate','arrastrar_la_manguera'].includes(m.nombre))
    for(const l of [0,23])suaviza(d,m,q,pelvis,N,l,[])

  if(['empujar_la_camilla','empujar_la_carretilla_de_carga','arrastrar_la_manguera','sacar_el_bate','cambiar_a_pistola'].includes(m.nombre))
    for(const l of [0,23])giroDeCodo(d,q,l,N)
}

// Tras resolver las manos, girar el húmero sobre su propio eje y compensar
// el antebrazo. El contacto no se desplaza y la piel no se pinza en el codo.
function giroDeCodo(d,q,l,N){
  const b=11+l,c=b+1,e=uni(d.huesos[c].t),angulos=[]
  let anterior=0
  for(let i=0;i<N;i++){
    const r=por(lee(q,c,i),inv(d.huesos[c].q))
    let a=2*Math.atan2(pto(r,e),r[3])
    while(a-anterior>Math.PI)a-=2*Math.PI
    while(a-anterior< -Math.PI)a+=2*Math.PI
    anterior=a
    angulos.push(lim(a*.63,-1.69,1.69))
  }
  for(let i=0;i<N;i++){
    const v=angulos.slice(Math.max(0,i-4),i+5)
    const giro=eje(e,v.reduce((t,x)=>t+x)/v.length)
    q[b].set(por(lee(q,b,i),giro),4*i)
    q[c].set(por(inv(giro),lee(q,c,i)),4*i)
  }
}

// Tratar el salto en la pista que lo origina. Filtrar sólo los brazos
// dejaba a las dos manos siguiendo un salto de la propia lanza.
function amortigua(pista,N,paso,riesgo){
  const copia=pista.slice()
  for(let i=0;i<N;i++){
    if(!riesgo[i])continue
    let suma=0,media,primero=Math.max(0,i-5)
    for(let k=primero;k<=Math.min(i+5,N-1);k++){
      const peso=6-Math.abs(i-k),u=Array.from(copia.subarray(k*paso,k*paso+paso))
      suma+=peso
      if(!media)media=u
      else media=paso===4?mezcla(media,u,peso/suma):mas(media,menos(u,media),peso/suma)
    }
    const a=Array.from(copia.subarray(i*paso,i*paso+paso))
    pista.set(paso===4?mezcla(a,media,riesgo[i]):mas(a,menos(media,a),riesgo[i]),i*paso)
  }
}
function picos(pista,N){
  const riesgo=new Float32Array(N)
  for(let i=1;i<N;i++){
    if(Math.abs(por(inv(lee([pista],0,i-1)),lee([pista],0,i))[3])>Math.cos(10/R))continue
    for(let j=Math.max(0,i-9);j<Math.min(N,i+9);j++)
      riesgo[j]=Math.max(riesgo[j],suave((9-Math.abs(j-i+.5))/4))
  }
  return riesgo
}

// Un centro por útil. Los objetos guiados por la mano pueden adaptarse al
// alcance del actor. Los que descansan en el suelo conservan su altura.
function preparaUtil(d,m,q,pelvis,N,objetos){
  const n=m.nombre
  const utiles=mangos[n]
  if(!utiles)return
  for(const [k,o] of objetos.entries()){
    if(!utiles[o.nombre])continue
    if(o.nombre==='lanza'){
      const riesgo=picos(o.q,N)
      amortigua(o.p,N,3,riesgo)
      amortigua(o.q,N,4,riesgo)
    }
    for(let i=0;i<N;i++){
      if(!o.ve[i])continue
      const w=mundo(d,q,pelvis,i,37),T=por(w[3].q,inv(d.r[3].q))
      const V=p=>gira(T,p),f=fotograma(o,i),t=i/(N-1)
      let p=f.p,r=f.q
      if(n==='cerradura'){
        // La punta entra en la ranura al girar, el mango queda en la palma.
        const u=tramoSuave(t,.09,.38)*(1-tramoSuave(t,.7,.95))
        const giro=tramoSuave(t,.4,.52)-tramoSuave(t,.59,.7)
        r=por(eje([0,0,1],giro*.71),eje([1,0,0],.72+.85*u))
        p=mas(mas(w[11].p,V([-.074,-.39,.24])),menos([-.004,1.08,.305],mas(w[11].p,V([-.074,-.39,.24]))),u)
      }
      if(o.nombre==='azada'||o.nombre==='horca'){
        for(let k=0;k<3;k++)for(const l of [0,23]){
          const a=l?m.objetos[0].izq:m.objetos[0].der
          const v=menos(mas(p,gira(r,a)),w[11+l].p)
          const L=largo(d.huesos[12+l].t)+largo(d.huesos[13+l].t)
          if(largo(v)>L-.014)p=mas(p,uni(v),L-.014-largo(v))
        }
      }
      if(n==='barrer'){
        const alta=mas(p,gira(r,[0,1.34,0])),z=pto(menos(alta,w[3].p),V([0,0,1]))
        const frente=V([0,0,1]);frente[1]=0
        p=mas(p,frente,Math.max(0,.334-z))
      }
      if(o.nombre==='bate'){
        // La mano de abajo se acerca por delante. El extremo del bate no
        // cambia de lado cuando se entrega de una pista a la otra.
        const saca=n==='sacar_el_bate',golpe=n==='batazo_de_arriba'
        if(saca){
          const sube=tramoSuave(t,.245,.72)
          p=mas(w[3].p,V([-.328+.274*sube,-.332+.392*sube,.217+.18*sube]))
          r=por(T,por(eje([1,0,0],.46+.684*(1-sube)),eje([0,0,1],.26+.865*(1-sube))))
        }else if(golpe){
          const golpea=tramoSuave(t,.262,.63),recoge=tramoSuave(t,.665,.97)
          const alza=tramoSuave(t,0,.24)
          p=mas(w[3].p,V([-.121+.175*golpea-.105*recoge,.145+.106*alza-.29*golpea+.085*recoge,.344+.019*golpea-.016*recoge]))
          r=por(T,por(eje([1,0,0],.15-.61*alza+1.65*golpea-.46*recoge),eje([0,0,1],.27-.24*golpea+.21*recoge)))
        }else{
          const z=pto(menos(p,w[3].p),V([0,0,1]))
          p=mas(p,V([0,0,1]),Math.max(0,.357-z))
        }
      }
      if(n==='avanzar_tendido_con_fusil'){
        // La trayectoria descansa a ras de suelo. Acercar el arma si
        // alguna mano agotaría el alcance al alternar los apoyos.
        for(let paso=0;paso<3;paso++)for(const [k,b] of [11,34].entries()){
          const a=mas(p,gira(r,utiles.fusil[2+k]))
          const v=menos(w[b].p,a),maximo=largo(d.huesos[b+1].t)+largo(d.huesos[b+2].t)-.025
          p=mas(p,uni(v),Math.max(0,largo(v)-maximo))
        }
        p[1]=Math.max(.069,p[1])
      }
      if(n==='ariete'||n==='usar_pertiga'){
        const ariete=n==='ariete'
        const hacia=uni(cruz(menos(w[34].p,w[11].p),[0,1,0]))
        const marco=base(cruz([0,1,0],hacia),[0,1,0],hacia)
        const direccion=gira(r,[0,0,1])
        const v=gira(inv(marco),direccion)
        const balanceo=lim(pto(menos(p,w[3].p),hacia),.2,.43)
        const giro=ariete?.78:.67
        r=por(marco,por(eje([0,1,0],giro+.17*v[0]),eje([1,0,0],-lim(v[1],-.36,.52))))
        const centro=mas(w[3].p,gira(marco,[ariete?0:-.042,ariete?-.246:-.082,(ariete?.19:.237)+balanceo*.45]))
        p=ariete?centro:menos(centro,gira(r,[0,0,.21]))
      }
      if(n==='usar_la_porra'){
        const z=pto(menos(p,w[3].p),V([0,0,1]))
        p=mas(p,V([0,0,1]),Math.max(0,.305-z))
      }
      if(n==='llevar_una_bolsa'||n==='andar_con_traje'||n==='andar_con_traje_2'){
        const asa=n==='llevar_una_bolsa'?[0,0,0]:[0,.217,0]
        const a=mas(p,gira(r,asa)),u=menos(a,w[11].p)
        const z=lim(pto(u,V([0,0,1])),-.08,.21)
        const L=largo(d.huesos[12].t)+largo(d.huesos[13].t)
        const c=mas(w[11].p,V([-.147,-Math.sqrt(Math.max(.05,(L+.032)**2-z*z-.147**2)),z]))
        r=por(eje([0,1,0],asa[1]?Math.PI/2:0),eje([1,0,0],z*.32))
        p=menos(c,gira(r,asa))
      }
      if(n==='trabajar_bajo_el_coche'){
        p=mas(w[11].p,[-.023,.391+.021*Math.sin(t*19),-.11])
      }
      if(n==='limpiar_cristales'){
        const z=pto(menos(p,w[3].p),V([0,0,1]))
        p=mas(p,V([0,0,1]),.41-z)
      }
      if(o.nombre==='boligrafo'){
        const bloc=fotograma(objetos[0],i)
        const punta=mas(bloc.p,gira(bloc.q,[.04*Math.sin(t*32),.018+.016*(1-tramoSuave(t,.09,.16)),-.02+.027*Math.cos(t*7)]))
        r=por(bloc.q,por(eje([0,0,1],.63),eje([1,0,0],-.59)))
        p=menos(punta,gira(r,[0,-.108,0]))
      }
      o.p.set(p,3*i);o.q.set(r,4*i)
    }
  }
}

// El marco del asiento sigue a la pelvis en la entrada y en la salida.
// La rodilla se acerca al centro sin girar el pie alrededor del muslo.
function asientoCoche(d,m,q,pelvis,N,objetos){
  const conduce=m.nombre==='direccion'
  const volante={nombre:'volante',p:new Float32Array(3*N),q:new Float32Array(4*N),ve:new Uint8Array(N).fill(1)}
  if(conduce)objetos.push(volante)
  for(let i=0;i<N;i++){
    const t=i/(N-1),peso=conduce?1:m.nombre==='entrar_en_el_coche'?tramoSuave(t,.46,.74):1-tramoSuave(t,.2,.47)
    if(!peso)continue
    const w=mundo(d,q,pelvis,i,37)
    const v=menos(w[29].p,w[6].p),X=uni([v[0],0,v[2]]),Y=[0,1,0],Z=cruz(X,Y),T=base(X,Y,Z)
    for(const l of [0,23]){
      const j=6+l,s=l?1:-1,u=uni(menos(w[j+1].p,w[j].p))
      const a=pto(X,u),cambio=s*Math.min(.196,Math.max(.052,a*s))-a
      const r=parte(entre(u,uni(mas(u,X,cambio))),peso)
      const nuevo=por(r,w[j].q)
      q[j].set(por(inv(w[d.huesos[j].padre].q),nuevo),4*i)
      const espinilla=por(r,w[j+1].q)
      const b=uni(menos(w[j+2].p,w[j+1].p))
      const meta=uni(mas(b,X,-.66*pto(b,X)))
      const corr=parte(entre(gira(r,b),meta),peso)
      const final=por(corr,espinilla)
      q[j+1].set(por(inv(nuevo),final),4*i)
      q[j+2].set(por(inv(final),w[j+2].q),4*i)
      frena(q,j+2,i,d.huesos[j+2].q,55)
    }
    if(conduce){
      const alto=largo(menos(w[11].p,w[0].p))
      const giro=.66*Math.cos(2*Math.PI*t-.75)
      volante.p.set(mas(w[0].p,gira(T,[0,.72*alto,.407])),3*i)
      volante.q.set(por(T,por(eje([1,0,0],.28),eje([0,0,1],giro))),4*i)
    }
  }
  if(!conduce)corrigeSuela(d,q,pelvis,N)
}

// Ajustar una sola vez en el marco de la pelvis. La pinza del pulgar
// busca el canto inferior del cinturón, los otros dedos siguen la sarga.
function dedosCadera(d,giro,centro){
  const ropa=d.bolsillo,h=d.huesos,p=palmas(d)[0]
  const muneca=menos(centro,gira(giro,p.c)),resultado=[]
  const desplazamiento=gira(inv(giro),muneca).map(x=>-x)
  for(const b of [14,17,20,23,26]){
    const pulgar=b===14
    let mejor=Infinity,elegido
    for(let i=0;i<=(pulgar?24:28);i++)for(let j=0;j<=(pulgar?18:0);j++){
      const flex=-.63+i*.03
      const pose=pulgar?[
        por(por(eje(p.f,(i-12)*.075),eje(p.n,(j-9)*.088)),h[b].q),
        por(h[b+1].q,eje([0,0,1],.24)),por(h[b+2].q,eje([0,0,1],.46))]:
        [por(h[b].q,eje([0,0,1],flex)),por(h[b+1].q,eje([0,0,1],.035)),h[b+2].q]
      let punta=1e5,tope=0
      for(const [k,[x,y,z]] of pielDedo(d,inv(giro),desplazamiento,b,pose)){
        const altura=tramoSuave(y,.001,.025)
        const fondo=ropa.fondo+((pulgar?(ropa.canto+ropa.borde)*.5:ropa.borde)-ropa.fondo)*altura
        const mm=(z-fondo-(pulgar?0:.004))*1000
        tope=Math.max(tope,-mm)
        if(k===2)punta=Math.min(punta,(mm-1)**2+(pulgar?1e6*((y-.046)**2+(ropa.estuche?.6*(x+.004)**2:0)):0))
      }
      const coste=punta+tope**2*9+(pulgar?.15*((i-12)**2+(j-9)**2):25*flex**2)
      if(coste<mejor){mejor=coste;elegido=pose}
    }
    resultado.push(...elegido)
  }
  return resultado
}

function manosCercanas(d,m,q,pelvis,N,objetos){
  const P=palmas(d),n=m.nombre
  if(n==='tomar_nota'){
    // Bajar el bloc y la referencia de la punta en el mismo marco.
    const bloc=objetos[0]
    for(let i=0;i<N;i++){
      const w=mundo(d,q,pelvis,i,4),T=por(w[3].q,inv(d.r[3].q))
      bloc.p.set(mas(fotograma(bloc,i).p,gira(T,[.014,-.128,.074])),i*3)
    }
  }
  let contacto
  const ancho=n==='frotarse_las_manos'?apoyoPalmas(d,P):0
  for(let i=0;i<N;i++){
    const w=mundo(d,q,pelvis,i,37),t=i/60,u=i/(N-1)
    const T=por(w[3].q,inv(d.r[3].q)),V=p=>gira(T,p)
    for(const [k,p] of P.entries()){
      const s=k?1:-1,j=p.j,S=w[j-2].p
      let centro,normal,dedos,polo=[s*.127,-.27,.064],curva=.055
      if(n==='frotarse_las_manos'){
        const paso=.019*Math.sin(t*12)
        centro=mas(w[3].p,V([s*(ancho+.002),.012+s*paso,.376+s*paso]))
        normal=V([-s,0,0]);dedos=V([0,.72,.7]);curva=-.14
      }else if(n==='manos_atras'){
        centro=mas(w[0].p,V([s*.048,.056+s*.021,-.233]))
        normal=V([0,-s,.12]);dedos=V([-s,0,.03]);polo=[s*.124,-.295,-.21]
      }else if(n==='mano_en_el_bolsillo'&&!k){
        // El pantalón cerrado del reparto no tiene cavidad. Apoyo con
        // el pulgar junto a la entrada y el resto de dedos sobre la tela.
        const U=por(w[0].q,inv(d.r[0].q)),ropa=d.bolsillo
        const sitio=ropa.estuche?-.058:ropa.adelantada?-.029:ropa.ocupado?-.038:-.084
        centro=mas(w[0].p,gira(U,[sitio,ropa.estuche?.051:.05,ropa.borde+(ropa.estuche?.004:ropa.ocupado?.003:0)]))
        normal=gira(U,[.07,ropa.adelantada?.41:.26,-1])
        dedos=gira(U,[ropa.estuche?.62:.40,-1,-.025])
        polo=[-.171,-.292,ropa.ocupado?.195:.122];curva=-.14
      }else if(n==='tomar_nota'&&k){
        const f=fotograma(objetos[0],i)
        centro=mas(f.p,gira(f.q,[.045,-.036,-.018]))
        normal=gira(f.q,[0,1,0]);dedos=gira(f.q,[-.57,.05,1])
      }else if(n==='manejar_robot'){
        const mando=objetos.find(x=>x.nombre==='Mando')
        const f=fotograma(mando,i)
        centro=mas(f.p,gira(f.q,[s*.148,-.043,-.043]))
        normal=gira(f.q,[-s*.52,1,0]);dedos=gira(f.q,[0,0,1]);curva=.31
      }else if(n==='vaciar_un_cubo'&&k){
        const f=fotograma(objetos[0],i)
        centro=mas(f.p,gira(f.q,[.181,-.26,.032]))
        normal=gira(f.q,[-1,0,0]);dedos=gira(f.q,[0,.36,1])
        polo=[.185,-.254,.041]
      }else continue
      const giro=orientaPalma(p,normal,dedos)
      colocaBrazo(d,q,w,i,k*23,menos(centro,gira(giro,p.c)),giro,mas(S,V(polo)))
      if(n==='mano_en_el_bolsillo'&&!k){
        const U=por(w[0].q,inv(d.r[0].q))
        contacto??=dedosCadera(d,por(inv(U),giro),gira(inv(U),menos(centro,w[0].p)))
        contacto.forEach((v,k)=>q[14+k].set(v,4*i))
      }else for(let b=1;b<=15;b++)q[j+b].set(por(d.huesos[j+b].q,eje([0,0,1],b<=3?.13:curva)),4*i)
    }
  }
}

function corrigeEscena(d,m,q,pelvis,N,objetos){
  const n=m.nombre
  if(['arrastrarse','arrastrarse_bucle','dormir_tumbado','trabajar_bajo_el_coche'].includes(n))apoyoBajo(d,m,q,pelvis,N)
  if(['disparar','asomarse_y_cubrirse','cambiar_a_pistola'].includes(n))intervencion(d,m,q,pelvis,N,objetos)
  if(n==='sacar_el_bate'){
    // El empalme original corta la pose completa, incluida la raíz.
    // Anticipar el giro y amortiguar también la pelvis antes de situar el bate.
    const corte=m.objetos[1].primero
    const riesgo=Array.from({length:N},(_,i)=>suave((16-Math.abs(i-corte+.5))/6))
    for(let pasada=0;pasada<3;pasada++){
      for(const pista of q)amortigua(pista,N,4,riesgo)
      amortigua(pelvis,N,3,riesgo)
    }
    corrigeSuela(d,q,pelvis,N)
    for(let i=0;i<N;i++){
      const w=mundo(d,q,pelvis,i,37),T=por(w[3].q,inv(d.r[3].q))
      const t=i/(N-1)
      const meta=mas(w[34].p,gira(T,[.098-.216*t,-.443+.329*t,.129+.197*t]))
      colocaBrazo(d,q,w,i,23,meta,orientaPalma(palmas(d)[1],gira(T,[-1,0,0]),gira(T,[0,-.8+t,1])),mas(w[34].p,gira(T,[.146,-.271,.016])))
    }
  }
  if(n==='coger_del_suelo')cartera(d,q,pelvis,N,objetos[0])
  if(n==='bajar_del_estribo_D'||n==='sacar_el_bate'){
    for(let i=0;i<N;i++){
      const w=mundo(d,q,pelvis,i,4)
      const neutro=por(w[0].q,por(inv(d.r[0].q),d.r[3].q))
      frena(q,3,i,por(inv(w[2].q),neutro),60)
    }
  }
  if(['entrar_en_el_coche','salir_del_coche','direccion'].includes(n))asientoCoche(d,m,q,pelvis,N,objetos)
  if(n==='manejar_robot'){
    const robot=objetos.find(o=>o.nombre==='Robot'),mando=objetos.find(o=>o.nombre==='Mando')
    for(let i=0;i<N;i++){
      const t=i/(N-1),f=tramoSuave(t,.15,.83)
      // En Especiales el vehículo avanza por el suelo, independiente del giro del operador.
      robot.p.set([.48,0,1.52+.71*f],3*i)
      robot.q.set(eje([0,1,0],(-9+17*tramoSuave(t,.35,.68))/R),4*i)
      const w=mundo(d,q,pelvis,i,6),V=por(w[3].q,inv(d.r[3].q))
      mando.p.set(mas(w[3].p,gira(V,[0,-.096+.007*Math.cos(t*14),.348])),3*i)
      mando.q.set(por(V,eje([1,0,0],-.26+.05*Math.sin(t*7))),4*i)
    }
  }
  if(n==='vaciar_un_cubo'){
    const o=objetos[0]
    for(let i=0;i<N;i++){
      const w=mundo(d,q,pelvis,i,12),V=por(w[3].q,inv(d.r[3].q))
      const t=i/(N-1),v=tramoSuave(t,.19,.53)*(1-tramoSuave(t,.62,.94))
      // El fondo asciende hacia la mano izquierda. El borde vierte por la derecha.
      o.p.set(mas(w[3].p,gira(V,[-.084-.103*v,-.095+.056*v,.395+.117*v])),i*3)
      o.q.set(por(V,eje([0,0,1],1.81*v)),i*4)
    }
  }
  if(['tomar_nota','vaciar_un_cubo','manejar_robot','frotarse_las_manos','manos_atras','mano_en_el_bolsillo'].includes(n))
    manosCercanas(d,m,q,pelvis,N,objetos)
  preparaUtil(d,m,q,pelvis,N,objetos)
}

// Sostener el arma por la empuñadura existente. La mano de apoyo sigue a
// la fuerte en la presentación y queda libre al pasar del fusil a la corta.
function intervencion(d,m,q,pelvis,N,objetos){
  const n=m.nombre,pistola=objetos.find(o=>o.nombre==='pistola'),fusil=objetos.find(o=>o.nombre==='fusil')
  const g=sujeta(d,'arma',.001),P=palmas(d)
  const cambio=n==='cambiar_a_pistola'
  for(let i=0;i<N;i++){
    const w=mundo(d,q,pelvis,i,37),T=por(w[3].q,inv(d.r[3].q)),V=a=>gira(T,a),t=i/(N-1)
    if(cambio){
      const f=tramoSuave(t,.19,.64)
      const p=mas(w[3].p,V([.084+.25*f,.017-.16*f,.539-.205*f]))
      const giro=por(T,por(eje([0,1,0],.487-.38*f),eje([1,0,0],.08+.923*f)))
      // Centro del guardamanos de Armas-realistas en el visor.
      const ancla=[0,.026,.267],fuerte=menos(p,gira(giro,ancla))
      fusil.p.set(fuerte,i*3)
      fusil.q.set(giro,i*4)
      const suelta=tramoSuave(t,.174,.47),sube=tramoSuave(t,.52,.79)
      const funda=mas(w[6].p,V([-.128,.094,.048]))
      const sale=mas(fuerte,menos(funda,fuerte),suelta)
      const largoTotal=largo(d.huesos[12].t)+largo(d.huesos[13].t)
      const meta=mas(sale,menos(mas(w[11].p,V([.083,-.03,largoTotal+.036])),sale),sube)
      const rodea=Math.sin(Math.PI*suelta)+Math.sin(Math.PI*sube)
      const centro=mas(meta,V([-.132,.018,.167]),rodea)
      const abajo=por(T,eje([1,0,0],1.39))
      const r=por(mezcla(mezcla(giro,abajo,suelta),T,sube),inv(g.q))
      colocaBrazo(d,q,w,i,0,menos(centro,gira(r,g.c)),r,mas(w[11].p,V([-.18,-.226,.075-.192*suelta+.244*sube])))
      frena(q,13,i,d.huesos[13].q,77)
      const apoyo=mundo(d,q,pelvis,i,14)[13]
      const ajustado=mas(apoyo.p,gira(apoyo.q,g.c))
      fusil.p.set(mas(fuerte,menos(ajustado,centro),1-suelta),3*i)
      g.dedos.forEach((v,k)=>q[14+k].set(mezcla(v,d.huesos[14+k].q,.68*Math.sin(Math.PI*suelta)),4*i))
      if(pistola.ve[i]){
        const h=mundo(d,q,pelvis,i,14)[13]
        pistola.p.set(mas(h.p,gira(h.q,g.c)),i*3)
        pistola.q.set(por(h.q,g.q),i*4)
      }
      continue
    }
    const f=fotograma(pistola,i)
    const alcance=largo(d.huesos[12].t)+largo(d.huesos[13].t)
    const frente=gira(f.q,[0,0,1])
    const horizontal=uni([frente[0],lim(frente[1],-.085,.133),frente[2]])
    f.q=mezcla(f.q,por(entre(frente,horizontal),f.q),.86)
    const deseado=mas(w[11].p,gira(f.q,[.146,-.028,alcance+.028]))
    const centro=mas(f.p,menos(deseado,f.p),.935)
    const giro=por(f.q,inv(g.q)),ancla=menos(centro,gira(giro,g.c))
    colocaBrazo(d,q,w,i,0,ancla,giro,mas(w[11].p,V([-.13,-.155,.24])))
    g.dedos.forEach((v,k)=>q[14+k].set(v,i*4))
    const mano=mundo(d,q,pelvis,i,14)[13]
    const real=mas(mano.p,gira(mano.q,g.c))
    pistola.p.set(real,3*i);pistola.q.set(por(mano.q,g.q),4*i)
    const apoyo=orientaPalma(P[1],gira(f.q,[-1,0,0]),gira(f.q,[0,.09,1]))
    const meta=mas(real,gira(f.q,[.033,-.018,.002]))
    colocaBrazo(d,q,w,i,23,menos(meta,gira(apoyo,P[1].c)),apoyo,mas(w[34].p,V([.13,-.16,.22])))
    for(let j=40;j<=51;j++)q[j].set(por(d.huesos[j].q,eje([0,0,1],[.47,.82,.51][(j-40)%3])),4*i)
  }
}

function apoyoBajo(d,m,q,pelvis,N){
  const tumbado=m.nombre==='trabajar_bajo_el_coche',repta=m.nombre.startsWith('arrastrarse')
  const ajuste=[]
  for(let i=0;i<N;i++){
    const w=mundo(d,q,pelvis,i,37)
    let bajo=Infinity
    for(const j of [0,1,2,3,6,29])for(const a of d.suela[j]??[])
      bajo=Math.min(bajo,w[j].p[1]+gira(w[j].q,a)[1])
    // La tabla lleva cojín bajo la nuca y una base más baja bajo la pelvis.
    // El equipo de cintura puede sobresalir por los costados del apoyo.
    ajuste.push(tumbado?.225-w[0].p[1]:Number.isFinite(bajo)?lim(.003-bajo,0,.085):0)
    if(!repta)continue
    for(const l of [0,23]){
      const j=l+11,h=w[j+2],c=w[j+1]
      const e=suave((.086-Math.min(h.p[1],c.p[1]))/.073)
      if(!e)continue
      const meta=h.p.slice(),polo=c.p.slice()
      meta[1]=Math.max(.039,meta[1])
      polo[1]=Math.max(.075,polo[1]);polo[0]+=(l?1:-1)*.075
      colocaBrazo(d,q,w,i,l,meta,h.q,polo)
      for(let j=11+l;j<=13+l;j++)q[j].set(mezcla(por(inv(w[j-1].q),w[j].q),lee(q,j,i),e),4*i)
      frena(q,13+l,i,d.huesos[13+l].q,78)
    }
  }
  for(let i=0;i<N;i++){
    const a=ajuste.slice(Math.max(0,i-4),i+5)
    pelvis[3*i+1]+=a.reduce((s,v)=>s+v,0)/a.length
  }
}

// La cartera comparte el cierre en pinza con el móvil, con su propio
// grosor. El instante de recogida es el mínimo de altura de la pista.
function cartera(d,q,pelvis,N,o){
  const g=sujeta(d,'cartera',.001)
  const orienta=base([0,1,0],[0,0,1],[1,0,0])
  let toma=0,min=Infinity
  for(let i=0;i<N;i++){
    const h=mundo(d,q,pelvis,i,14)[13],y=mas(h.p,gira(h.q,g.c))[1]
    if(y<min){min=y;toma=i}
  }
  // Bajar el hombro antes de extender el codo. La mano pasa por fuera
  // de la rodilla. La longitud del brazo determina la inclinación necesaria.
  const largoBrazo=largo(d.huesos[12].t)+largo(d.huesos[13].t)
  const hombro=mundo(d,q,pelvis,toma,12)[11].p
  const flexion=lim((hombro[1]-largoBrazo-.073)/.204,0,.49)
  for(let i=0;i<N;i++){
    const t=tramoSuave(i,toma-34,toma)*(1-tramoSuave(i,toma+2,toma+34))
    if(!t)continue
    const w=mundo(d,q,pelvis,i,4),giro=eje(uni([.5,0,1]),flexion*t)
    q[2].set(por(inv(w[1].q),por(giro,w[2].q)),4*i)
  }
  const w0=mundo(d,q,pelvis,toma,37),P=palmas(d)[0]
  const mano=orientaPalma(P,[1,-.12,.05],[0,-1,.12])
  const centro=mas(w0[11].p,[-.025,0,.076])
  const rot=por(por(mano,g.q),orienta)
  const espesor=r=>[.053,.0075,.044].reduce((a,t,i)=>a+t*Math.abs(gira(r,[+(i===0),+(i===1),+(i===2)])[1]),0)
  centro[1]=espesor(rot)
  for(let i=0;i<N;i++){
    const u=tramoSuave(i,toma-30,toma-3),w=mundo(d,q,pelvis,i,37),h=w[13]
    const v=1-tramoSuave(i,toma,toma+31)
    if(u>0){
      const giro=mezcla(h.q,mano,v)
      const destino=menos(centro,gira(giro,g.c))
      const meta=mas(h.p,menos(destino,h.p),v)
      meta[0]=Math.min(meta[0],w[7].p[0]-.111*v+.43*(1-v))
      colocaBrazo(d,q,w,i,0,meta,giro,mas(w[11].p,[-.17,-.28,-.04]))
      for(let j=11;j<=13;j++)q[j].set(mezcla(por(inv(w[j-1].q),w[j].q),lee(q,j,i),u),4*i)
      g.dedos.forEach((v,k)=>q[14+k].set(mezcla(lee(q,14+k,i),v,u),4*i))
    }
    const a=mundo(d,q,pelvis,i,14)[13]
    const plana=por(entre(gira(rot,[0,1,0]),[0,1,0]),rot)
    const r=i<toma?mezcla(plana,rot,tramoSuave(i,toma-6,toma)):por(por(a.q,g.q),orienta)
    const p=i<toma?[centro[0],espesor(r),centro[2]]:mas(a.p,gira(a.q,g.c))
    p[1]=Math.max(p[1],espesor(r))
    o.p.set(p,3*i);o.q.set(r,4*i)
  }
}

// Medidas del tramo de agarre de los modelos que dibuja el visor, en mm.
export const radiosCalle={navaja:11,cuchillo:13,machete:14,botella_rota:16,cadena:12,barra_hierro:14,bate:14}
const presasPorCuerpo=new WeakMap()
function presaCalle(d,mm,l=0){
  if(!presasPorCuerpo.has(d))presasPorCuerpo.set(d,new Map())
  const mapa=presasPorCuerpo.get(d),clave=mm+':'+l
  if(!mapa.has(clave))mapa.set(clave,sujeta(d,mm?'mango':'arma',.001,l,mm*.001))
  return mapa.get(clave)
}
function cierraCalle(q,i,l,g,peso=1){
  g.dedos.forEach((v,k)=>q[14+l+k].set(peso===1?v:mezcla(lee(q,14+l+k,i),v,peso),4*i))
}
function brazoCalle(d,q,w,i,l,meta,r,polo,tope=74){
  colocaBrazo(d,q,w,i,l,meta,r,polo)
  frena(q,13+l,i,d.huesos[13+l].q,tope)
}
function ajustaFamilia(d,m,q,pelvis,N,objetos,f){
  const mm=radiosCalle[f]
  if(!mm)return fuegoCalle(d,m,q,pelvis,N,objetos,f,m.nombre.endsWith('_recargar')&&['revolver','escopeta','recortada','ametralladora'].includes(f))
  const o=objetos.find(x=>x.hueso===13&&x.nombre===f)
  if(!o)return
  const doble=f==='bate'||f==='barra_hierro',g=presaCalle(d,mm)
  const abajo=f==='bate'?-.103:.162
  const inicio=o.ve.indexOf(1),fin=o.ve.lastIndexOf(1)
  const prev=[null,null]
  for(let i=Math.max(0,inicio-13);i<=Math.min(N-1,fin+13);i++){
    const peso=tramoSuave(i,inicio-13,inicio)*(1-tramoSuave(i,fin,fin+13))
    const original=[11,12,13].map(j=>lee(q,j,i))
    const w=mundo(d,q,pelvis,i,37),T=por(w[3].q,inv(d.r[3].q)),V=u=>gira(T,u)
    const h=w[13],a=fotograma(o,lim(i,inicio,fin)),e=gira(a.q,[0,1,0])
    if(doble){
      // Usar el recorrido del centro de las manos. El eje original llega a
      // invertir la punta en plena preparación. La muñeca no puede seguirlo.
      const t=i/(N-1),n=m.nombre,signo=f==='bate'?-1:1
      const medio=mas(a.p,e,abajo*.5)
      const [x,y,z]=gira(inv(T),menos(medio,w[3].p))
      const [ex,ey,ez]=gira(inv(T),e)
      const asc=n.includes('ascendente'),lateral=n.includes('lateral'),estoca=n.includes('punalada')
      const ataca=asc||lateral||estoca||/descendente|golpe|finta|rebote/.test(n)
      const impacto=n.endsWith('cargado')?.638:.502
      const avanza=tramoSuave(t,impacto-.242,impacto+.068)
      const recoge=tramoSuave(t,impacto+.066,1)
      const empuje=avanza*(1-recoge),carga=tramoSuave(t,0,impacto-.21)*(1-avanza)
      const lado=.084*Math.tanh(x/.162),alto=lim(y*.7,-.163,.188)
      const centroLocal=[lado,alto,lim(.337+.23*(z-.3),.32,.385)]
      let direccion=uni([signo*.28+.255*ex,.68+.31*ey,.44+.315*ez])
      if(ataca){
        const corte=n.endsWith('_2')?-1:1
        centroLocal[0]=.32*lado+(lateral?(corte<0&&signo>0?.034:.075)*corte*(empuje-carga):-.045*carga)
        centroLocal[1]=.32*alto+.048+(asc?-.18:lateral?.045:estoca?-.063:.139)*carga+(asc?.116:lateral?.004:estoca?-.034:-.122)*empuje
        centroLocal[2]=.314+.087*empuje+.019*Math.tanh(z/.35)
        direccion=uni([signo*.235+(lateral?corte*(corte<0&&signo>0?.19:.42)*(empuje-carga):.11*ex),.80+(asc?-1.31:lateral?-.32:estoca?-.54:.17)*carga+(asc?-.39:lateral?-.47:estoca?-.56:-.69)*empuje,.46+(.49*empuje)+(asc||estoca?.24:-.54)*carga])
      }
      const ejeReal=V(direccion),punto=mas(w[3].p,V(centroLocal))
      let centro=mas(punto,ejeReal,-abajo*.5)
      o.q.set(por(T,entre([0,1,0],direccion)),4*i)
      // Los dos puños comparten una barra rígida. Acercar el centro si
      // alguna muñeca agota el alcance. No separar las manos del mango.
      const soluciones=[]
      for(let paso=0;paso<5;paso++){
        let exceso=0
        for(const k of [0,1]){
          const l=23*k,agarre=k?presaCalle(d,mm,l):g,toma=k?mas(centro,ejeReal,abajo):centro
          const prueba=sentido=>({...buscaApoyo(d,w,l,toma,ejeReal.map(x=>x*sentido),agarre,prev[k]),sentido})
          let r=prueba(prev[k]?.sentido??1)
          if(!prev[k]){
            const otra=prueba(-1)
            if(otra.coste<r.coste)r=otra
          }
          soluciones[k]=r
          const v=menos(r.mano,w[11+l].p)
          const sobra=largo(v)-largo(d.huesos[12+l].t)-largo(d.huesos[13+l].t)+.006
          if(sobra>0&&paso<4){
            centro=mas(centro,uni(v),-sobra)
            exceso+=sobra
          }
        }
        if(exceso<.0002)break
      }
      soluciones.forEach((r,k)=>{
        const l=23*k
        prev[k]=r
        colocaBrazo(d,q,w,i,l,r.mano,r.giro,r.codo)
        cierraCalle(q,i,l,k?presaCalle(d,mm,l):g)
      })
      o.p.set(centro,3*i)
    }else{
      // Despejar el codo si pasa por el costado. La orientación del filo
      // acompaña la muñeca sin exigirle el giro entero del hombro.
      if(m.nombre.endsWith('_guardia_izquierda')){
        // Separar la parada del antebrazo armado dejándola algo más alta.
        const apoyo=mas(w[34].p,V([.117,-.027,.227]))
        brazoCalle(d,q,w,i,23,apoyo,w[36].q,mas(w[34].p,V([.122,-.231,.131])))
      }
      if(m.nombre==='cuchillo_calle_guardia_alta'){
        const libre=mas(w[34].p,V([.065,-.028,.29]))
        brazoCalle(d,q,w,i,23,libre,w[36].q,mas(w[34].p,V([.162,-.238,.08])))
      }
      const s=w[11].p,u=gira(inv(T),menos(h.p,w[3].p))
      const meta=h.p.slice(),alto=suave((u[1]+.35)/.2),cerca=suave((.28-u[2])/.22)
      const paso=suave((u[0]+.31)/.17)
      if(u[2]>-.1){
        const delta=V([-.092*cerca*paso,0,Math.max(0,.229-u[2])*paso*alto])
        meta.splice(0,3,...mas(meta,delta))
      }
      if(m.nombre==='cuchillo_calle_guardia_alta')meta.splice(0,3,...mas(s,V([-.048,.014,.345+.032*Math.sin(Math.PI*i/N)])))
      const polo=mas(s,V([-.165,-.257,.018]))
      const salida=inicio?1-tramoSuave(i,inicio,inicio+22):0
      const dir=uni(mas(e,menos(V([-.51,-.42,.84]),e),salida))
      const giro=por(entre(gira(por(h.q,g.q),[0,1,0]),dir),h.q)
      const guarda=m.nombre==='cuchillo_calle_guardia_alta'||m.nombre==='botella_rota_calle_amenazar'
      brazoCalle(d,q,w,i,0,mas(meta,V([-.083,0,.026]),salida),mezcla(h.q,giro,guarda?.34:.62+.38*salida),polo,guarda?39:74)
      const real=mundo(d,q,pelvis,i,14)[13]
      o.p.set(mas(real.p,gira(real.q,g.c)),i*3)
      o.q.set(por(entre(e,gira(por(real.q,g.q),[0,1,0])),a.q),i*4)
      cierraCalle(q,i,0,g,peso)
      if(peso<1)original.forEach((v,k)=>q[11+k].set(mezcla(v,lee(q,11+k,i),peso),4*i))
    }
  }
  for(const l of doble?[0,23]:[0])giroDeCodo(d,q,l,N)
  if(!doble)suaviza(d,m,q,pelvis,N,0,objetos)
  // Una misma pieza tiene dos pistas al cambiar de dueño. Acoplar
  // posición y giro desde el lado libre sin mover el puño resuelto.
  const libre=objetos.find(x=>x!==o&&x.nombre===f)
  if(libre){
    const borde=inicio>0?inicio:fin,b=fotograma(o,borde)
    const antes=fotograma(libre,borde+(inicio>0?-1:1))
    for(let i=0;i<N;i++)if(libre.ve[i]){
      const u=1-tramoSuave(Math.abs(i-borde),1,15),a=fotograma(libre,i)
      libre.p.set(mas(a.p,menos(b.p,antes.p),u),3*i)
      libre.q.set(mezcla(a.q,b.q,u),4*i)
    }
  }
}
// La pista de Biblioteca da la intención y el momento de la entrega.
// El origen de cada pieza queda referido a la palma ya resuelta.
function fuegoCalle(d,m,q,pelvis,N,objetos,f,portada=false){
  const n=m.nombre,o=objetos.find(x=>x.hueso===13)
  if(!o)return
  const g=presaCalle(d,0),P=palmas(d)[1],bolsa=f==='recortada_cintura'
  const funda=f==='cintura',cintura=!bolsa&&(funda||f.endsWith('_cintura'))
  const larga={fusil:[0,-.01,.22],subfusil:[0,-.01,.22],lanzagranadas:[0,-.01,.22],lanzacohetes:[0,-.018,.178],fusil_corto:[0,-.01,.22],subfusil_compacto:[0,-.01,.193],escopeta:[0,-.014,.295],ametralladora:[0,.111,.229],precision:[0,-.01,.22],recortada:[0,.037,.145]}[o.nombre]
  const fuera=objetos.find(x=>x!==o&&x.nombre===o.nombre)
  const cargadores=objetos.filter(x=>x.hueso===36&&x.nombre!==o.nombre&&x.nombre!=='bolsa_deporte'&&x.nombre!=='soporte')
  // La funda de lona oculta la pieza hasta que la toma la derecha.
  if(bolsa)fuera.ve.fill(0)
  if(f==='lanzacohetes'&&cargadores.length)objetos.find(x=>x.nombre==='soporte')?.ve.fill(0)
  // El reproductor mantiene la pista durante todo el gesto, incluso
  // mientras el objeto pertenece al cinturón. Respetar la entrega del bin.
  const tramo=m.objetos.find(x=>x.nombre===o.nombre&&x.hueso===13)
  const inicio=funda?tramo.primero:o.ve.indexOf(1),fin=funda?tramo.ultimo:o.ve.lastIndexOf(1),saca=inicio>0
  const largoTotal=largo(d.huesos[12].t)+largo(d.huesos[13].t)
  const desfase=funda&&d.fundaPropia?[0,.012,.007]:bolsa&&o.nombre==='recortada'||f==='recortada'?[0,-.008,-.051]:[0,-.035,.001]
  const rezago=n.includes('detras'),tumbado=!portada&&f==='precision'
  const saco=bolsa&&objetos.find(x=>x.nombre==='bolsa_deporte')
  let previo,entrega
  for(let i=0;i<N;i++){
    const w=mundo(d,q,pelvis,i,37),T=por(w[3].q,inv(d.r[3].q)),V=u=>gira(T,u)
    const a=fotograma(o,lim(i,inicio,fin)),frente=gira(a.q,[0,0,1])
    const t=i/(N-1),paso=saca?i-inicio:fin-i
    const baja=n.endsWith('_bajar')?tramoSuave(t,.09,.91):n.endsWith('_alzar')?1-tramoSuave(t,.09,.91):0
    const dir=uni([frente[0],lim(frente[1],-.24,.26),frente[2]])
    const recta=base(uni(cruz([0,1,0],dir)),uni(cruz(dir,cruz([0,1,0],dir))),dir)
    let r=por(mezcla(recta,a.q,tumbado?.9:.24),eje([1,0,0],.67*baja))
    if(!tumbado&&!cintura&&!bolsa){
      // La orientación guardada puede apuntar hacia el propio hombro.
      // Partir de la línea de clavículas y conservar el pequeño retroceso.
      const z=uni(cruz(menos(w[34].p,w[11].p),[0,1,0]))
      const vertical=base(cruz([0,1,0],z),[0,1,0],z)
      const cabeceo=lim(frente[1],-.18,.23)
      r=por(vertical,eje([1,0,0],(larga?.34:.59)*baja-.49*cabeceo))
    }
    const altura=f==='ametralladora'?-.261:larga?-.109:-.026
    const alcance=larga?(f==='escopeta'?.272:.274):largoTotal-.021
    let centro=mas(w[11].p,gira(r,[larga?.114:.143,altura,alcance-(larga?.015:.104)*baja]))
    if(portada){
      // La altura original del codo ya supera el hombro en Biblioteca.
      // Reconstruir desde la cintura escapular, conservando el paso.
      const bajo=/reposo|terciado$|andar|correr|patrullar/.test(n)?1:n.endsWith('_bajar')?tramoSuave(t,.08,.92):/alzar|a_apuntar/.test(n)?1-tramoSuave(t,.08,.92):0
      const lateral=n.includes('abierto'),pesada=f==='ametralladora'
      const tubo=f==='lanzacohetes'
      const alza=tubo?-.025:pesada?-.255:larga?-.112:-.042
      const z=uni(cruz(menos(w[34].p,w[11].p),[0,1,0]))
      const marco=base(cruz([0,1,0],z),[0,1,0],z)
      const ladeo=cargadores.length?(f==='escopeta'?.78:.25):larga?1.03*bajo:lateral?-.21:0
      const inclina=(larga?.24:.73)*bajo-.38*lim(frente[1],-.18,.23)*(1-bajo)
      r=por(por(marco,eje([0,1,0],ladeo)),eje([1,0,0],inclina))
      if(!larga&&n.includes('gangster'))r=por(r,eje([0,0,1],-.46))
      const x=tubo?-.023+.076*bajo:larga?.102-.048*bajo:lateral?.026:.133-.055*bajo
      const bajaVisor=f==='escopeta'&&/_(apuntar|disparar)$/.test(n)
      const y=alza-(bajaVisor?.039:0)-(tubo?.242:pesada?.046:larga?.154:.215)*bajo
      const zeta=bajaVisor?.238:larga?.27+.012*bajo:largoTotal-.042-.181*bajo
      centro=mas(w[11].p,gira(marco,[x,y,zeta]))
    }
    let guardada=null
    let polo=mas(w[11].p,V(f==='ametralladora'?[-.105,-.276,-.052]:[-.145,-.191,.185])),peso=1
    if(portada)polo=mas(w[11].p,V([-.112,-.311,.038]))
    if(tumbado)centro=mas(a.p,gira(r,desfase))
    if(cargadores.length){
      const acerca=tramoSuave(i,10,57)*(1-tramoSuave(i,cargadores.at(-1).ve.lastIndexOf(1)+7,N-3))
      centro=mas(centro,menos(mas(w[11].p,V(portada?[.102,-.163,.308]:[.177,-.108,larga?.309:.375])),centro),acerca)
    }
    if(bolsa){
      // La mano de apoyo alza el asa y retira la bolsa hacia su costado
      // sólo cuando la pieza ha salido. La cremallera queda transversal.
      const sube=tramoSuave(i,3,51),baja=tramoSuave(i,82,151)
      const z=uni(cruz(menos(w[34].p,w[11].p),[0,1,0]))
      const vertical=base(cruz([0,1,0],z),[0,1,0],z)
      const marco=por(vertical,eje([0,1,0],1.45-1.42*baja))
      const toma=mas(w[34].p,gira(vertical,[-.10+.283*baja,-.284+.113*sube-.224*baja,.329-.226*baja]))
      const asa=presaCalle(d,15,23)
      const apoyo=buscaApoyo(d,w,23,toma,gira(marco,[0,0,-1]),asa,previo)
      previo=apoyo
      brazoCalle(d,q,w,i,23,apoyo.mano,apoyo.giro,apoyo.codo)
      cierraCalle(q,i,23,asa)
      const iz=mundo(d,q,pelvis,i,37)[36]
      const ancla=mas(iz.p,gira(iz.q,asa.c))
      saco.p.set(ancla,3*i);saco.q.set(marco,4*i)
      const entrega=mas(ancla,gira(marco,[.01,-.169,-.116]))
      fuera.p.set(entrega,3*i);fuera.q.set(marco,4*i)
    }
    if(cintura||bolsa){
      const U=por(w[0].q,inv(d.r[0].q))
      const equipo=funda&&d.fundaPropia
      const abajo=equipo?por(w[0].q,equipo.q):por(U,eje([1,0,0],1.39))
      const reposo=equipo?mas(mas(w[0].p,gira(w[0].q,equipo.p)),gira(abajo,desfase)):mas(w[6].p,gira(U,funda?[-.124,.097,.022]:[-.057,.115,rezago?-.161:.167]))
      if(funda&&paso<0)guardada={p:menos(reposo,gira(abajo,desfase)),q:abajo}
      const salida=tramoSuave(paso,1,Math.min(46,(fin-inicio)*.83))
      const arco=Math.sin(Math.PI*salida)

      const baseMano=bolsa?mas(fotograma(fuera,i).p,gira(fotograma(fuera,i).q,desfase)):reposo
      const final=mas(w[11].p,V([.09,-.065,largoTotal+.006]))
      centro=mas(mas(baseMano,menos(final,baseMano),salida),V([rezago?-.24:-.127,bolsa?.19:.075,.075]),arco)
      r=mezcla(bolsa?fotograma(fuera,i).q:abajo,T,salida)
      polo=mas(w[11].p,V([-.176,-.229,-.17+.36*salida]))
      peso=tramoSuave(paso,-23,-1)
      if(funda&&d.fundaPropia)o.ve[i]=+(paso>=0)
      if(!bolsa&&fuera&&fuera.ve[i]){
        fuera.p.set(menos(reposo,gira(abajo,desfase)),3*i)
        fuera.q.set(abajo,4*i)
      }
    }
    if(d.salientePecho&&!bolsa&&!cintura&&!tumbado){
      const frente=V([0,0,1])
      const reserva=largoTotal-.018-largo(menos(centro,w[11].p))
      // En puntería, reservar alcance para la izquierda bajo el guardamanos.
      const limite=d.radioPecho&&larga?Math.min(.052,d.salientePecho):d.salientePecho
      centro=mas(centro,frente,lim(reserva,0,limite))
    }
    const giro=por(r,inv(g.q)),ancla=menos(centro,gira(giro,g.c))
    const inicial=[11,12,13].map(j=>lee(q,j,i))
    brazoCalle(d,q,w,i,0,ancla,giro,polo)
    if(peso<1)inicial.forEach((v,k)=>q[11+k].set(mezcla(v,lee(q,11+k,i),peso),4*i))
    cierraCalle(q,i,0,g,peso)
    for(let b=17;b<=19;b++)q[b].set(mezcla(lee(q,b,i),d.huesos[b].q,.51*peso),4*i)
    const h=mundo(d,q,pelvis,i,14)[13],real=mas(h.p,gira(h.q,g.c))
    const rot=por(h.q,g.q),p=menos(real,gira(rot,desfase))
    o.p.set(guardada?.p??p,3*i);o.q.set(guardada?.q??rot,4*i)
    if(bolsa)continue
    const lado=mas(w[34].p,V([.134,-.196,.177]))
    if(cintura){
      // La otra mano acompaña la cintura por fuera del equipo.
      const u=tramoSuave(paso,-45,-6)*(1-tramoSuave(paso,7,48))
      const meta=mas(w[29].p,V([.156,.067+.079*u,.056+.115*u]))
      const palma=orientaPalma(P,V([-1,0,0]),V([0,-1,.42]))
      brazoCalle(d,q,w,i,23,meta,palma,mas(w[34].p,V([.145,-.25,-.052])))
      continue
    }
    if(!larga&&!cargadores.length&&n.includes('gangster'))continue
    const pieza=cargadores.find(c=>i>=c.ve.indexOf(1)-29&&i<=c.ve.lastIndexOf(1)+25)
    if(larga){
      // El asidero delantero del tubo es vertical. Los guardamanos
      // normales siguen el eje longitudinal del modelo.
      const tubo=f==='lanzacohetes'
      const agarre=presaCalle(d,tubo?17:f==='ametralladora'?13:21,23)
      const e=gira(rot,tubo?[0,1,0]:[0,0,1]),centro=mas(p,gira(rot,larga))
      const apoyo=buscaApoyo(d,w,23,centro,f==='ametralladora'?e:e.map(x=>-x),agarre,previo,d.radioPecho&&!tubo)
      previo=apoyo
      brazoCalle(d,q,w,i,23,apoyo.mano,apoyo.giro,apoyo.codo)
      cierraCalle(q,i,23,agarre)
    }else{
      const apoyo=orientaPalma(P,gira(rot,[-1,0,0]),gira(rot,[0,.09,1]))
      const meta=mas(real,gira(rot,[.035,-.018,.002]))
      brazoCalle(d,q,w,i,23,menos(meta,gira(apoyo,P.c)),apoyo,lado)
      for(let j=40;j<=51;j++)q[j].set(por(d.huesos[j].q,eje([0,0,1],[.47,.82,.51][(j-40)%3])),4*i)
    }
    if(pieza){
      // Acompañar la entrega desde el cinturón hasta la posición de la
      // pieza en el modelo, manteniendo el cierre hasta soltarla.
      const entra=pieza.ve.indexOf(1),sale=pieza.ve.lastIndexOf(1)
      if(f==='ametralladora'){
        // La caja de 103 × 124 × 96 mm no cabe en la presa cilíndrica.
        // Sostener la base con la palma sin envolver la esquina metálica.
        sostieneCaja(d,q,pelvis,i,w,P,p,rot,pieza,entra,sale)
        continue
      }
      const u=tramoSuave(i,entra-29,entra)*(1-tramoSuave(i,sale,sale+25))
      const llega=tramoSuave(i,entra+3,sale-3)
      const doble=f==='recortada',cartucho=f==='escopeta'
      // Coordenadas locales de los alojamientos de los GLB del visor.
      // El cargador y el punto que sujeta la mano tienen orígenes distintos.
      const tubo=f==='lanzacohetes'
      const especial=doble||cartucho||tubo||f==='revolver'
      const destino=tubo?[0,.082,.235]:doble?[0,.081,.080]:cartucho?[0,-.004,.151]:f==='revolver'?[.056,.019,.085]:[.012,-.114,-.011]
      const asiento=tubo?[0,0,-.027]:doble?[0,0,-.013]:cartucho?[0,0,-.015]:f==='revolver'?[0,0,-.026]:[0,0,0]
      const insercion=tramoSuave(i,sale-16,sale-2)
      const previa=tubo?[.042,-.118,-.048]:doble?[0,.044,-.074]:cartucho?[0,-.063,-.075]:[.025,.003,-.077]
      const final=especial?mas(destino,previa,1-insercion):destino
      const a=mas(w[29].p,V(tubo?[.098,.124,.248]:[.105,.075,.219]))
      const b=mas(p,gira(rot,especial?mas(final,asiento):destino))
      const avance=especial?tramoSuave(i,entra+2,sale-16):llega
      const toma=mas(mas(a,menos(b,a),avance),V([.074,-.028,.051]),Math.sin(Math.PI*avance))
      const asa=presaCalle(d,cartucho?10:tubo?36:18,23)
      const vertical=gira(rot,doble?[0,-.49688,.86782]:especial?[0,0,1]:[0,1,0])
      const palma=orientaPalma(P,gira(rot,[-1,0,0]),gira(rot,[0,.15,1]))
      // El eje del cilindro admite ambos sentidos. Elegir el más
      // cercano a la palma evita una media vuelta de la muñeca izquierda.
      const ejePalma=gira(por(palma,asa.q),[0,1,0])
      const mano=por(entre(ejePalma,pto(ejePalma,vertical)<0?vertical.map(t=>-t):vertical),palma)
      const apoyo=Array.from({length:18},(_,k)=>lee(q,34+k,i))
      if(especial){
        // El cartucho entra longitudinalmente. Resolver el giro alrededor
        // de su eje junto con el codo evita doblar la muñeca hacia atrás.
        const busca=signo=>({...buscaApoyo(d,w,23,toma,vertical.map(v=>v*signo),asa,entrega),signo})
        let mejor=busca(entrega?.signo??1)
        if(!entrega){
          const opuesto=busca(-1)
          if(tubo?gira(opuesto.giro,P.n)[1]>gira(mejor.giro,P.n)[1]:opuesto.coste<mejor.coste)mejor=opuesto
        }
        entrega=mejor
        brazoCalle(d,q,w,i,23,mejor.mano,mejor.giro,mejor.codo)
      }else brazoCalle(d,q,w,i,23,menos(toma,gira(mano,asa.c)),mano,mas(w[34].p,V([.146,-.272,-.14+.26*llega])))
      cierraCalle(q,i,23,asa)
      if(especial&&i>sale){
        const abre=.48*(1-tramoSuave(i,sale,sale+13))
        for(let j=37;j<=51;j++)q[j].set(mezcla(lee(q,j,i),d.huesos[j].q,abre),4*i)
      }
      apoyo.forEach((v,k)=>q[34+k].set(mezcla(v,lee(q,34+k,i),u),4*i))
      if(pieza.ve[i]){
        const iz=mundo(d,q,pelvis,i,37)[36]
        const pos=mas(iz.p,gira(iz.q,asa.c))
        const centro=pieza.nombre.startsWith('cargador_pistola')?[0,.025,0]:[0,0,0]
        pieza.p.set(menos(pos,gira(rot,centro)),3*i)
        pieza.q.set(rot,4*i)
        if(especial){
          // Primero acompaña la palma. Al soltar, encajar la pieza en el
          // mismo marco que ocupa su copia fija en el fotograma siguiente.
          const suelta=tramoSuave(i,sale-10,sale)
          const desde=menos(pos,gira(rot,asiento))
          const hasta=mas(p,gira(rot,final))
          pieza.p.set(mas(desde,menos(hasta,desde),suelta),i*3)
          if(doble)pieza.q.set(por(rot,eje([1,0,0],.52)),4*i)
          for(let j=37;j<=51;j++)q[j].set(mezcla(lee(q,j,i),d.huesos[j].q,.48*suelta),4*i)
        }
      }
    }
  }
  for(const l of [0,23]){
    giroDeCodo(d,q,l,N)
    suaviza(d,m,q,pelvis,N,l,objetos)
    if(cargadores.length||rezago&&tieneVuelco(q,l,N))suaviza(d,m,q,pelvis,N,l,objetos,true)
  }
  if(cargadores.length)for(const pieza of objetos.filter(c=>c.hueso===0)){
    const j=pieza.ve.indexOf(1),a=fotograma(o,j),origen=fotograma(pieza,j)
    const hueco=f==='lanzacohetes'?[0,0,0]:f==='ametralladora'?[.077,-.056,.119]:f==='recortada'?[0,.092,.072]:f==='revolver'?[.056,.019,.085]:f==='escopeta'?[0,.004,.255]:[0,-.076,.007]
    const centro=mas(a.p,gira(a.q,hueco))
    for(let i=j;i<N;i++){
      const peso=1-tramoSuave(i,j,j+28)
      const punto=mas(fotograma(pieza,i).p,menos(centro,origen.p),peso)
      // Las pistas secundarias pueden quedar suspendidas al agotarse.
      const t=(i-j)/60
      punto[1]=Math.min(punto[1],Math.max(.052,centro[1]+.65*t-4.905*t*t))
      pieza.p.set(punto,3*i)
    }
  }
}

export function finaliza(d,m,q,pelvis,N,objetos){
  if(['pedir_calma','pedir_la_documentacion','indicar_el_camino','hablar','hablar_alterado','hablar_relajado','esperar','comentar'].includes(m.nombre)){
    despeja(d,m,q,pelvis,N)
    for(const j of [11,12,13,34,35,36]){
      // Filtro simétrico a ambos lados de los cambios de apoyo.
      for(const paso of [1,2,3,4]){
        const copia=q[j].slice()
        const muestra=i=>copia.slice(4*i,4*i+4)
        for(let i=paso;i<N-paso;i++)q[j].set(mezcla(muestra(i),mezcla(muestra(i-paso),muestra(i+paso),.5),.44),4*i)
      }
    }
  }
  destino(d,m,q,pelvis,N)
  alrededorCabeza(d,m,q,pelvis,N)
  if(m.nombre==='sentado_respaldo'&&objetos[0]?.nombre==='banco')asiento(d,q,pelvis,N,objetos[0])
  if(m.nombre==='directo_derecho'){
    const L=largo(d.huesos[12].t)+largo(d.huesos[13].t)
    const alcance=Array.from({length:N},(_,i)=>{
      const w=mundo(d,q,pelvis,i,14)
      return largo(menos(w[13].p,w[11].p))
    })
    // En la pista corta la mano no llega a salir de la guardia.
    if(Math.max(...alcance)<.78*L)for(let i=0;i<N;i++){
      const t=i/60,e=suave((t-.58)/.22)*suave((.995-t)/.195)
      if(!e)continue
      const w=mundo(d,q,pelvis,i,14),S=w[11].p
      const giro=orientaPalma(palmas(d)[0],[0,-1,.18],[.16,.18,1])
      colocaBrazo(d,q,w,i,0,mas(S,uni([.16,.18,1]),.986*L),giro,mas(S,[-.12,-.14,.24]))
      for(let j=11;j<=13;j++)q[j].set(mezcla(por(inv(w[j-1].q),w[j].q),lee(q,j,i),e),4*i)
    }
  }
  umbralVehiculo(d,m,q,pelvis,N)
  if(m.nombre==='agacharse'){
    for(let i=0;i<N;i++)for(const j of [8,31])frena(q,j,i,d.huesos[j].q,50)
    corrigeSuela(d,q,pelvis,N)
  }
  // En el paso por el costado el codo sigue flexionado aun con poca apertura.
  function ajustaGiro(l){
    for(let i=0;i<N;i++){
      const w=mundo(d,q,pelvis,i,37),g=giroHombro(d,w,l)
      const exceso=g.fuera-lim(g.fuera,-93,43+45*lim(g.a[0]*g.s/.8))
      const peso=suave((g.flex-24)/16)*(1-suave((g.a[1]-.1)/.2))
      if(exceso&&peso>0&&Math.abs(g.fuera)<165){
        const e=uni(menos(w[12+l].p,w[11+l].p))
        q[11+l].set(por(inv(w[10+l].q),por(eje(e,g.s*exceso*peso/R),w[11+l].q)),4*i)
      }
    }
  }
  for(let i=0;i<N;i++){
    const base=por(inv(lee(q,4,i)),por(inv(d.r[3].q),d.r[5].q))
    frena(q,5,i,base,80)
  }
  for(const l of [0,23]){
    const libre=!ocupada(m,13+l)&&!m.objetos.length&&!/aplaud|palmas|cruza/.test(m.nombre)
    for(let i=0;i<N;i++){
      pierna(d,q,i,l)
      if(m.nombre!=='agacharse')tobillo(d,q,pelvis,i,l)
      if(libre){
        reparte(d,q,i,l)
        frena(q,13+l,i,d.huesos[13+l].q,80)
      }
    }
    if(['directo_derecho','sobresaltarse','gancho_ascendente','dormir_tumbado','cubrirse_de_una_explosion'].includes(m.nombre))for(let i=0;i<N;i++){
      const c=12+l,w=mundo(d,q,pelvis,i,c+2),g=giroHombro(d,w,l)
      if(g.flex<=146)continue
      const u=uni(menos(w[c].p,w[c-1].p)),v=uni(menos(w[c+1].p,w[c].p))
      const exceso=g.flex-146-4*Math.tanh((g.flex-146)/4)
      const giro=eje(uni(cruz(v,u)),exceso/R)
      q[c].set(por(inv(w[c-1].q),por(giro,w[c].q)),4*i)
    }
    continuidad(d,q,N,l,pelvis)
    if(libre)for(let i=0;i<N;i++)frena(q,13+l,i,d.huesos[13+l].q,80)
    if(m.objetos.length&&!m.objetos.some(o=>FORMA[o.nombre])&&m.nombre!=="saltar_la_valla")
      for(let i=0;i<N;i++)ajustaAlcance(d,q,pelvis,i,l)
    suaviza(d,m,q,pelvis,N,l,objetos)
    suaviza(d,m,q,pelvis,N,l,objetos,true)
    if(['pedir_calma','pedir_la_documentacion','indicar_el_camino','hablar','hablar_alterado','hablar_relajado','esperar','comentar'].includes(m.nombre))ajustaGiro(l)
    if(charlaConApoyo(m.nombre)){
      for(const j of [11+l,12+l,13+l])for(let t=0;t<(m.nombre==='hablar_relajado'?12:6);t++){
        const pista=q[j].slice()
        for(let i=1;i<N-1;i++){
          const a=pista.slice(4*i-4,4*i),b=lee(q,j,i),c=lee(q,j,i+1)
          q[j].set(mezcla(mezcla(b,a,.55),mezcla(b,c,.55),.5),4*i)
        }
      }
      ajustaGiro(l)
    }
    // La mano de apoyo no debe absorber media vuelta del antebrazo.
    const h=13+l
    if(objetos.length&&!objetos.some(o=>o.hueso===h||FORMA[o.nombre])&&m.nombre!=='saltar_la_valla'){
      const base=d.huesos[h].q
      if(Array.from({length:N},(_,i)=>Math.abs(por(lee(q,h,i),inv(base))[3])).some(v=>v<Math.cos(40/R))){
        for(let i=0;i<N;i++)frena(q,h,i,base,80)
        for(let paso=0;paso<10;paso++)for(let i=1;i<N-1;i++){
          const a=lee(q,h,i-1),b=lee(q,h,i),c=lee(q,h,i+1)
          if(Math.abs(por(inv(a),b)[3])<.97||Math.abs(por(inv(b),c)[3])<.97)
            q[h].set(mezcla(mezcla(b,a,.45),mezcla(b,c,.45),.5),4*i)
        }
      }
    }
  }
  if(m.nombre==='tirar_arma'&&objetos[0]?.nombre==='arma')entrega(d,q,pelvis,N,objetos[0])
  corrigeEscena(d,m,q,pelvis,N,objetos)
  herramienta(d,m,q,pelvis,N,objetos)
  vehiculo(d,m,q,pelvis,N,objetos)
  if(m.nombre==='meter_cartas_en_el_buzon')carta(d,q,pelvis,N,objetos)
  if(/^(pistola|revolver)_ensenar_el_arma$/.test(m.nombre))muestraCintura(d,q,pelvis,N,objetos[0])
  if(m.nombre==='puno_americano_calle_poner'){
    // El primer tramo de Biblioteca tenía la pieza colgando del antebrazo.
    // Hasta la entrega, cerrar la izquierda sobre el travesaño.
    const izquierda=objetos.find(o=>o.hueso===36),derecha=objetos.find(o=>o.hueso===13)
    const cambio=derecha.ve.indexOf(1),presa=presaCalle(d,10,23)
    const destino=fotograma(derecha,cambio)
    for(let i=0;i<Math.min(N,cambio+20);i++){
      const w=mundo(d,q,pelvis,i,37),h=w[36],r=por(h.q,presa.q)
      const centro=mas(h.p,gira(h.q,presa.c))
      const u=tramoSuave(i,cambio-22,cambio)*(1-tramoSuave(i,cambio,cambio+19))
      // Entrega por el canto libre, con la izquierda acompañando la pieza.
      const borde=mas(destino.p,[.032,.008,0])
      if(u>0)alcanza(d,q,w,i,23,mas(h.p,menos(borde,centro),u),h.q)
      if(i<cambio){
        izquierda.q.set(mezcla(r,destino.q,u),4*i)
        izquierda.p.set(mas(centro,menos(destino.p,centro),u),3*i)
        cierraCalle(q,i,23,presa,1-u)
      }
    }
  }
  if(m.nombre==='avanzar_tendido_con_fusil')for(const l of [0,23]){
    for(let i=0;i<N;i++)frena(q,13+l,i,d.huesos[13+l].q,73)
    giroDeCodo(d,q,l,N)
    suaviza(d,m,q,pelvis,N,l,objetos)
    suaviza(d,m,q,pelvis,N,l,objetos,true)
  }
  if(/^dos_pistolas_calle_(alzar|apuntar|disparar|bajar)$/.test(m.nombre))dosPistolas(d,m,q,pelvis,N,objetos)
  if(porte.has(m.nombre))fuegoCalle(d,m,q,pelvis,N,objetos,objetos.find(o=>o.hueso===13)?.nombre,true)
  else if(familias.has(m.nombre))ajustaFamilia(d,m,q,pelvis,N,objetos,familias.get(m.nombre))
  // El mango de la linterna de Biblioteca mide 32 mm y su eje local es Y.
  if(m.nombre==='usar_la_linterna'&&objetos[0]?.nombre==='linterna'){
    const o=objetos[0],g=sujeta(d,'linterna')
    let sentido=1
    for(let i=0;i<N;i++){
      const w=mundo(d,q,pelvis,i,14),h=w[13],e=gira(por(h.q,g.q),[0,1,0])
      const luz=gira(o.q.slice(i*4,i*4+4),[0,1,0])
      if(!i)sentido=pto(e,luz)<0?-1:1
      const rot=por(entre(e,luz.map(x=>sentido*x)),h.q)
      q[13].set(por(inv(w[12].q),rot),4*i)
      frena(q,13,i,d.huesos[13].q,75)
      const mano=por(w[12].q,lee(q,13,i))
      g.dedos.forEach((v,k)=>q[14+k].set(v,4*i))
      o.p.set(mas(h.p,gira(mano,g.c)),3*i)
      o.q.set(por(por(mano,g.q),eje([1,0,0],sentido===1?0:Math.PI)),4*i)
    }
  }
}

// Al entrar y salir de un vehículo, el asiento manda sobre la pelvis
// hasta que el pie vuelve a pisar. Levantar la pelvis solo si la suela
// se hunde, anticipando y soltando el apoyo en cuatro fotogramas.
function umbralVehiculo(d,m,q,pelvis,N){
  if(!/^(entrar_en_|salir_del_|subir_a_la_|bajar_de_la_)/.test(m.nombre)||m.objetos.length)return
  corrigeSuela(d,q,pelvis,N)
}
function corrigeSuela(d,q,pelvis,N){
  const falta=new Float32Array(N)
  for(let i=0;i<N;i++){
    const w=mundo(d,q,pelvis,i,33)
    for(const j of [8,9,31,32])for(const p of d.suela[j]??[]){
      const y=w[j].p[1]+gira(w[j].q,p)[1]
      falta[i]=Math.max(falta[i],-y)
    }
  }
  for(let i=0;i<N;i++){
    let sube=0
    for(let k=Math.max(0,i-4);k<=Math.min(N-1,i+4);k++)
      sube=Math.max(sube,falta[k]*suave(1-Math.abs(i-k)/5))
    pelvis[i*3+1]+=sube
  }
}

// Dos armas independientes. Los cañones siguen el horizonte del torso.
// Conservar el desfase del retroceso de cada mano.
function dosPistolas(d,m,q,pelvis,N,objetos){
  for(let i=0;i<N;i++){
    const w=mundo(d,q,pelvis,i,37),z=uni(cruz(menos(w[34].p,w[11].p),[0,1,0]))
    const T=base(cruz([0,1,0],z),[0,1,0],z),V=u=>gira(T,u)
    for(const o of objetos){
      const h=o.hueso,l=h-13,s=l?1:-1,g=presaCalle(d,0,l)
      const t=i/(N-1),u=tramoSuave(t,.06+(l?.06:0),.94)
      const bajo=m.nombre.endsWith('alzar')?1-u:m.nombre.endsWith('bajar')?u:0
      const golpe=m.nombre.endsWith('disparar')?Math.max(0,Math.sin((t*4+(l?.5:0))*Math.PI*2))**8:0
      const L=largo(d.huesos[h-1].t)+largo(d.huesos[h].t)
      const centro=mas(w[h-2].p,V([-s*.049,-.047-.245*bajo-.025*(l?1:0),L-.031-.167*bajo-.045*golpe]))
      const rot=por(T,eje([1,0,0],.67*bajo-.14*golpe))
      const presa=l?por(g.q,eje([0,0,1],Math.PI)):g.q
      const mano=por(rot,inv(presa))
      brazoCalle(d,q,w,i,l,menos(centro,gira(mano,g.c)),mano,mas(w[h-2].p,V([s*.096,-.25,.079])))
      cierraCalle(q,i,l,g)
      for(let j=h+4;j<=h+6;j++)q[j].set(mezcla(lee(q,j,i),d.huesos[j].q,.55),4*i)
      const real=mundo(d,q,pelvis,i,h+1)[h],r=por(real.q,presa)
      o.q.set(r,4*i)
      o.p.set(mas(mas(real.p,gira(real.q,g.c)),gira(r,[0,.035,0])),3*i)
    }
  }
}

// Las coordenadas de la escena son fijas durante la entrada. El asiento
// se calibra en el extremo sentado del clip, nunca en el paso de subida.
const coches=new Set(['entrar_en_el_coche','salir_del_coche','conducir','direccion','gritar_por_la_ventanilla','llevar_el_brazo_fuera','ir_de_pasajero','manos_arriba_en_el_coche','bailar_sentado'])
const motos=new Set(['subir_a_la_moto','bajar_de_la_moto','llevar_la_moto'])
function vehiculo(d,m,q,pelvis,N,objetos){
  const n=m.nombre,moto=motos.has(n)
  if(!moto&&!coches.has(n))return
  const entra=/^(entrar|subir)/.test(n),sale=/^(salir|bajar)/.test(n)
  // El clip de referencia doblaba las rodillas por encima del volante en
  // piernas largas. El muslo fija la altura y la tibia alcanza el pedal.
  if(!moto)for(let i=0;i<N;i++){
    const t=i/(N-1),peso=entra?tramoSuave(t,.64,.92):sale?1-tramoSuave(t,.07,.37):1
    if(!peso)continue
    const pose=mundo(d,q,pelvis,i,33)
    for(const l of [0,23]){
      const j=6+l,s=l?1:-1
      const muslo=uni([.105*s,.112,1])
      const estira=lim((pose[j].p[1]+.112*largo(d.huesos[j+1].t)-.135)/largo(d.huesos[j+2].t),.56,.94)
      const pierna=uni([-.052*s,-estira,Math.sqrt(1-estira*estira)])
      const orienta=(k,v)=>por(entre(uni(menos(pose[k+1].p,pose[k].p)),v),pose[k].q)
      const A=orienta(j,muslo),B=orienta(j+1,pierna),pie=por(eje([1,0,0],-.16),d.r[j+2].q)
      const metas=[por(inv(pose[d.huesos[j].padre].q),A),por(inv(A),B),por(inv(B),pie)]
      metas.forEach((v,k)=>q[j+k].set(mezcla(lee(q,j+k,i),v,peso),4*i))
    }
  }
  const ref=entra?N-1:0,w=mundo(d,q,pelvis,ref,37),origen=w[0].p
  const muslo=largo(d.huesos[7].t)
  const altura=(w[6].p[1]+w[29].p[1])*.5-.205*muslo
  const volante=n==='direccion'?objetos.find(o=>o.nombre==='volante'):null
  function pieza(nombre,centro,rot=[0,0,0,1]){
    const o={nombre,p:new Float32Array(3*N),q:new Float32Array(4*N),ve:new Uint8Array(N).fill(1)}
    for(let i=0;i<N;i++){o.p.set(centro,3*i);o.q.set(rot,4*i)}
    objetos.push(o)
    return o
  }
  pieza(moto?'sillin':'butaca',[origen[0],altura,origen[2]])
  const alto=largo(menos(w[11].p,origen)),pasajero=n==='ir_de_pasajero'
  const mando=pasajero?null:volante??pieza(moto?'manillar':'volante',
    mas(origen,[0,(moto?.38:.73)*alto,moto?.465:.407]),eje([1,0,0],moto?0:.28))
  if(n==='gritar_por_la_ventanilla'||n==='llevar_el_brazo_fuera')
    pieza('ventanilla',mas(origen,[.37,.78*alto,.15]))
  const piernas=[0,23]
  for(const l of piernas){
    // Usar el punto bajo de la suela ya deformada. Los apoyos se quedan
    // en el vehículo al soltar el pie, incluso al bajarse.
    const planta=(pose)=>{
      let bajo=null
      for(const h of [8+l,9+l])for(const v of d.suela[h]??[]){
        const p=mas(pose[h].p,gira(pose[h].q,v))
        if(!bajo||p[1]<bajo[1])bajo=p
      }
      return bajo??mas(pose[8+l].p,[0,-.08,0])
    }
    const pedal=pieza(moto?'estribera':'pedal',planta(w))
    if(!entra&&!sale)for(let i=0;i<N;i++)pedal.p.set(planta(mundo(d,q,pelvis,i,33)),3*i)
  }
  if(!mando||volante||n==='manos_arriba_en_el_coche')return
  const anterior=[null,null]
  for(let i=0;i<N;i++){
    const pose=mundo(d,q,pelvis,i,37),t=i/(N-1),u=sale?1-t:t
    const a=entra||sale?tramoSuave(u,moto?.53:.69,.91):1
    if(!a)continue
    if(n==='conducir')mando.q.set(por(eje([1,0,0],.28),eje([0,0,1],.13*Math.sin(2*Math.PI*t))),4*i)
    const f=fotograma(mando,i)
    for(const [k,l] of piernas.entries()){
      if(l&&(n==='gritar_por_la_ventanilla'||n==='llevar_el_brazo_fuera'))continue
      const centro=mas(f.p,gira(f.q,[(k?1:-1)*(moto?.268:.17),0,0]))
      const ejeMango=gira(f.q,moto?[1,0,0]:[0,1,0])
      const g=presaCalle(d,16,l)
      const toma=signo=>({...buscaApoyo(d,pose,l,centro,ejeMango.map(x=>signo*x),g,anterior[k]),signo})
      let r=toma(anterior[k]?.signo??1)
      if(!anterior[k]){const otro=toma(-1);if(otro.coste<r.coste)r=otro}
      anterior[k]=r
      const h=pose[13+l],codo=pose[12+l]
      const mezclaP=(p,v)=>mas(p,menos(v,p),a)
      colocaBrazo(d,q,pose,i,l,mezclaP(h.p,r.mano),mezcla(h.q,r.giro,a),mezclaP(codo.p,r.codo))
      for(let j=11+l;j<=13+l;j++){
        const inicio=por(inv(pose[d.huesos[j].padre].q),pose[j].q)
        q[j].set(mezcla(inicio,lee(q,j,i),suave(a*3)),4*i)
      }
      cierraCalle(q,i,l,g,a)
    }
  }
  if(entra||sale)for(const l of piernas){
    if(tieneVuelco(q,l,N))suaviza(d,m,q,pelvis,N,l,objetos,true)
  }
}

function muestraCintura(d,q,pelvis,N,o){
  const g=presaCalle(d,0)
  for(let i=0;i<N;i++){
    const w=mundo(d,q,pelvis,i,37),T=por(w[0].q,inv(d.r[0].q)),V=u=>gira(T,u)
    const t=i/(N-1),u=tramoSuave(t,.1,.4)*(1-tramoSuave(t,.65,.95))
    const r=por(T,por(eje([0,1,0],-.16),eje([1,0,0],1.11-.62*u)))
    const centro=mas(w[0].p,V([-.101-.035*u,.096+.116*u,.19+.113*u]))
    const giro=por(r,inv(g.q))
    brazoCalle(d,q,w,i,0,menos(centro,gira(giro,g.c)),giro,mas(w[11].p,V([-.203,-.276,-.06])))
    cierraCalle(q,i,0,g)
    const h=mundo(d,q,pelvis,i,14)[13],real=por(h.q,g.q)
    o.p.set(mas(mas(h.p,gira(h.q,g.c)),gira(real,[0,.035,0])),3*i)
    o.q.set(real,4*i)
  }
}
function carta(d,q,pelvis,N,objetos){
  const carta=objetos.find(o=>o.nombre==='cartas'),P=palmas(d)[0]
  carta.enMano=true
  for(let i=0;i<N;i++){
    const w=mundo(d,q,pelvis,i,37),t=i/(N-1)
    const u=tramoSuave(t,.1,.66),suelta=tramoSuave(t,.66,.73),retira=tramoSuave(t,.71,.97)
    const inicio=mas(w[11].p,[-.019,-.263,.29])
    const centro=mas(mas(inicio,menos([-.157,1.272,.456],inicio),u),[-.117,-.208,-.201],retira)
    const giro=orientaPalma(P,[.12,1,0],[0,0,1])
    brazoCalle(d,q,w,i,0,menos(centro,gira(giro,P.c)),giro,mas(w[11].p,[-.152,-.291,.07]))
    const h=mundo(d,q,pelvis,i,14)[13],base=mas(h.p,gira(h.q,P.c))
    carta.p.set(mas(base,[.053,.022,.04+.076*suelta]),3*i)
    carta.q.set([0,0,0,1],4*i)
    carta.ve[i]=+(t<.716)
    for(let j=14;j<=28;j++)q[j].set(por(d.huesos[j].q,eje([0,0,1],j<17?.25:.058)),4*i)
  }
}

// La torsión extrema sólo aparece en algunos hombros al pasar por detrás.
function tieneVuelco(q,l,N){
  for(let i=1;i<N;i++)for(let j=11+l;j<=13+l;j++)
    if(Math.abs(por(inv(lee(q,j,i-1)),lee(q,j,i))[3])<.36)return true
  return false
}

function sostieneCaja(d,q,pelvis,i,w,P,p,rot,pieza,entra,sale){
  const u=tramoSuave(i,entra-29,entra)*(1-tramoSuave(i,sale+10,sale+25))
  const avance=tramoSuave(i,entra+2,sale-18),encaja=tramoSuave(i,sale-18,sale)
  const inicio=mas(w[29].p,gira(rot,[.034,.254,.245]))
  const hasta=mas(p,gira(rot,[.077+.094*(1-encaja),-.056-.074*(1-encaja),.119-.032*(1-encaja)]))
  const caja=mas(mas(inicio,menos(hasta,inicio),avance),gira(rot,[.05,.014,-.023]),Math.sin(Math.PI*avance))
  const deja=tramoSuave(i,sale,sale+15)
  const mano=orientaPalma(P,gira(rot,[-.095,1,.138]),gira(rot,[-.26,0,1]))
  const brazo=Array.from({length:18},(_,k)=>lee(q,34+k,i))
  const polo=mas(w[34].p,gira(rot,[.131,-.295,.063]))
  const meta=menos(mas(caja,gira(rot,[.021+.18*deja,-.05-.036*deja,.005])),gira(mano,P.c))
  colocaBrazo(d,q,w,i,23,meta,mano,polo)
  for(let j=37;j<=51;j++)q[j].set(por(d.huesos[j].q,eje([0,0,1],j<40?.09:(j-40)%3===0?(j===49?-.52:-.28):.14)),4*i)
  // Abrir el pulgar por el costado exterior, en el marco de la caja.
  const lateral=gira(inv(mano),gira(rot,[0,0,1]))
  q[37].set(por(eje(lateral,-.66),lee(q,37,i)),4*i)
  brazo.forEach((v,k)=>q[34+k].set(mezcla(v,lee(q,34+k,i),u),4*i))
  if(i>sale){
    // Rodear el lateral de la caja antes de recuperar el asa superior.
    const destino=mas(p,gira(rot,[.246,-.011+.17*deja,.175]))
    const pose=mundo(d,q,pelvis,i,37),h=pose[36]
    const arco=tramoSuave(i,sale,sale+9)*(1-tramoSuave(i,sale+17,sale+25))
    colocaBrazo(d,q,pose,i,23,mas(h.p,menos(destino,h.p),arco),h.q,pose[35].p)
  }
  if(i<entra)return
  // Cota superior de la piel dentro de la huella de la base. Ajustar la
  // muñeca antes de soltar. Tras la entrega el anclaje es el del arma.
  const real=i<=sale?caja:mas(p,gira(rot,[.077,-.056,.119]))
  const pose=mundo(d,q,pelvis,i,52)
  let alto=-Infinity
  for(let j=36;j<=51;j++)for(const fila of d.pielRadio[j]??[]){
    let v=[0,0,0]
    for(const [b,peso,r] of fila)v=mas(v,mas(pose[b].p,gira(pose[b].q,r)),peso)
    const [x,y,z]=gira(inv(rot),menos(v,real))
    if(x>-.05&&x<.059&&z>-.058&&z<.044)alto=Math.max(alto,y)
  }
  if(Number.isFinite(alto)&&i<=sale+7){
    const h=pose[36],ajuste=i<=sale?alto+.0292:Math.max(0,alto+.0292)
    colocaBrazo(d,q,pose,i,23,mas(h.p,gira(rot,[0,-ajuste,0])),h.q,pose[35].p)
  }
  if(i<=sale){
    const h=mundo(d,q,pelvis,i,37)[36]
    const sube=Math.max(0,alto+.0292+pto(menos(h.p,pose[36].p),gira(rot,[0,1,0])))
    pieza.p.set(mas(real,gira(rot,[0,sube,0])),3*i);pieza.q.set(rot,4*i)
  }
}
