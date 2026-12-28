// Diferencias segundas a 60 Hz. La referencia conserva los fotogramas de la captura.
import {Cuerpo} from './cuerpo.mjs';

const dt=1/60;
function aceleracion(y){
  const a=y.slice(2).map((v,i)=>Math.abs(v-2*y[i+1]+y[i])/(dt*dt)).sort((a,b)=>a-b);
  return [a[Math.floor(a.length*.95)],a.at(-1)];
}
export function referencia(datos,nombre,tiempo){
  const c=new Cuerpo(datos), clip=datos.clips[nombre], y=[], cabeza=[];
  for(let t=0;t<(tiempo??2*clip.segundos);t+=dt){
    c.muestra(clip,t%clip.segundos,c.q,c.pel);
    c.fk(0,c.b.Head+1);
    y.push(c.pel[1]); cabeza.push(c.w[c.b.Head].p[1]);
  }
  return {y,cadera:aceleracion(y),cabeza:aceleracion(cabeza)};
}

export function seguimiento(){
  const y=[], cabeza=[], anteriores=[];
  let bajas=0, arrastres=0, topes=0, fases=0, fase, holgura=1;
  function toma(c){
    y.push(c.pel[1]); cabeza.push(c.w[c.b.Head].p[1]);
    if(fase!=null && c.fase-fase<.1) fases+=Math.max(0,c.fase-fase);
    fase=c.fase;
    if(c.pies.some(f=>f.tope)) topes++;
    for(const f of c.pies){
      const h=c.w[c.b[f.l+' Thigh']].p, p=c.w[c.b[f.l+' Foot']].p;
      holgura=Math.min(holgura,1-Math.hypot(h[0]-p[0],h[1]-p[1],h[2]-p[2])/(c.pierna[0]+c.pierna[1]));
    }
    // Dos muestras consecutivas bajas y desplazamiento real en el plano del suelo.
    c.puntas.forEach((p,j)=>{
      const q=anteriores[j];
      if(p.y<c.alturaPunta+.012){
        if(c.v>.02 || q?.movia){
          bajas++;
          if(q){
            const v=Math.hypot(p.x-q.x,p.z-q.z)/dt;
            if(v>.08 && v<1) arrastres++;
          }
        }
        anteriores[j]={x:p.x,z:p.z,movia:c.v>.02};
      }else anteriores[j]=null;
    });
  }
  function medidas(){
    return {y,cadera:aceleracion(y),cabeza:aceleracion(cabeza),arrastres,bajas,topes,fases,holgura};
  }
  return {toma,medidas};
}
