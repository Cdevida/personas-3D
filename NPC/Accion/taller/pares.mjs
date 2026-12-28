import {mas,menos,rot,ry,puntoEn,lim} from './motor.mjs'
import {superficiePar} from './superficies.mjs'
import {posicion} from './medidas.mjs'
// Dos referencias locales. La segunda se gira antes de calcular el desplazamiento.
export function puntos(a,b,nombre,impacto){
 const w=b.w
 const A=impacto?.punto
 switch(nombre){
 case 'golpe_en_la_cara':return [A,mas(w[5].p,[0,.01,.124])]
 case 'bloquear_arriba':{
  const c=w[35].p,d=w[36].p
  return [A,mas(mas(c,menos(d,c),lim((A[1]-c[1])/(d[1]-c[1]),0,1)),[0,0,.048])]
 }
 case 'golpe_en_el_cuerpo':case 'tambalearse':{
  const c=w[1].p,d=mas(w[4].p,[0,.029,0])
  return [A,mas(mas(c,menos(d,c),lim((A[1]-c[1])/(d[1]-c[1]),0,1)),[nombre=='tambalearse'?.112:0,0,.146])]
 }
 case 'parar_con_el_bate':{
  const bate=posicion(w,b.objetos[0]),dir=rot(bate.q,[0,1,0])
  return [A,mas(mas(bate.p,dir,lim((A[1]-bate.p[1])/dir[1],0,.625)),[0,0,.049])]
 }
 case 'ser_esposado':return [a.w[13].p,mas(w[13].p,[0,0,-.055])]
 case 'soltarse_de_un_agarre':return [puntoEn(a.w[13],[.066,.022,0]),w[36].p]
 }
}
export function parejas(tabla,d,segunda=tabla,otro=d,solo){
 for(const [accion,reaccion,t,u] of [
 ['directo_derecho','golpe_en_la_cara',0,.29],['directo_derecho','bloquear_arriba',0,.416],
 ['patada_frontal','golpe_en_el_cuerpo',0,.29],['empujon','tambalearse',0,.292],
 ['agarrar_y_tirar','soltarse_de_un_agarre',.35,.35],['reducir_y_esposar','ser_esposado',.83,.83],
 ['batazo_lateral','parar_con_el_bate',0,.426]]){
 if(solo&&reaccion!==solo)continue
 const a=tabla[accion],b=segunda[reaccion]
 const inicial=Math.round(t?t*(a.n-1):a.impacto.instante*60)
 let giro=reaccion=='ser_esposado'?0:Math.PI
 let x,z,vertices,j,i,verticesIzq
 if(reaccion==='tambalearse'){
  // Centrar el esternón entre ambas palmas y ajustar el rumbo al plano del contacto.
  ajuste:for(const avance of !d.m&&otro.m?[8,6,4,2,0]:[0,2,4,6,8,10,-2]){
   i=inicial+avance
   const w=a.f[i].w,D=puntoEn(w[13],[.064,.024,0]),L=puntoEn(w[36],[.064,.024,0])
   const centro=mas(D,menos(L,D),.5)
   for(const paso of [0,-4,4,-8,8,12,-12]){
    j=Math.round(u*(b.n-1))+paso
    for(const lado of [0,.025,-.025,.049,-.049])for(const angulo of [0,.134,-.134,.256,-.256]){
     giro=Math.PI+Math.atan2(D[2]-L[2],L[0]-D[0])-.137*Math.sin(j*10/(b.n-1))+angulo
     x=centro[0]-rot(ry(giro),mas(b.f[j].w[3].p,[0,0,.135]))[0]+lado
     const mide=(k,h)=>superficiePar(d,reaccion,a.f[i+k],b.f[j+k],x,giro,otro,h)
     const der=mide(0,false),izq=mide(0,true)
     if(!der.refs||!izq.refs||Math.abs(der.z-izq.z)>.034)continue
     const tope=Math.min(der.z,izq.z)+.035
     let sep=Math.max(der.z,izq.z)+.002
     for(const k of [3,6,1,2,4,5,-1,-2]){
      sep=Math.max(sep,mide(k,false).z+.002,mide(k,true).z+.002)
      if(sep>tope)break
     }
     if(sep<=tope){z=sep;vertices=der.refs;verticesIzq=izq.refs;break ajuste}
    }
   }
  }
 }else{
 // En parejas de estaturas diferentes, buscar en la fase de respuesta sin mover el ataque.
 busca: for(const variacion of /soltarse|esposado/.test(reaccion)?[0,-3,-5,-8,2,4,7]:[0])
 for(const lado of reaccion=="parar_con_el_bate"?[0]:[0,-.041,.041,-.078,.078])
 for(const paso of [0,-1,1,-2,2,-3,3,-4,4,-6,6,-9,9,-12,12,-16,16,-20,20]){
  i=inicial+variacion
  j=Math.round(u*(b.n-1))+paso;if(j<2||j+6>=b.n)continue
  const [A,B]=puntos(a.f[i],b.f[j],reaccion,a.impacto)
  const offset=menos(A,rot(ry(giro),B))
  x=offset[0]+lado
  if(reaccion=='parar_con_el_bate'){
   if(Math.abs(offset[1])<.038){z=offset[2]+.005;break busca}
   continue
  }
  const contacto=superficiePar(d,reaccion,a.f[i],b.f[j],x,giro,otro)
  if(!contacto.refs)continue
  let distancia=contacto.z+.002
  for(let k=-2;k<=6;k++){
   const muestra=superficiePar(d,reaccion,a.f[i+k],b.f[j+k],x,giro,otro)
   distancia=Math.max(distancia,muestra.z+.001)
   if(distancia-contacto.z>.035)break
  }
  if(distancia-contacto.z<=.035){vertices=contacto.refs;z=distancia;break busca}
 }
 }
 if(z==null)throw Error("Falta el contacto de "+d.id+" con "+otro.id+" en "+reaccion)
 const dato={nombre:reaccion,con:otro.id,vertices,verticesIzq,x,z,giro,distancia:Math.hypot(x,z),desfase:(i-j)/60,instante:i/60}
 a.pareja.push(dato)
 b.pareja.push({...dato,con:d.id,vertices:vertices?.slice().reverse(),nombre:accion,x:rot(ry(-giro),[-x,0,-z])[0],z:rot(ry(-giro),[-x,0,-z])[2],giro:-giro,desfase:-dato.desfase,instante:j/60})
 }
}
