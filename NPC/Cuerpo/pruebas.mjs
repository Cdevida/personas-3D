// Cada escena se mide a 60 ips, desde el primer fotograma y con los dedos incluidos.
import {referencia,seguimiento} from './tirones.mjs';
import {carga,reparto} from './datos.mjs';
import {puntoEn} from './malla.mjs';
import {Cuerpo,DE_MANO,LIMITES} from './cuerpo.mjs';
import {mas,por,cruz,qrota,menos,norma,punto,qlog,qpor,qinv,largo,vuelta} from './mates.mjs';

const G=180/Math.PI, dt=1/60;
const filtro=process.argv.slice(2).find(a=>!a.startsWith('--'));
const quienes=reparto.filter(n=>!filtro||n.includes(filtro));
if(!quienes.length) throw Error('Persona desconocida');
let mal=0;
const recta=(z,modo='andar',estilo='normal')=>({modo,estilo,ruta:[{x:0,z}]});
const quieto={modo:'quieto'};
const asiento={x:0,z:1.2,yaw:Math.PI,altura:.46};
const gesto=nombre=>({modo:'quieto',gesto:{nombre,id:1}});
const escenas={
  'andar y pararse':()=>recta(9),
  esquina:()=>({modo:'andar',ruta:[{x:0,z:4},{x:4,z:4},{x:4,z:0}]}),
  correr:()=>recta(22,'correr'),
  trotar:()=>recta(14,'trotar'),
  'media vuelta parado':()=>({...quieto,yaw:2.9}),
  prisa:()=>recta(12,'andar','prisa'),
  aplomo:()=>recta(9,'andar','aplomo'),
  'mirar y hablar':()=>({...gesto('hablar'),mirar:{x:2,y:1.6,z:1},habla:{texto:'Ahora vamos contigo. ¿Qué ha pasado?',id:1,segundos:4}}),
  'sentarse y levantarse':t=>t<7?{modo:'sentado',asiento}:quieto,
  'alto y radio':t=>t<4?gesto('alto'):{modo:'quieto',gesto:{nombre:'radio',id:2}},
  'arrancar y frenar':t=>t<1||t>=4&&t<5?quieto:recta(7),
  'media vuelta andando':t=>t<3?recta(8):recta(-1),
  'cambiar de estilo':t=>recta(9,'andar',t<2?'aplomo':t<5?'prisa':'paseo'),
  'parada en seco':t=>t<3?recta(24,'correr'):quieto,
  beber:()=>gesto('beber'),
  móvil:()=>gesto('escribir_en_el_movil'),
  libreta:()=>gesto('tomar_nota'),
  'saludar andando':()=>({...recta(9),gesto:{nombre:'saludar',id:1}}),
  dolorido:()=>recta(6,'andar','herido'),
};
// Posición de los accesorios según sus anclajes y dimensiones en el visor.
function distanciaUso(c,n){
  const o=c.objetos;
  const separacion=(r,p,v)=>r&&v?largo(menos(puntoEn(r,p),v)):Infinity;
  switch(n){
    case 'radio':return separacion(o.radio,[0,0,.016],c.w[c.b['R Finger2']].p);
    case 'beber':return separacion(o.vaso,[0,.056,-.036],o.labio);
    case 'llamar_por_telefono':return separacion(o.movil,[0,.059,-.006],o.oreja);
    case 'hacer_una_foto':
    case 'escribir_en_el_movil':return separacion(o.movil,[0,0,n==='hacer_una_foto'?-.37:-.39],o.ojos);
    case 'tomar_nota':return o.libreta?separacion(o.boli,[0,-.077,0],puntoEn(o.libreta,[0,0,-.009])):Infinity;
  }
}

const marchas = {
  'andar y pararse':'andar', trotar:'trotar', correr:'correr', esquina:'andar',
  'arrancar y frenar':'andar', 'parada en seco':'correr', 'media vuelta andando':'andar',
};
function compara(d,nombre,medidor,clip,transicion=false){
  const k=referencia(d,clip,transicion?d.clips[clip].segundos:undefined);
  const a=medidor.medidas();
  const pasa=e=>a[e][0]<=1.25*k[e][0] && a[e][1]<=1.4*k[e][1];
  const par=v=>v.map(n=>n.toFixed(2)).join('/');
  const texto=e=>e+' '+par(a[e])+' frente a '+par(k[e]);
  const arrastre=100*a.arrastres/Math.max(1,a.bajas), porCiclo=a.topes/Math.max(1,a.fases);
  const ok=pasa('cadera') && pasa('cabeza') && (transicion || (arrastre<1 && porCiclo<.2 && a.holgura>=.005));
  if(!ok) mal++;
  console.log((ok?'bien ':'MAL  ')+nombre+' · p95/máx m/s² · '+texto('cadera')+' · '+texto('cabeza')+
    ` · arrastre ${a.arrastres}/${a.bajas} (${arrastre.toFixed(2)} %) · topes ${a.topes} (${porCiclo.toFixed(2)}/zancada) · holgura mín ${(a.holgura*100).toFixed(2)} %`);
}

function mide(datos,nombre,orden,seg=11,catalogo=false){
  const c=new Cuerpo(datos,{semilla:5}), b=c.b;
  const clip=!catalogo&&marchas[nombre], serie=clip&&seguimiento();
  const transiciones=nombre==='arrancar y frenar'?[[1,'arrancar_a_andar'],[4,'pararse']]:
    nombre==='parada en seco'?[[0,'arrancar_a_correr'],[3,'frenar']]:[];
  const tramos=transiciones.map(([desde,n])=>({desde,n,datos:seguimiento()}));
  let antes=null, pies=[], pat=[], salto=0, cual='', rod=0, codo=0, vmax=0, hunde=0, meta, sentado=false;
  let contactos=0,cuello=0,arriba=0,abajo=0;
  let recorrido=0,apoyado=0,torso=0,penetra=0,ot;
  const pos=n=>c.w[b[n]].p;
  const linea=n=>{const v=menos(pos('L '+n),pos('R '+n));return Math.atan2(-v[2],v[0]);};
  const flexion=(l,a,b,d)=>{
    const [m,p,k]=[a,b,d].map(n=>pos(l+' '+n));
    return 180-Math.acos(Math.max(-1,Math.min(1,punto(norma(menos(m,p)),norma(menos(k,p))))))*G;
  };
  for(let i=0;i<Math.ceil(seg*60);i++){
    const t=i*dt,o=orden(t,c);
    if(o.ruta?.length) meta=o.ruta.at(-1); else meta=null;
    if(nombre==='esquina' && ot) o.ruta=ot.ruta;
    ot=o;
    c.paso(dt,o);
    if(serie) serie.toma(c);
    for(const tramo of tramos) if(t>=tramo.desde && t<tramo.desde+1) tramo.datos.toma(c);
    if(catalogo&&c.gesto?.ido>.65&&c.gesto.ido<c.gesto.dura-.55&&distanciaUso(c,nombre)<.06) contactos++;
    const frente=qrota(c.w[b.Head].q,c.cabF);
    const vertical=Math.asin(Math.min(1,Math.max(-1,frente[1])))*G;
    cuello=Math.max(cuello,Math.abs(vuelta(Math.atan2(frente[0],frente[2])-linea('UpperArm')))*G);
    arriba=Math.max(arriba,vertical);abajo=Math.max(abajo,-vertical);
    sentado ||= c.informe().sentado;
    vmax=Math.max(vmax,c.v);
    if(antes) for(let j=0;j<c.n;j++){
      const s=largo(qlog(qpor(c.q[j],qinv(antes[j]))))*G;
      if(!Number.isFinite(s)) throw Error(nombre+' contiene un giro no válido');
      if(s>salto){salto=s;cual=datos.huesos[j].nombre.slice(6)+' '+t.toFixed(2)+'s';}
    }
    antes=c.q;
    torso=Math.max(torso,Math.abs(vuelta(linea('UpperArm')-linea('Thigh')))*G);
    for(const l of 'LR'){
      rod=Math.max(rod,flexion(l,'Thigh','Calf','Foot'));
      codo=Math.max(codo,flexion(l,'UpperArm','Forearm','Hand'));
      // Volumen interior del torso entre la pelvis y el pecho, sin contar la ropa.
      const eje=menos(pos('Spine2'),c.pel), a=menos(pos(l+' Forearm'),c.pel), d=menos(pos(l+' Hand'),pos(l+' Forearm'));
      for(let j=0;j<=4;j++){
        const v=a.map((x,k)=>x+d[k]*j/4), f=punto(eje,v)/punto(eje,eje);
        if(f>0 && f<1) penetra=Math.max(penetra,.105-largo(v.map((x,k)=>x-f*eje[k])));
      }
    }
    if(c.v>.3){recorrido++;if(c.puntas.some(p=>p.apoyo)) apoyado++;}
    c.puntas.forEach((p,j)=>{
      hunde=Math.max(hunde,c.alturaPunta-p.y);
      if(p.apoyo){
        const q=pies[j]??={...p,d:0};
        q.d=Math.max(q.d,Math.hypot(p.x-q.x,p.z-q.z));
      }else if(pies[j]){pat.push(pies[j].d);pies[j]=null;}
    });
  }
  if(serie) compara(datos,nombre,serie,clip);
  for(const tramo of tramos) compara(datos,tramo.n,tramo.datos,tramo.n,true);
  pies.forEach(p=>p&&pat.push(p.d)); pat.sort((a,b)=>a-b);
  const p90=(pat[Math.floor(pat.length*.9)]??0)*100,max=(pat.at(-1)??0)*100;
  const fin=meta?Math.hypot(c.x-meta.x,c.z-meta.z):0;
  const termina=(!catalogo||c.gestoTerminado===1)&&(!nombre.startsWith('sentad')&&!nombre.startsWith('sentarse')||sentado&&c.asiento.estado==='pie');
  const uso=!catalogo||distanciaUso(c,nombre)==null||contactos>=10;
  const ok=uso && cuello<=72.1 && arriba<=45.1 && abajo<=42.1 && termina && pat.length && (!recorrido||apoyado/recorrido>.25) && p90<2.5 && max<(vmax>2?4:2) && salto<20 && rod<=LIMITES.rodilla[1] && codo<=LIMITES.codo[1] && fin<.1 && hunde<.015 && torso<32.1 && penetra<.001;
  if(!ok) mal++;
  if(!ok||!catalogo) console.log((ok?'bien ':'MAL  ')+nombre.padEnd(23)+` p90 ${p90.toFixed(1)} máx ${max.toFixed(1)} cm (${pat.length} apoyos, ${Math.round(100*apoyado/(recorrido||1))} %) · salto ${salto.toFixed(1)}° ${cual} · rodilla/codo/tronco ${[rod,codo,torso].map(n=>n.toFixed(1))}° · llega a ${(fin*100).toFixed(0)} cm · v ${vmax.toFixed(2)} · hunde ${(hunde*100).toFixed(1)} cm · brazo ${(penetra*100).toFixed(1)} cm · cuello ${[cuello,arriba,abajo].map(n=>n.toFixed(1))}°${uso?'':' · sin contacto'}${termina?'':' · sin terminar'}`);
}
function vida(d){
  const a=new Cuerpo(d,{semilla:13}), b=new Cuerpo(d,{semilla:14});
  const instantes=[[],[]];
  let diferencia=0;
  for(let i=0;i<1200;i++){
    for(const [j,c] of [a,b].entries()){
      const previo=c.cara.parpadeo??0;
      c.paso(dt,quieto);
      if(previo<.5 && c.cara.parpadeo>=.5) instantes[j].push(i);
    }
    diferencia+=Math.abs(a.pel[0]-b.pel[0]);
  }
  const vivo=instantes.every(t=>t.length>=3&&new Set(t.slice(1).map((v,i)=>v-t[i])).size>1)
    && instantes[0].join()!==instantes[1].join() && diferencia/1200>.001;
  const c=new Cuerpo(d,{semilla:11});
  c.paso(dt,quieto);
  const origen=c.giroCabeza;
  let ojo, cabeza, pies;
  for(let i=1;i<=60;i++){
    c.paso(dt,{modo:'quieto',yaw:1.6});
    if(Math.abs(c.mira.q[0])>.15) ojo??=i;
    if(Math.abs(c.giroCabeza-origen)>.035) cabeza??=i;
    if(Math.abs(c.yaw)>.035) pies??=i;
  }
  const ok=vivo&&ojo<cabeza&&cabeza<pies;
  if(!ok) mal++;
  console.log((ok?'bien ':'MAL  ')+`reposos · parpadeos ${instantes.map(a=>a.length)} · giro en fotogramas (ojos, cabeza, cuerpo) ${ojo}, ${cabeza}, ${pies}`);
}

function sostenidos(d){
  const c=new Cuerpo(d,{semilla:9});
  const alto={modo:'quieto',mirar:{persona:'interlocutor'},gesto:{nombre:'alto',id:1,bucle:true}};
  const peso=[], giro=[], altura=[];
  for(let i=0;i<420;i++){
    c.paso(dt,alto,{ojos:()=>({x:1.6,y:1.6,z:2})});
    if(i<65) continue;
    peso.push(c.pel[0]);
    const mano=c.w[c.b['R Hand']].p;
    const eje=norma(menos(c.w[c.b['R Finger2']].p,mano));
    giro.push(Math.atan2(eje[0],eje[1])*G);
    altura.push(mano[1]);
  }
  const rango=a=>Math.max(...a)-Math.min(...a);
  const mira=c.giroCabeza+c.mira.q[0];
  const ok=rango(peso)>.012&&rango(giro)>1&&rango(altura)>.012&&Math.abs(mira-Math.atan2(1.6,2))<.2;
  if(!ok) mal++;
  console.log((ok?'bien ':'MAL  ')+`alto sostenido · peso ${(100*rango(peso)).toFixed(1)} cm · muñeca ${rango(giro).toFixed(1)}° · mirada ${(mira*G).toFixed(1)}°`);
  if(!d.id.endsWith('Lucia')) return;
  for(const nombre of ['hablar','hablar_relajado','hablar_alterado']){
    const actriz=new Cuerpo(d,{semilla:5});
    const habla={id:1,segundos:20,texto:'Mira, yo salí hacia las cuatro. Me encontré con ella al cruzar el paso. ¿Tú estabas allí cuando llegué?'};
    let pausa=0, maxima=0;
    const activas=[0,0];
    for(let i=0;i<1200;i++){
      actriz.paso(dt,{modo:'quieto',gesto:{nombre,id:1,entero:true},habla});
      let baja=true;
      for(const [j,l] of ['L','R'].entries()){
        if(actriz.w[actriz.b[l+' Hand']].p[1]>actriz.pel[1]+.11){activas[j]++;baja=false;}
      }
      pausa=baja?pausa+1:0;
      maxima=Math.max(maxima,pausa);
    }
    const bien=maxima<=120&&Math.min(...activas)>60;
    if(!bien) mal++;
    console.log((bien?'bien ':'MAL  ')+`${nombre} · manos arriba (s) ${activas.map(a=>(a*dt).toFixed(2))} · ambas bajas máx ${(maxima*dt).toFixed(2)} s`);
  }
}

// Cuatro segundos de marcha sostenida, con la misma ventana que el medidor externo.
function impulso(d,modo){
  const c=new Cuerpo(d,{semilla:5}), serie=seguimiento(), k=referencia(d,modo);
  let aire=0;
  const duracion=[0,0], recepcion=[], centro=[];
  const media=a=>a.reduce((s,v)=>s+v,0)/a.length;
  for(let i=0;i<302;i++){
    c.paso(dt,recta(30,modo));
    if(i>=60) serie.toma(c);
    if(modo!=='andar') continue;
    if(i>=60 && !c.puntas.some(p=>p.apoyo)) aire++;
    for(const [j,p] of c.puntas.entries()){
      duracion[j]=p.apoyo?duracion[j]+1:0;
      if(i<60 || !p.apoyo) continue;
      const pos=n=>c.w[c.b[c.pies[j].l+' '+n]].p;
      const a=pos('Thigh'), b=pos('Calf'), f=pos('Foot');
      const angulo=Math.acos(Math.min(1,punto(norma(menos(b,a)),norma(menos(f,b)))))*G;
      if(duracion[j]===1) recepcion.push(angulo);
      if(duracion[j]>=12 && duracion[j]<=20) centro.push(angulo);
    }
  }
  const m=serie.medidas(), baja=media(k.y)-media(m.y), proporcion=m.cadera[0]/k.cadera[0];
  const rodilla=modo==='andar';
  const bien=baja<=.015 && (modo!=='correr'||proporcion>=.7&&proporcion<=1.1) &&
    (!rodilla || !aire && media(recepcion)<20 && media(centro)<20);
  if(!bien) mal++;
  console.log((bien?'bien ':'MAL  ')+modo+' sostenido · descenso medio '+(100*baja).toFixed(2)+
    ' cm · impulso p95 '+(100*proporcion).toFixed(1)+' %'+
    (rodilla?' · flexión al pisar y en apoyo medio '+media(recepcion).toFixed(1)+'° y '+media(centro).toFixed(1)+'° · sin apoyo '+aire+' fotogramas':''));
}

function cruce(){
  const pareja=['Ciudadana_Carmen','Policia_Lucia'].map((id,j)=>
    new Cuerpo(carga(id),{yaw:j*Math.PI,z:j?3:-3}));
  const ojos=id=>pareja.find(c=>c.d.id===id);
  let minimo=Infinity,cambio=0;
  for(let i=0;i<420;i++){
    pareja.forEach((c,j)=>{
      const x=c.x;
      c.paso(dt,recta(j?-3:3),{ojos});
      const lateral=(c.x-x)/dt;
      cambio=Math.max(cambio,Math.abs(lateral-(c.lateralAnterior??0)));
      c.lateralAnterior=lateral;
    });
    const [a,b]=pareja;
    minimo=Math.min(minimo,Math.hypot(a.x-b.x,a.z-b.z));
  }
  const bien=minimo>=.65 && cambio<.12 && pareja.every((c,j)=>Math.hypot(c.x,c.z-(j?-3:3))<.1);
  if(!bien) mal++;
  console.log((bien?'bien ':'MAL  ')+'cruce frontal · separación mínima '+(100*minimo).toFixed(1)+
    ' cm · cambio máximo de velocidad lateral '+cambio.toFixed(3)+' m/s por fotograma');
}
if(!filtro) cruce();

for(const id of quienes){
  const d=carga(id);
  console.log(id);
  for(const modo of ['andar','trotar','correr']) impulso(d,modo);
  vida(d);
  sostenidos(d);
  for(const [nombre,orden] of Object.entries(escenas)) mide(d,nombre,orden,nombre==='media vuelta parado'?5:11);
  if(process.argv.includes('--rápido')) continue;
  const inicio=mal, nombres=[...Object.keys(d.clips),...Object.keys(DE_MANO)];
  for(const nombre of nombres){
    const silla=nombre.startsWith('sentado'), dura=(d.clips[nombre]?.segundos??3.4)*(d.clips[nombre]?.bucle&&d.clips[nombre]?.velocidad?2:1);
    const desde=silla?5.5:.7, fin=desde+dura+.1;
    const accion={nombre,id:1,entero:true,segundos:dura};
    mide(d,nombre,t=>({
      modo:silla&&t>=.5&&t<fin?'sentado':'quieto',asiento,
      gesto:t>=desde&&t<fin?accion:null,
    }),fin+(silla?3:1.5),true);
  }
  console.log(`Catálogo · ${nombres.length-(mal-inicio)}/${nombres.length}`);
}
console.log(mal?`${mal} por corregir`:'Todo bien');
process.exitCode=mal?1:0;
