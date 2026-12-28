import {readFileSync} from 'node:fs'
import {qpor as mul, qrota as rot,qeje,mas,menos,largo,por,GRADO,qmezcla,lim} from '../../Cuerpo/mates.mjs'
export const X=[1,0,0],Y=[0,1,0],Z=[0,0,1],I=[0,0,0,1]
export const rx=a=>qeje(X,a),ry=a=>qeje(Y,a),rz=a=>qeje(Z,a)
export const entre=(a,b,f)=>mas(a,menos(b,a),f)
export function lee(id){
 const [cab,datos]=readFileSync('../Taller/capturas-accion/'+id+'.bvh','utf8').split(/Frame Time:.*\n/)
 const huesos=[],pila=[]
 let h
 for(let linea of cab.trim().split('\n')){
  const [k,v,y,z]=linea.trim().split(/\s+/)
  if(['ROOT','JOINT','End'].includes(k)){
   h={nombre:v,padre:pila.at(-1)}
   pila.push(h)
   if(k!='End')huesos.push(h)
  }else if(k=='OFFSET')h.t=[+v,+y,+z]
  else if(k=='}')pila.pop()
 }
 const filas=datos.trim().split('\n')
 function pose(f){
  f=lim(f,0,filas.length-1)
  const a=filas[Math.floor(f)].trim().split(/\s+/).map(Number),b=filas[Math.ceil(f)].trim().split(/\s+/).map(Number),r={}
  let j=3
  for(const h of huesos){
   const giro=v=>mul(rz(v[j]*GRADO),mul(ry(v[j+1]*GRADO),rx(v[j+2]*GRADO)))
   let q=qmezcla(giro(a),giro(b),f%1),p=entre(a,b,f%1)
   if(h.padre){const padre=r[h.padre.nombre];p=mas(padre.p,rot(padre.q,h.t));q=mul(padre.q,q)}
   r[h.nombre]={p,q};j+=3
  }
  return r
 }
 return {pose,n:filas.length}
}
if(import.meta.main)for(const id of process.argv.slice(2)){
 const {pose,n}=lee(id),a=[]
 for(let i=1;i<n;i+=4)a.push(pose(i))
 const escala=.81/largo(menos(pose(0).LeftUpLeg.p,pose(0).LeftFoot.p))
 console.log(id,n,'altura cada 40',a.filter((_,i)=>!(i%10)).map(p=>Math.round(p.Hips.p[1]*escala*10)).join(' '))
 for(const k of ['RightHand','LeftHand','RightFoot','LeftFoot']){
 const v=a.map((p,i)=>largo(menos(p[k].p,a[Math.max(i-1,0)][k].p))*30*escala)
 console.log(k,v.map((x,i)=>[i*4+1,x,a[i][k].p[1]*escala]).filter(([f,x],i)=>x>=Math.max(...v.slice(Math.max(0,i-5),i+6))).sort((a,b)=>b[1]-a[1]).slice(0,5).map(([f,x,y])=>f+'/'+x.toFixed(1)+'/'+y.toFixed(1)).join(' '))
 }
}
