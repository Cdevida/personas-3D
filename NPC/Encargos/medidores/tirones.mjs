import {pathToFileURL} from 'node:url';
const B=new URL('../../Cuerpo/',import.meta.url).href;
const {Cuerpo}=await import(B+'cuerpo.mjs'),{carga}=await import(B+'datos.mjs');
const dt=1/60,pct=(a,p)=>{a=[...a].sort((x,y)=>x-y);return a[Math.floor(a.length*p)]??0};
for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
  const datos=carga(id);
  for(const [n,clip,o] of [['andar','andar',{modo:'andar',ruta:[{x:0,z:12}]}],['correr','correr',{modo:'correr',ruta:[{x:0,z:28}]}]]){
    const c=new Cuerpo(datos,{semilla:5}),k=c.clips?.[clip]??datos.clips[clip];
    const q=c.q.map(v=>v.slice()),pel=c.pel.slice(),P=[],cr=[];
    const d=k.segundos??k.tiempos.at(-1);
    for(let t=0;t<d*2;t+=dt){c.muestra(k,t%d,q,pel);cr.push(pel[1]);}
    const yb=[],ba=[]; let arr=0,tot=0,ant=[null,null],peor=[0,0];
    for(let i=0;i<400;i++){c.paso(dt,o);yb.push(c.pel[1]);ba.push(c.baja?.x??0);
      c.puntas.forEach((p,j)=>{if(p.y<c.alturaPunta+.012&&i>90){tot++;if(ant[j]){const v=Math.hypot(p.x-ant[j].x,p.z-ant[j].z)/dt;if(v>.08&&v<1)arr++;}ant[j]={x:p.x,z:p.z};}else ant[j]=null;});}
    const ac=a=>a.slice(2).map((v,i)=>Math.abs(v-2*a[i+1]+a[i])/dt/dt);
    const A=ac(yb).slice(60,300),C=ac(cr),D=ac(ba).slice(60,300);
    console.log(id.padEnd(17),n.padEnd(7),`cadera p95/máx: motor ${pct(A,.95).toFixed(1)}/${Math.max(...A).toFixed(1)} · captura ${pct(C,.95).toFixed(1)}/${Math.max(...C).toFixed(1)} · corrección «baja» ${pct(D,.95).toFixed(1)}/${Math.max(...D).toFixed(1)} m/s² · arrastre lento ${(100*arr/tot).toFixed(1)} % de las muestras bajas`);
  }}
