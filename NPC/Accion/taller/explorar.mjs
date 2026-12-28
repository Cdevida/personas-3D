import {lee} from './cmu.mjs'
import {largo,menos,rot,inv,por,ry,punto,Z,norma} from './motor.mjs'
for(const arg of process.argv.slice(2)){
 const [id,h='RightHand',desde,hasta,cada]=arg.split(':')
 const {pose,n}=lee(id),s=.812/largo(menos(pose(0).LeftUpLeg.p,pose(0).LeftFoot.p))
 const a=Array.from({length:Math.floor(n/3)},(_,i)=>pose(1+i*3)),m=a.length
 const ang=q=>{const [x,y,z]=rot(q,Z);return Math.round(Math.atan2(x,z)*57.3)}
 const v=a.map((r,i)=>largo(menos(r[h].p,a[Math.max(0,i-1)][h].p))*40*s)
 console.log(id,n,h)
 for(let i=1;i<m;i++){
  const f=i*3+1
  if(desde?(f<+desde||f>+hasta||i%(+cada||5)):v[i]<3||v[i]<Math.max(...v.slice(Math.max(0,i-11),i+12)))continue
  const p=a[i],pre=a[Math.max(0,i-23)],post=a[Math.min(m-1,i+15)]
  const cm=x=>Math.round(x*100*s)
  const dif=(k,o=pre)=>cm(largo(menos(post[k].p,o[k].p)))
  const vec=menos(p[h].p,p.Hips.p),c=menos(p[h].p,p[h.replace('Hand','Arm')]?.p||p.Hips.p)
  console.log(f,v[i].toFixed(1),[dif('RightFoot'),dif('LeftFoot'),dif('Hips')].join('/'),[ang(p.Hips.q),ang(p.Spine1.q),ang(p.Head.q)].join('/'),[...vec.map(cm),cm(largo(c))].join('/'),[...p.Hips.p.map(cm),cm(p.RightFoot.p[1]),cm(p.LeftFoot.p[1])].join('/'))
 }
}
