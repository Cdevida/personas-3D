// Un movimiento de la Biblioteca llevado a un cuerpo, con todos los retoques. Lo usan el visor (gestos.js) y la revisión (pruebas/revisa.mjs).
import {ajustaEquipo,animacion,relaja,espalda,aplaude,encoge,cruza,agarra,percha,limita,agua,finaliza} from './retoques.js';
import {aReposo,por,gira} from './reposo.js';
import {sacarRadio,preparaRadio} from './gestos-propios.js';
const neutro={rapidez:5,agilidad:5,aguante:5,alcance:5,peso:5,fuerza:5,equipo:[]};
export function cuerpo(B,buf,huesos,ref,moldes){const comun=aReposo(buf,huesos),d=B.persona(new Uint8Array(comun),ref);preparaRadio(d,comun);d.quietos=animacion(buf,'reposo');d.atras=animacion(buf,'manos_a_la_espalda');d.moldes=moldes;return d}
export function adapta(B,s,d,m,puño,hombros=1){
  if(m.nombre==='sacar_la_radio')return sacarRadio(d,hombros,adapta(B,s,d,m.base,puño,0))
  const acuatico=/^(nadar|mantenerse_a_flote|bucear)$/.test(m.nombre)
  const c=acuatico?m:B.preparar(d,m),N=c.n,obj=new Map(),q=d.huesos.map(()=>new Float32Array(4*N)),pelvis=new Float32Array(3*N);
  // avanzar cierra el puño o la mano sobre cada objeto, fotograma a fotograma.
  const a=s.crear(d,m,'');a.fina=c;a.perfil={...neutro,puño};
  if(acuatico)agua(d,m,q,pelvis,N)
  else for(let i=0;i<N;i++){a.t=i/60;a.anterior=null;const v=B.avanzar(a,0);v.q.forEach((x,j)=>q[j].set(x,4*i));pelvis.set(v.p,3*i);
    if(v.objetos.length)B.colocar(d,v).forEach((o,k)=>{if(!o?.p||!o.q)return;let x=obj.get(k);if(!x)obj.set(k,x={nombre:o.nombre,hueso:v.objetos[k]?.hueso??null,p:new Float32Array(3*N),q:new Float32Array(4*N).map((_,j)=>j%4===3?1:0),ve:new Uint8Array(N)});x.p.set(o.p,3*i);x.q.set(o.q,4*i);x.ve[i]=1
      const tramo=v.objetos[k]
      // Algunos útiles se animan en el mundo aunque los lleve una mano.
      if(i===0&&(tramo?.der||tramo?.izq)&&o.p[1]>.32)x.enMano=true
      const longitud=tramo?.longitudes?.[i-tramo.primero]
      // En estas pistas la funda viene en coordenadas de la pelvis.
      if(x.hueso===0&&o.nombre==='funda'&&m.grupo!=='calle'){
        x.p.set(gira(v.q[0],o.p).map((u,j)=>u+v.p[j]),3*i)
        x.q.set(por(v.q[0],o.q),4*i)
      }
      if(longitud>0){x.escala??=new Float32Array(3*N).fill(1);x.escala[3*i+2]=longitud}})}
  const corr=new Float32Array(N),L=[...obj.values()];
  if(!acuatico)relaja(d,m,q,pelvis,N,d.quietos)
  espalda(d,m,q,N,d.atras,corr)
  limita(d,m,q,pelvis,N)
  encoge(d,m,q,pelvis,N);
  const vuelve=percha(d,m,q,pelvis,N,hombros,L);try{aplaude(d,m,q,pelvis,N);cruza(d,m,q,pelvis,N);agarra(d,m,q,pelvis,N,L);finaliza(d,m,q,pelvis,N,L)}finally{vuelve()}
  const sinCasco=ajustaEquipo(d,m,q,pelvis,N)
  return{n:N,q,pelvis,corr,objetos:L,sinCasco}}
