// Cuánto se mueve de verdad cada toma de acción: recorrido de pies y cadera, giro de cadera y parecido entre él y ella.
import {readFileSync} from 'node:fs'
import {carga,clips} from '../../Accion/accion.mjs'
import {Cuerpo,leeGlb} from '../../Cuerpo/cuerpo.mjs'
const aqui=new URL('../../',import.meta.url),lee=u=>{const b=readFileSync(new URL(u,aqui));return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}
carga(lee('Accion/Movimientos-accion.bin'))
const G=['Policia_Mateo','Policia_Lucia'].map(id=>{const d=leeGlb(lee(`Personajes/${id}/${id}_LOD0.glb`));return {d,m:new Cuerpo(d,{semilla:1}),c:clips(d.sexo,d.id)}})
const l=v=>Math.hypot(...v),cm=x=>(x*100).toFixed(0).padStart(4)
for(const n of Object.keys(G[0].c)){
  const r=G.map(({m,c})=>{const k=c[n],T=k.tiempos.at(-1),o=[];for(let t=0;t<T;t+=1/60){m.muestra(k,t,m.q,m.pel);m.fk();const p=h=>[...m.w[m.b[h]].p],a=p('L Thigh'),b=p('R Thigh');o.push({i:p('L Foot'),d:p('R Foot'),c:[...m.pel],y:Math.atan2(a[0]-b[0],a[2]-b[2]),s:m.q.flatMap?.(x=>[...x])})}
    const ext=f=>Math.max(...[0,1,2].map(e=>Math.max(...o.map(x=>f(x)[e]))-Math.min(...o.map(x=>f(x)[e])))),y=o.map(x=>x.y);let u=0,mn=0,mx=0;for(let i=1;i<y.length;i++){let e=y[i]-y[i-1];e-=2*Math.PI*Math.round(e/2/Math.PI);u+=e;mn=Math.min(mn,u);mx=Math.max(mx,u)}
    return {T,i:ext(x=>x.i),d:ext(x=>x.d),c:ext(x=>x.c),g:(mx-mn)*57.3,o}})
  const q=Array.from({length:20},(_,i)=>{const a=r[0].o[Math.floor(i*r[0].o.length/20)].s,b=r[1].o[Math.floor(i*r[1].o.length/20)].s;let s=0,k=0;for(let j=0;j<a.length;j+=4){const e=Math.abs(a[j]*b[j]+a[j+1]*b[j+1]+a[j+2]*b[j+2]+a[j+3]*b[j+3]);s+=2*Math.acos(Math.min(1,e))*57.3;k++}return s/k}).reduce((a,b)=>a+b)/20
  console.log(n.padEnd(24),r[0].T.toFixed(1)+'s','pies cm',cm(r[0].i),cm(r[0].d),'cadera cm',cm(r[0].c),'giro',r[0].g.toFixed(0).padStart(3)+'°','él/ella',q.toFixed(1)+'°')
}
