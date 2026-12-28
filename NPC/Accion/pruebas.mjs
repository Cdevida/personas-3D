import {pruebaIzquierda} from './taller/contacto-izquierdo.mjs'
import {zonas,cotas} from './taller/apoyos.mjs'
import {verifica} from './taller/ronda.mjs'
import {compara,recorrido,diferencia} from './taller/fidelidad.mjs'
import {fuentes} from './taller/fuentes.mjs'
import {manual} from './taller/origen.mjs'
// Desde Accion. Un nombre de persona y una expresión regular restringen la prueba.
import {readFileSync} from 'node:fs'
import {separacion} from './taller/bates.mjs'
import {carga,clips,objetosEn,caraEn} from './accion.mjs'
import {reparto} from '../Cuerpo/datos.mjs'
import {Cuerpo,LIMITES} from '../Cuerpo/cuerpo.mjs'
import {vuelta} from '../Cuerpo/mates.mjs'
import {norma,modelo,muestra,puntoEn,relativo,largo,menos,mas,rot,ry,mul,inv,minimo,lim,GRADO} from './taller/motor.mjs'
import {deformado} from '../Cuerpo/malla.mjs'
import {centro,extremo,posicion} from './taller/medidas.mjs'
import {verticeEn,superficiePar} from './taller/superficies.mjs'
import {puntos} from './taller/pares.mjs'
import {nube} from './taller/manos.mjs'
const bin=readFileSync(process.env.BINARIO||'Movimientos-accion.bin'),catalogo=JSON.parse(readFileSync('Movimientos-accion.json'))
if(bin.length>=12000000||catalogo.length!==55)throw Error('Tamaño o catálogo incorrectos')
carga(bin)
const grado=q=>2*Math.acos(Math.min(1,Math.abs(q[3])))/GRADO
const toma=(d,c,i)=>({w:muestra(d,c,i),objetos:objetosEn(c,i/60)})
function distancia(p,nombre){
 const [x,y,z]=p
 if(nombre=='cargador')return Math.min(Math.max(Math.abs(x)-.0105,Math.abs(y)-.052,Math.abs(z)-.013),Math.max(Math.abs(x)-.0125,Math.abs(y+.055)-.004,Math.abs(z)-.017))
 if(nombre=='bate'){
  const r=y<-.15?.023:y<.1?.014:y<.19?.014+(y-.1)*.022:.016+(y-.19)*.052
  return Math.max(Math.hypot(x,z)-r,-.17-y,y-.664)
 }
 const caja=(ancho,alto,fondo,h,f)=>Math.max(Math.abs(x)-ancho,Math.abs(y-h)-alto,Math.abs(z-f)-fondo)
 return Math.min(Math.max(Math.hypot(x,z)-.014,Math.abs(y+.008)-.0585),caja(.0155,.0145,.0905,.079,.047),caja(.014,.009,.0685,.057,.032),caja(.0055,.002,.023,.017,.034),caja(.0055,.0155,.002,.033,.055),caja(.016,.0045,.019,-.067,0))
}
function agarre(w,d,j,o){
 const pieza=posicion(w,o)
 const valores=nube(d,w,j).map(g=>1000*Math.min(...g.map(x=>distancia(relativo(pieza,puntoEn(w[j],x)),o.nombre))))
 return [Math.max(valores[1],valores.slice(2).sort((a,b)=>a-b)[1]),-Math.min(...valores)]
}
const filtro=new RegExp(process.argv[3]||'.*')
if(process.argv[2]=="identidad")verifica()
let fallos=0
const modelos={}
for(const id of reparto.filter(x=>x.includes(process.argv[2]||''))){
 const d=modelos[id]??=modelo(id),cuerpo=new Cuerpo(d),todos=clips(d.sexo,id),peores={}
 if(Object.keys(todos).length!=55)throw Error(id)
 let n=0,parejas=0,pasos=0
 for(const {nombre,grupo} of catalogo){
  if(!filtro.test(nombre))continue
  const c=todos[nombre],errores={},f=[]
  if(["forcejear","proteger_a_otro"].includes(nombre)&&!c.pareja.some(p=>p.escena&&clips(p.con)[p.nombre]))throw Error("Falta acompañante en "+nombre)
  const comprueba=(k,x,tope)=>{
   if(!Number.isFinite(x))throw Error(nombre+' '+k)
   if(x>tope&&(errores[k]??-Infinity)<x)errores[k]=x
   if(!peores[k]||peores[k][0]<x)peores[k]=[x,nombre]
  }
  if(!c||c.n!=Math.round(c.segundos*60)+1||c.q.length!=54)throw Error(nombre)
  const caida=/caer_|tirarse/.test(nombre),piel=caida&&zonas(d)
  let apoyo=false
  const suelo=/caer|tirarse|rodar|levantarse|arrastrarse/.test(nombre)
  for(let i=0;i<c.n;i++){
   if(c.tiempos[i]!==Math.fround(i/60))throw Error('Muestreo incorrecto')
   for(const peso of Object.values(caraEn(c,i/60)))if(!(peso>=0&&peso<=1))throw Error('Expresión fuera de rango')
   const foto=toma(d,c,i),w=foto.w;f.push(foto);n++
   for(const [j,a] of c.q.entries())if(a){
    const q=a.subarray(i*4,i*4+4)
    if(i)comprueba('salto',grado(mul(q,inv(a.subarray(i*4-4,i*4)))),25)
    if(j==7||j==30)comprueba('rodilla',grado(q),LIMITES.rodilla[1])
    if(j==12||j==35)comprueba('codo',grado(q),LIMITES.codo[1])
   }
   const linea=(a,b)=>{const v=menos(w[b].p,w[a].p);return Math.atan2(-v[2],v[0])}
   const pecho=linea(11,34),dir=rot(w[5].q,cuerpo.cabF)
   if(!suelo){
    comprueba('tronco',Math.abs(vuelta(pecho-linea(6,29)))/GRADO,32.01)
    comprueba('cabeza',Math.abs(vuelta(Math.atan2(dir[0],dir[2])-pecho))/GRADO,72.01)
    comprueba('arriba',Math.asin(lim(dir[1],-1,1))/GRADO,45.01)
    comprueba('abajo',-Math.asin(lim(dir[1],-1,1))/GRADO,42.01)
   }
   for(const j of [8,31])if(w[j].p[1]<.3)comprueba('hundimiento_mm',-1000*minimo(d,w,j),3)
   if(caida&&!apoyo){
    const [pie,cadera,rodilla,mano]=cotas(d,w,piel)
    apoyo=(nombre=='caer_de_espaldas'?cadera:Math.min(cadera,rodilla,mano))<.012
    if(!apoyo)comprueba('despegue_mm',1000*pie,9)
   }
   const t=i/(c.n-1)
   if(grupo=='Bate'){
    for(const j of [13,36]){
     const v=norma(menos(w[j].p,w[j-1].p)),u=norma(menos(w[j+7].p,w[j].p))
     comprueba('muñeca_bate',Math.acos(lim(v.reduce((a,x,k)=>a+x*u[k],0),-1,1))/GRADO,35)
    }
   }
   if(grupo=='Arma'){
    const arma=posicion(w,foto.objetos.find(o=>o.nombre=='pistola'))
    const apunta=nombre=='disparar'||nombre=='apuntar'&&t>.56||nombre=='asomarse_y_cubrirse'&&t>.37&&t<.62||nombre=='sacar_la_pistola'&&t>.85||nombre=='guardar_la_pistola'&&t<.15
    if(apunta){
     const eje=rot(arma.q,[0,0,1])
     comprueba('desvío',Math.acos(lim(eje.reduce((a,x,k)=>a+x*dir[k],0),-1,1))/GRADO,5)
     const ojos=mas(mas(w[5].p,dir,.088*d.s),[0,.081*d.s,0])
     if(nombre!='disparar'||t<.396||t>.62)comprueba('alcance_cm',Math.abs(50-100*largo(menos(arma.p,ojos))),5)
     for(let j=36;j<=51;j++)for(const v of d.vertices[j])comprueba('mano_cañón_mm',1000*relativo(arma,deformado(v,w))[2],139)
    }
   }
   if(nombre=='levantar_las_manos'&&t>.38)for(const j of [12,35]){
    comprueba('codo_alto',Math.abs(90-grado(c.q[j].subarray(i*4,i*4+4))),16)
    comprueba('altura_codo',Math.abs(w[j].p[1]-w[j-1].p[1]),.09)
   }
   if(c.vuelo&&i>=c.vuelo[0]+2&&i<=c.vuelo[1]){
    const g=3600*(centro(w)[1]-2*centro(f[i-1].w)[1]+centro(f[i-2].w)[1])
    comprueba('error_g',Math.abs(g+9.8),.16)
   }
   if(nombre=='saltar_la_valla')for(const j of [8,31])if(Math.abs(w[j].p[2])<.31){
    for(const v of [...d.vertices[j],...d.vertices[j+1]]){
     const p=deformado(v,w)
     if(Math.abs(p[2])<.049)comprueba('valla_mm',1000*(1-p[1]),0)
    }
   }
   for(const o of foto.objetos)if(o.nombre=='esposas'){
    for(const [k,j] of [13,36].entries()){
     if(i==c.n-1&&o.cierre[k]!=1)throw Error('Aro abierto al terminar')
     if(o.cierre[k]<1)continue
     const aro=posicion(w,o)
     const centro=puntoEn(aro,o.aros[k].slice(0,3))
     const muñeca=mas(w[j].p,norma(menos(w[j-1].p,w[j].p)),.022)
     comprueba('centro_aro_mm',1000*largo(menos(centro,muñeca)),1)
    }
   }
   for(const o of foto.objetos)if(o.hueso==13&&o.nombre!="esposas"||o.nombre=="cargador"){
    if(o.nombre=='bate'&&nombre=='sacar_el_bate'&&i<o.primero+8)continue
    const manos=o.nombre=="cargador"?[36]:o.nombre=='bate'&&(nombre!='sacar_el_bate'||i>=Math.round((d.m?.711:.902)*(c.n-1))+8)?[13,36]:[13]
    for(const j of manos){
     if(o.nombre=='bate'){
      const mango=posicion(w,o)
      for(let k=3;k<=15;k+=3){
       const yema=d.vertices[j+k].map(v=>distancia(relativo(mango,deformado(v,w)),'bate'))
       comprueba('yemas_mm',1000*Math.min(...yema),4)
      }
     }
     const [dedos,dentro]=agarre(w,d,j,o)
     comprueba('dedos'+j,dedos,4);comprueba('dentro'+j,dentro,3)
    }
   }
  }
  for(const a of c.contactos){
   const j=a.hueso,k=Math.round(a.desde*60),l=Math.round(a.hasta*60)
   for(let i=k;i<=l;i++){
    const w=f[i].w
    if(a.objeto=='suelo'&&(j==8||j==31))comprueba('arrastre_mm',1000*largo(menos(w[j].p,f[k].w[j].p)),20)
    if(/muro|valla/.test(a.objeto)){
     const h=a.objeto=='valla'?1:2
     const y=Math.min(...d.vertices[j].map(v=>deformado(v,w)[1]))
     comprueba('mano_mm',1000*Math.abs(h-y),4)
     comprueba('deriva_mano_mm',1000*largo(menos(w[j].p,f[k].w[j].p)),10)
    }
   }
  }
  for(const g of c.impactos){
   const i=Math.round(g.instante*60),p=j=>extremo(nombre,f[j],g.lado)
   const v=largo(menos(p(i),p(i-1)))*60
   comprueba('punto_mm',1000*largo(menos(p(i),g.punto)),1)
   const rango=/directo|gancho|combinacion/.test(nombre)?[6,10]:/patada/.test(nombre)?[8,13]:/batazo/.test(nombre)?[18,28]:null
   if(rango)comprueba('velocidad_fuera',Math.max(rango[0]-v,v-rango[1]),0)
  }
  if(/^(directo_derecho|patada_frontal|empujon|agarrar_y_tirar|reducir_y_esposar|batazo_lateral)$/.test(nombre))for(const par of c.pareja){
   parejas++
   const receptor=modelos[par.con]??=modelo(par.con),recibe=clips(par.con)[par.nombre]
   const i=Math.round(par.instante*60),j=Math.round((par.instante-par.desfase)*60)
   // Barrido horizontal de la pelvis desde que entra el primero hasta que sale el último.
   const desfase=i-j
   for(let k=Math.min(0,desfase);k<Math.max(c.n,recibe.n+desfase);k++){
    const a=3*lim(k,0,c.n-1),b=3*lim(k-desfase,0,recibe.n-1)
    const v=rot(ry(par.giro),[recibe.pelvis[b],0,recibe.pelvis[b+2]])
    const distancia=Math.hypot(c.pelvis[a]-v[0]-par.x,c.pelvis[a+2]-v[2]-par.z)
    comprueba('solape_pelvis_mm',380-distancia*1000,0)
   }
   const otra=toma(receptor,recibe,j)
   const [a,b]=par.vertices?[verticeEn(d,f[i].w,par.vertices[0]),verticeEn(receptor,otra.w,par.vertices[1])]:puntos(f[i],otra,par.nombre,c.impacto)
   if(nombre=='empujon'){
    const [mano,pecho]=par.verticesIzq
    comprueba('izquierda_mm',1000*largo(menos(verticeEn(d,f[i].w,mano),mas([par.x,0,par.z],rot(ry(par.giro),verticeEn(receptor,otra.w,pecho))))),40)
   }
   if(par.vertices)for(let k=-2;k<=6;k++){
    const medida=superficiePar(d,par.nombre,f[i+k],toma(receptor,recibe,j+k),par.x,par.giro,receptor)
    if(nombre=='empujon'){
     const izq=superficiePar(d,par.nombre,f[i+k],toma(receptor,recibe,j+k),par.x,par.giro,receptor,true)
     if(izq.refs)comprueba('cruce_mm',1000*(izq.z-par.z),1)
    }
    if(medida.refs)comprueba('cruce_mm',1000*(medida.z-par.z),1)
   }
   if(par.nombre=='parar_con_el_bate'){
    comprueba('bate_mm',1000*Math.abs(separacion(f[i],otra,par)),40)
    for(const k of [-1,0,1])comprueba('cruce_bate_mm',-1000*separacion(f[i+k],toma(receptor,recibe,j+k),par),0)
   }
   comprueba('encaje_mm',1000*largo(menos(a,mas([par.x,0,par.z],rot(ry(par.giro),b)))),40)
   comprueba('desfase',Math.abs((i-j)-par.desfase*60),.999)
  }
  if(caida&&!apoyo)throw Error("Falta apoyo en "+nombre)
  const r=compara(d,nombre,f),pies=Math.max(...recorrido(f).slice(0,2))
  if(pies>.20)pasos++
  comprueba('pies_inmóviles',pies<.005?1:0,0)
  const especial=/brazos|brazo activo|manos/.test(manual(nombre))
  if(fuentes[nombre])comprueba('déficit_correlación',.85-(especial?r.sinManos:r.r),0)
  const serie=c=>Array.from({length:c.n},(_,i)=>({q:c.q.map((q,j)=>q?q.subarray(4*i,4*i+4):d.huesos[j].q)}))
  const grados=diferencia(serie(c),serie(clips(d.m?'h':'m')[nombre]))
  if(caida||['Golpear','Defenderse','Arma','Bate'].includes(grupo)&&/Mateo|Lucia/.test(id))comprueba('faltan_grados',8-grados,0)
  if(process.env.DATOS)console.log('MEDIDA',id,nombre,r.r.toFixed(3),r.sinManos.toFixed(3),Math.round(100*pies),grados.toFixed(2))
  if(grupo=='Golpear'){
   for(const [i,k] of [[0,1],[c.n-1,c.n-2]]){
    for(const q of c.q)if(q)comprueba('costura',grado(mul(q.subarray(4*i,4*i+4),inv(q.subarray(4*k,4*k+4)))),12)
    comprueba('costura_mm',1000*largo(menos(f[i].w[0].p,f[k].w[0].p)),15)
   }
   const eventos=nombre=='guardia'?[{instante:0,lado:'R'},{instante:0,lado:'L'}]:/gancho|combinacion|directo/.test(nombre)?c.impactos:[]
   for(const g of eventos){
    const j=g.lado=='L'?36:13,w=f[Math.round(g.instante*60)].w
    const eje=norma(menos(w[j+7].p,w[j].p)),v=menos(w[j].p,w[j-1].p)
    comprueba('muñeca',Math.acos(lim(eje.reduce((a,x,i)=>a+x*v[i],0)/largo(v),-1,1))/GRADO,10)
    for(let k=1;k<=5;k++){
     const grupo=d.vertices[j+3*k].map(v=>relativo(w[j],deformado(v,w)))
     const punta=Math.max(...grupo.map(p=>p[0]))
     comprueba('distal_mm',punta*1000/d.s,106)
     if(k==1){
      comprueba('pulgar_mm',Math.max(...grupo.map(p=>p[1]))*1000/d.s,72)
      const cruzado=Math.min(...grupo.map(p=>p[2]*(j==13?1:-1)))
      comprueba('pulgar_sin_cruzar',cruzado*1000,-8)
      const plegados=nube(d,w,j).slice(2,5).flat()
      let distancia=Infinity
      for(const a of grupo)for(const b of plegados)distancia=Math.min(distancia,largo(menos(a,b)))
      comprueba('pulgar_separado_mm',distancia*1000,4)
     }else{
      const nudillo=relativo(w[j],w[j+3*k-2].p)
      comprueba('dedo_sin_plegar_mm',1000*(punta-nudillo[0]),0)
     }
    }
   }
  }
  if(Object.keys(errores).length){
   fallos++
   console.log(id,nombre,...Object.entries(errores).map(([k,x])=>k+'='+x.toFixed(2)))
  }
 }
 fallos+=pruebaIzquierda(d,todos,filtro)
 if(filtro.test("")&&pasos<40)throw Error("Faltan pasos "+id)
 if(filtro.test("")&&parejas!=28)throw Error('Faltan parejas de '+id)
 console.log(id,pasos,'con paso',n,'fotogramas',parejas,'parejas',...Object.entries(peores).map(([k,[x,n]])=>k+'='+x.toFixed(2)+'/'+n))
}
console.log(fallos,'combinaciones de persona y movimiento con incidencias')
if(fallos)process.exitCode=1
