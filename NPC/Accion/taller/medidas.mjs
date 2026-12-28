import {fuente} from './fuentes.mjs'
import {puntoEn,mul,rot,mas,por,menos,largo,norma} from './motor.mjs'
export function posicion(w,o){
 return o.hueso==null?{p:o.posicion,q:o.giro}:{p:puntoEn(w[o.hueso],o.posicion),q:mul(w[o.hueso].q,o.giro)}
}
export function centro(w){
 const puntos=[[0,21],[2,18],[4,10],[5,9]]
 for(const j of [6,29])puntos.push([j,5],[j+1,7],[j+2,3],[j+5,2],[j+6,2],[j+7,2])
 return puntos.reduce((r,[j,k])=>mas(r,w[j].p,k/100),[0,0,0])
}
export function extremo(nombre,{w,objetos},lado='R'){
 if(nombre.startsWith('batazo')||nombre=='parar_con_el_bate')return puntoEn(posicion(w,objetos.find(x=>x.nombre=='bate')),[0,.662,0])
 if(nombre.startsWith('patada'))return puntoEn(w[lado=='L'?31:8],[.067,.187,0])
 if(nombre=='codazo')return w[12].p
 if(nombre=='rodillazo')return w[7].p
 if(nombre=='disparar')return puntoEn(posicion(w,objetos.find(x=>x.nombre=='pistola')),[0,.079,.139])
 return puntoEn(w[lado=='L'?36:13],[.108,.014,0])
}
export function impactos(nombre,f,d){
 if(!/^(directo|gancho|combinacion|codazo|rodillazo|patada|empujon|batazo|disparar)/.test(nombre))return []
 const tiros=nombre=='disparar'
 const eventos=tiros?[1]:fuente(d,nombre).slice(5)
 return eventos.map(evento=>{
  const lado=evento<0?'L':'R'
  const pos=i=>extremo(nombre,f[i],lado)
  const centro=tiros?Math.round(.4*(f.length-1)):f.reduce((k,a,i)=>Math.abs(a.marco-Math.abs(evento))<Math.abs(f[k].marco-Math.abs(evento))?i:k,0)
  const [min,max]=nombre.startsWith('batazo')?[18,28]:nombre.startsWith('patada')?[8,13]:/directo|gancho|combinacion/.test(nombre)?[6,10]:[0,100]
  let i=centro,v=0,mejor=-Infinity
  for(let j=centro-4;j<=centro+3;j++){
   const vel=largo(menos(pos(j),pos(j-1)))*60
   const avance=pos(j)[2]-pos(j-1)[2]
   const valor=(/directo_derecho|patada_frontal/.test(nombre)&&avance<.014?-35:0)+(vel>=min&&vel<=max?100:-Math.max(min-vel,vel-max))-Math.abs(j-centro)*.24+(/directo_derecho|patada_frontal|empujon/.test(nombre)?pos(j)[2]*23:0)
   if(valor>mejor){mejor=valor;v=vel;i=j}
  }
  return {instante:i/60,punto:pos(i),direccion:nombre=='disparar'?rot(posicion(f[i].w,f[i].objetos.at(-1)).q,[0,0,1]):norma(menos(pos(i),pos(i-1))),velocidad:v,lado}
 })
}
