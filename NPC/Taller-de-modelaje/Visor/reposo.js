// Lleva un GLB a la postura base común de los cuerpos HM08. Los movimientos se guardan como giros desde esa postura:
// si el cuerpo se exportó con las manos o los codos en otra, la diferencia se arrastraría a todos los gestos.
export const por=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
export const gira=(q,v)=>{const[x,y,z,w]=q,a=2*(y*v[2]-z*v[1]),b=2*(z*v[0]-x*v[2]),c=2*(x*v[1]-y*v[0]);return[v[0]+w*a+y*c-z*b,v[1]+w*b+z*a-x*c,v[2]+w*c+x*b-y*a]};
const inv=q=>[-q[0],-q[1],-q[2],q[3]];
export function aReposo(buf,comun){
  const v=new DataView(buf),n=v.getUint32(12,true),g=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,n))),bin=buf.slice(28+n),js=g.skins[0].joints,padre=new Map();
  g.nodes.forEach((x,i)=>x.children?.forEach(c=>padre.set(c,i)));
  const mundo=()=>{const m=new Map(),f=i=>{if(m.has(i))return m.get(i);const x=g.nodes[i],t=x.translation??[0,0,0],q=x.rotation??[0,0,0,1],p=js.includes(padre.get(i))?f(padre.get(i)):null,s=p?{q:por(p.q,q),p:gira(p.q,t).map((a,k)=>a+p.p[k])}:{q,p:t};m.set(i,s);return s};return js.map(f)};
  const antes=mundo();let cambio=0;
  for(const i of js){const x=g.nodes[i],q=comun[x.name];if(!q)continue;const o=x.rotation??[0,0,0,1];cambio=Math.max(cambio,1-Math.abs(o.reduce((s,a,k)=>s+a*q[k],0)));x.rotation=q}
  if(cambio<2e-4)return buf;
  const luego=mundo(),M=js.map((_,j)=>{const q=por(luego[j].q,inv(antes[j].q)),r=gira(q,antes[j].p);return{q,t:luego[j].p.map((a,k)=>a-r[k])}});
  const T={5121:Uint8Array,5123:Uint16Array,5126:Float32Array},ver=i=>{const a=g.accessors[i],b=g.bufferViews[a.bufferView];return new T[a.componentType](bin,(b.byteOffset??0)+(a.byteOffset??0),a.count*{VEC3:3,VEC4:4,MAT4:16}[a.type])};
  const hecho=new Set;let suelo=Infinity,sueloAntes=Infinity;const pos=[];
  for(const m of g.meshes)for(const{attributes:a}of m.primitives){if(a.JOINTS_0==null||hecho.has(a.POSITION))continue;hecho.add(a.POSITION);
    const p=ver(a.POSITION),j=ver(a.JOINTS_0),w=ver(a.WEIGHTS_0);pos.push(p);
    for(let i=0;i<p.length/3;i++){const o=[p[3*i],p[3*i+1],p[3*i+2]],s=[0,0,0];let S=0;sueloAntes=Math.min(sueloAntes,o[1]);
      for(let k=0;k<4;k++){const u=w[4*i+k];if(!u)continue;const{q,t}=M[j[4*i+k]],r=gira(q,o);for(let l=0;l<3;l++)s[l]+=u*(r[l]+t[l]);S+=u}
      if(S)p.set(s.map(x=>x/S),3*i);suelo=Math.min(suelo,p[3*i+1])}}
  // Los pies vuelven a la altura que tenían.
  const dy=sueloAntes-suelo,raiz=g.nodes[js.find(i=>!js.includes(padre.get(i)))];
  raiz.translation=[raiz.translation[0],raiz.translation[1]+dy,raiz.translation[2]];for(const p of pos)for(let i=1;i<p.length;i+=3)p[i]+=dy;
  if(g.skins[0].inverseBindMatrices!=null){const I=ver(g.skins[0].inverseBindMatrices);mundo().forEach((h,j)=>{const q=inv(h.q),c=[[1,0,0],[0,1,0],[0,0,1]].map(e=>gira(q,e)),t=gira(q,h.p.map(x=>-x));I.set([...c[0],0,...c[1],0,...c[2],0,...t,1],16*j)})}
  let J=new TextEncoder().encode(JSON.stringify(g));const L=Math.ceil(J.length/4)*4,sale=new Uint8Array(28+L+bin.byteLength),d=new DataView(sale.buffer);
  sale.fill(32,20,20+L);sale.set(J,20);sale.set(new Uint8Array(bin),28+L);
  [0x46546c67,2,sale.length,L,0x4e4f534a].forEach((x,k)=>d.setUint32(4*k,x,true));d.setUint32(20+L,bin.byteLength,true);d.setUint32(24+L,0x4e4942,true);
  return sale.buffer}

