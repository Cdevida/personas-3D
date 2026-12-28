import {minimiza} from './izquierda.mjs'
import {deformado} from '../../Cuerpo/malla.mjs'
import {mas,menos,punto,por,cruz,rot,mul,inv,puntoEn,X,Y,Z,rx,ry,rz} from './motor.mjs'
// En el enganche y la suelta se mantiene libre el recorrido de los dedos.
export function despeja(d,vertices,mide,f,q,anterior){
 const enlaces=d.huesos.map(h=>por(h.t,1000)),origen=q.slice()
 const indices=[35,36,37,40,43,46,49],ejes=[]
 const inicial=[...Array(21)].map(()=>0)
 const escala=[290,290,290,115,115,115,100,100,100,...Array(12).fill(60)]
 function pose(x){
  for(let j=35;j<=51;j++){
   const h=f[d.huesos[j].padre],k=indices.indexOf(j)*3
   let r=origen[j]
   if(k>=0){
    r=mul(r,rx(x[k]/escala[k]));ejes[k]=rot(mul(h.q,r),X)
    r=mul(r,ry(x[k+1]/escala[k+1]));ejes[k+1]=rot(mul(h.q,r),Y)
    r=mul(r,rz(x[k+2]/escala[k+2]));ejes[k+2]=rot(mul(h.q,r),Z)
   }
   q[j]=r
   f[j]={p:j===35?f[35].p:puntoEn(h,enlaces[j]),q:mul(h.q,r)}
  }
 }
 function coste(x,peso,paso){
  pose(x)
  let coste=0
  const g=x.map((v,k)=>{
   const a=k<3?1.3:k<6?.63:1.04,b=anterior?v-anterior[k]:0
   coste+=.5*(a*v*v+.64*b*b)
   return a*v+.64*b
  })
  for(let i=0;i<vertices.length;i+=paso){
   const v=vertices[i],p=deformado(v,f),t=mide(...p)+.12
   if(t>=0)continue
   const [a,b,c]=p,h=.27
   const F=por([mide(a+h,b,c)-mide(a-h,b,c),mide(a,b+h,c)-mide(a,b-h,c),mide(a,b,c+h)-mide(a,b,c-h)],peso*t/(2*h))
   coste+=.5*peso*t*t
   for(let j=v.j;j>=35;j=d.huesos[j].padre){
    const k=indices.indexOf(j)*3
    if(k<0)continue
    const M=cruz(menos(p,f[j].p),F)
    for(let l=k;l<k+3;l++)g[l]+=punto(ejes[l],M)/escala[l]
   }
  }
  return {coste,g}
 }
 let x=anterior?anterior.map(t=>.75*t):inicial
 for(const [peso,paso,n] of [[4,4,12],[26,1,16]])x=minimiza(x,z=>coste(z,peso,paso),n)
 pose(x)
 return x
}
