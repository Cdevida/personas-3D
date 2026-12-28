import {vertice,deformado} from '../../Cuerpo/malla.mjs'
import {relativo,por,menos,cruz,punto,norma,mas,lim} from './motor.mjs'
// Distancias en mm. Banda de distancia exacta a los triángulos y signo por barrido.
export function arma(x,y,z){
 const caja=(ancho,alto,fondo,h,f)=>Math.max(Math.abs(x)-ancho,Math.abs(y-h)-alto,Math.abs(z-f)-fondo)
 return Math.min(Math.max(Math.hypot(x,z)-14,Math.abs(y+8)-58.5),caja(15.5,14.5,90.5,79,47),caja(14,9,68.5,57,32),caja(5.5,2,23,17,34),caja(5.5,15.5,2,33,55),caja(16,4.5,19,-67,0))
}
export function superficie(d,w,o,paso=1.5){
 const n=Math.ceil(220/paso),nn=n*n,dist=new Float32Array(nn*n).fill(100),interior=new Int16Array(nn*n)
 const escala=a=>por(mas(por(relativo(o,a),1000),[105,106,98]),1/paso)
 for(const parte of d.malla.partes){
  const t=parte.triangulos,cache=new Map()
  function pos(i){
   if(!cache.has(i))cache.set(i,escala(deformado(vertice(d.malla,parte,i),w)))
   return cache.get(i)
  }
  for(let k=0;k<t.length;k+=3){
   const i=t[k],j=t[k+1],h=t[k+2]
   if(![i,j,h].some(v=>parte.j[4*v]>=13&&parte.j[4*v]<=28))continue
   const a=pos(i),b=pos(j),c=pos(h),u=menos(b,a),v=menos(c,a),e=menos(c,b)
   const normal=norma(cruz(u,v)),D=punto(normal,a)
   const lados=[cruz(normal,u),cruz(normal,e),cruz(v,normal)]
   const [x0,y0,z0]=a.map((q,r)=>Math.max(0,Math.ceil(Math.min(q,b[r],c[r])-10/paso)))
   const [x1,y1,z1]=a.map((q,r)=>Math.min(n-1,Math.floor(Math.max(q,b[r],c[r])+10/paso)))
   function arista(x,y,z,A,B){
    const l=lim(((x-A[0])*B[0]+(y-A[1])*B[1]+(z-A[2])*B[2])/punto(B,B),0,1)
    return (x-A[0]-l*B[0])**2+(y-A[1]-l*B[1])**2+(z-A[2]-l*B[2])**2
   }
   const [r,s,tres]=lados,ra=punto(r,a),sb=punto(s,b),ta=punto(tres,a)
   for(let z=z0;z<=z1;z++)for(let y=y0;y<=y1;y++){
    const f=z*nn+y*n,pl=D-normal[1]*y-normal[2]*z
    const l=ra-r[1]*y-r[2]*z,m=sb-s[1]*y-s[2]*z,q=ta-tres[1]*y-tres[2]*z
    const x=pl/normal[0]
    if(x>=0&&x<n-1&&r[0]*x>=l&&s[0]*x>=m&&tres[0]*x>=q)interior[f+Math.ceil(x)]+=Math.sign(normal[0])
    for(let X=x0;X<=x1;X++){
     const altura=(normal[0]*X-pl)**2
     if(altura>=dist[f+X])continue
     let minimo=Infinity
     if(r[0]*X<l)minimo=arista(X,y,z,a,u)
     if(s[0]*X<m)minimo=Math.min(minimo,arista(X,y,z,b,e))
     if(tres[0]*X<q)minimo=Math.min(minimo,arista(X,y,z,a,v))
     dist[f+X]=Math.min(dist[f+X],minimo===Infinity?altura:minimo)
    }
   }
  }
 }
 for(let i=0;i<dist.length;i+=n){
  let suma=0
  // Desde el lado libre, para evitar el borde abierto de la muñeca derecha.
  for(let x=n-1;x>=0;x--){
   const j=i+x
   dist[j]=(suma?-1:1)*Math.sqrt(dist[j])*paso
   suma+=interior[j]
  }
 }
 return function mide(x,y,z,solo=false){
  const objeto=solo?Math.max(Math.hypot(x,z)-14,Math.abs(y+8)-58.5):arma(x,y,z)
  x=(x+105)/paso;y=(y+106)/paso;z=(z+98)/paso
  if(x<0||y<0||z<0||x>=n-1||y>=n-1||z>=n-1)return Math.min(10, objeto)
  const i=x|0,j=y|0,k=z|0,a=k*nn+j*n+i,b=a+nn
  x-=i;y-=j;z-=k
  return Math.min(objeto,(1-z)*((1-y)*((1-x)*dist[a]+x*dist[a+1])+y*((1-x)*dist[a+n]+x*dist[a+n+1]))+z*((1-y)*((1-x)*dist[b]+x*dist[b+1])+y*((1-x)*dist[b+n]+x*dist[b+n+1])))
 }
}
