// Adapta los movimientos de la Biblioteca de Personas 3D al cuerpo de cada personaje, fuera del hilo que dibuja.
import * as B from '/Biblioteca/Juego/sistema.mjs';
import {sujeta,palmas,eje} from './retoques.js'
import {por} from './reposo.js'
import {adapta,cuerpo} from './adapta.js';
const lee=async u=>{const x=await fetch(u);if(!x.ok)throw Error('No está '+u);return x},json=async u=>(await lee(u)).json();
const paquete=async n=>{const t=await(await lee('/Biblioteca/Juego/Paquetes/'+encodeURIComponent(n)+'.js')).text(),b=atob(t.split('"')[3]);return Uint8Array.from(b,c=>c.charCodeAt(0))};
const sistema=json('/Biblioteca/indice.json').then(i=>B.crearSistema(i,{personas:{}},paquete)),comun=json('./reposo-hm08.json'),cuerpos=new Map();
let cola=Promise.resolve();
onmessage=({data:{id,url,nombre,sexo,hombros}})=>{cola=cola.then(async()=>{try{
  const s=await sistema,m=await s.pedir(nombre==='equipo_uip'?'en_formacion':nombre==='sacar_la_radio'?'radio':nombre,'',false,sexo),{huesos,puño,manos}=(await comun)[sexo];
  if(!cuerpos.has(url)){if(cuerpos.size>3)cuerpos.clear();
    const b=await(await lee(url)).arrayBuffer();cuerpos.set(url,cuerpo(B,b,huesos,m.ref.huesos,await json(manos)))}
  const d=cuerpos.get(url)
  if(nombre==='equipo_uip'){
    const dedos=(j,f)=>d.huesos.slice(j,j+15).map((h,i)=>por(h.q,eje([0,0,1],i<3?.08:f[i%3])))
    postMessage({id,huesos:d.huesos,r:d.r,palmas:palmas(d),asa:sujeta(d,'mango',.002,23,.016),mango:sujeta(d,'mango',.002,0,.016),
      abierta:dedos(14,[-.06,-.18,-.13]),libre:dedos(37,[.22,.31,.16]),pinza:dedos(14,[.24,.55,.31])})
    return
  }
  const x=adapta(B,s,d,nombre==='sacar_la_radio'?{base:m,nombre}:m,puño,hombros||0);
  postMessage({id,...x,huesos:d.huesos.map(h=>h.nombre),bucle:nombre!=='sacar_la_radio'&&!!m.bucle});
}catch(e){postMessage({id,error:e.message||String(e)})}})};
