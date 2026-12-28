import {coreografia} from './captura.mjs'
import {posicion} from './medidas.mjs'
import {modelo,rot,inv,mul,mas,menos,por,largo,norma,ejes,punto,cruz,puntoEn,dedos,GRADO,X,Y,Z,I,ry,slerp,curva,lim,relativo} from './motor.mjs'
import {deformado} from '../../Cuerpo/malla.mjs'
for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
 const d=modelo(id)
 for(const nombre of ['sacar_la_pistola','apuntar','disparar','asomarse_y_cubrirse']){
 const f=coreografia(d,nombre)
 const datos=f.map(({w,objetos},i)=>{
 const B=posicion(w,objetos.find(o=>o.nombre=='pistola')),frente=rot(w[5].q,d.frente)
 const ojos=mas(mas(w[5].p,frente,.088*d.s),Y,.081*d.s)
 const perfil=j=>d.vertices[j].map(v=>relativo(B,deformado(v,w)).map(x=>Math.round(x*1000)))
 if(i==f.length-1&&id.includes('Mateo')&&nombre=='sacar_la_pistola')for(const j of [13,17,19,22,25,36,39,42,45,48]){
 const a=perfil(j)
 console.log(j,...[0,1,2].map(k=>[Math.min,Math.max].map(op=>op(...a.map(v=>v[k]))).join('/')))}
 return [Math.acos(lim(punto(rot(B.q,Z),frente),-1,1))/GRADO,100*largo(menos(B.p,ojos)),100*(ojos[1]-B.p[1]),...([12,35].map(j=>Math.acos(lim(punto(norma(menos(w[j+1].p,w[j].p)),norma(menos(w[j].p,w[j-1].p))),-1,1))/GRADO)),...relativo(B,w[36].p).map(x=>100*x)]
 })
 console.log(id,nombre,datos[Math.floor(f.length*(nombre=='asomarse_y_cubrirse'?.51:.94))].map(x=>x.toFixed(1)).join('/'))
 }}
