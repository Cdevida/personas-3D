import {vertice,deformado} from '../../Cuerpo/malla.mjs'
import {relativo,por,lim} from './motor.mjs'
import {nombres,union,referencia} from './izquierda.mjs'
import {arma} from './volumen.mjs'
// Comprobación independiente sobre triángulos deformados de cada fotograma.
// Se recorre una jerarquía de cajas para la distancia y para el rayo de signo.
export function preparaDerecha(d){
 const puntos=[],triangulos=[]
 for(const parte of d.malla.partes){
  const indices=new Map()
  function indice(i){
   if(!indices.has(i))indices.set(i,puntos.push(vertice(d.malla,parte,i))-1)
   return indices.get(i)
  }
  const t=parte.triangulos
  for(let k=0;k<t.length;k+=3){
   const terna=[t[k],t[k+1],t[k+2]]
   if(terna.some(i=>parte.j[4*i]>=13&&parte.j[4*i]<=28))triangulos.push(terna.map(indice))
  }
 }
 function divide(lista,nivel){
  if(lista.length<=6)return {lista}
  const eje=nivel%3
  lista.sort((a,b)=>puntos[a[0]].p[eje]-puntos[b[0]].p[eje])
  const m=lista.length>>1
  return {a:divide(lista.slice(0,m),nivel+1),b:divide(lista.slice(m),nivel+1)}
 }
 const raiz=divide(triangulos,0)
 let p
 function actualiza(r){
  if(r.lista){
   r.x=r.y=r.z=Infinity;r.X=r.Y=r.Z=-Infinity
   for(const t of r.lista)for(const i of t){
    const v=p[i]
    r.x=Math.min(r.x,v[0]);r.y=Math.min(r.y,v[1]);r.z=Math.min(r.z,v[2])
    r.X=Math.max(r.X,v[0]);r.Y=Math.max(r.Y,v[1]);r.Z=Math.max(r.Z,v[2])
   }
  }else{
   const {a,b}=r;actualiza(a);actualiza(b)
   r.x=Math.min(a.x,b.x);r.y=Math.min(a.y,b.y);r.z=Math.min(a.z,b.z)
   r.X=Math.max(a.X,b.X);r.Y=Math.max(a.Y,b.Y);r.Z=Math.max(a.Z,b.Z)
  }
 }
 let x,y,z,suma,minimo
 function arista(a,b){
  const u=b[0]-a[0],v=b[1]-a[1],w=b[2]-a[2]
  const h=x-a[0],k=y-a[1],l=z-a[2],t=lim((u*h+v*k+w*l)/(u*u+v*v+w*w||1),0,1)
  return (h-u*t)**2+(k-v*t)**2+(l-w*t)**2
 }
 function comprueba(a,b,c,distancia){
  const i=x-a[0],j=y-a[1],k=z-a[2]
  const u=b[0]-a[0],v=b[1]-a[1],w=b[2]-a[2]
  const U=c[0]-a[0],V=c[1]-a[1],W=c[2]-a[2]
  const A=v*W-w*V,B=w*U-u*W,C=u*V-v*U
  const h=A*i+B*j+C*k
  if(h*A<0){
   const s=(j*W-k*V)/A,t=(k*v-j*w)/A
   if(s>=0&&t>=0&&s+t<1)suma+=Math.sign(A)
  }
  if(!distancia)return
  const n=A*A+B*B+C*C
  if(h*h>=minimo*n||n<1e-14)return
  const s=(j*W-k*V)*A+(k*U-i*W)*B+(i*V-j*U)*C
  const t=(v*k-w*j)*A+(w*i-u*k)*B+(u*j-v*i)*C
  minimo=s>=0&&t>=0&&s+t<=n?h*h/n:Math.min(minimo,arista(a,b),arista(b,c),arista(c,a))
 }
 function visita(r){
  const d=Math.max(r.x-x,0,x-r.X)**2+Math.max(r.y-y,0,y-r.Y)**2+Math.max(r.z-z,0,z-r.Z)**2
  if(d>=minimo&&(x>r.X||y<r.y||y>r.Y||z<r.z||z>r.Z))return
  if(r.lista)for(const t of r.lista)comprueba(p[t[0]],p[t[1]],p[t[2]],d<minimo)
  else{visita(r.a);visita(r.b)}
 }
 function distancia(v){
  x=v[0];y=v[1];z=v[2];suma=0;minimo=100;visita(raiz)
  return (suma?-1:1)*Math.sqrt(minimo)
 }
 return (w,o)=>{
  p=puntos.map(v=>por(relativo(o,deformado(v,w)),1000))
  actualiza(raiz)
  return distancia
 }
}
export function pruebaIzquierda(d,serie,filtro=/.*/){
 const mide=preparaDerecha(d)
 let fallos=0
 for(const n of nombres.filter(k=>filtro.test(k))){
  const c=serie[n],maximos=Array(6).fill(-Infinity)
  let peor=0,transicion=0,caso='',casoT='',cantidad=0
  for(let i=0;i<c.n;i++){
   const peso=union(n,i/(c.n-1))
   if(!peso)continue
   const {w,o}=referencia(d,c,i),mano=mide(w,o)
   if(peso===1)cantidad++
   for(let j=36;j<=51;j++){
    let minimo=Infinity
    for(const v of d.vertices[j]){
     const p=por(relativo(o,deformado(v,w)),1000),m=mano(p),t=Math.min(m,arma(...p))
     if(peso===1&&t<peor){peor=t;caso=i+'/'+j}
     if(peso<1&&t<transicion){transicion=t;casoT=i+'/'+j}
     if(j%3==0&&(j==36||v.pesos[0].v[0]*1000>(j==39?19:j==51?11:15)))
      minimo=Math.min(minimo,m,Math.max(Math.hypot(p[0],p[2])-14,Math.abs(p[1]+8)-58.5))
    }
    if(j%3==0&&peso===1)maximos[(j-36)/3]=Math.max(maximos[(j-36)/3],minimo)
   }
  }
  console.log(d.id,n,cantidad,'palma y yemas en mm',maximos.map(x=>x.toFixed(2)).join(' '),'hundimiento',(-peor).toFixed(2),caso,'transición',(-transicion).toFixed(2),casoT)
  if(!cantidad||Math.max(...maximos)>=4||peor< -3||transicion< -3)fallos++
 }
 return fallos
}
