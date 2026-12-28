// Metros. El origen del bate está bajo la mano alta.
function piezas(T){
 const grupo=new T.Group()
 function pieza(geometria,color,x,y,z,metal=.12){
  const m=new T.Mesh(geometria,new T.MeshStandardMaterial({color,metalness:metal,roughness:.48}))
  m.position.set(x,y,z);m.castShadow=m.receiveShadow=true
  grupo.add(m);return m
 }
 const caja=(ancho,alto,fondo,...resto)=>pieza(new T.BoxGeometry(ancho,alto,fondo),...resto)
 const tubo=(r,h,...resto)=>pieza(new T.CylinderGeometry(r,r,h,32),...resto)
 return {grupo,pieza,caja,tubo}
}
export function bate(T){
 const {grupo,pieza,tubo}=piezas(T)
 const perfil=[[0,-.17],[.019,-.17],[.023,-.166],[.023,-.157],[.014,-.15],[.014,.1],[.016,.19],[.03,.46],[.033,.51],[.033,.648],[.031,.656],[.026,.662],[.018,.664],[.015,.658],[0,.656]]
 pieza(new T.LatheGeometry(perfil.map(a=>new T.Vector2(...a)),36),0xc48448,0,0,0,0)
 tubo(.014,.232,0x382823,0,-.035,0)
 for(let i=0;i<18;i++)tubo(.0141,.0013,0x664a37,0,-.145+i*.013,0).rotation.z=.085
 for(const y of [.103,.116,.545])tubo(y>.5?.0331:.0146,.005,0x733727,0,y,0)
 return grupo
}
export function valla(T){
 const {grupo,tubo,caja}=piezas(T)
 for(const x of [-1.12,1.12]){
  caja(.065,.95,.065,0x365457,x,.475,0,.62)
  caja(.13,.018,.28,0x243b40,x,.009,0)
 }
 for(let i=-9;i<=9;i++)tubo(.012,.795,0x547679,i*.11,.547,0,.65)
 caja(2.24,.043,.039,0x426369,0,.145,0)
 caja(2.37,.06,.098,0x33716f,0,.97,0,.55)
 return grupo
}
export function muro(T){
 const {grupo,caja}=piezas(T)
 caja(3,1.92,.74,0x897b6d,0,.96,0)
 for(let i=0;i<4;i++)caja(.748,.08,.78,0xb6aca0,(i-1.5)*.75,1.96,0)
 for(let i=1;i<=7;i++)caja(3,.006,.743,0x6d635b,0,.24*i,0)
 return grupo
}
export function esposas(T){
 const {grupo,pieza,caja}=piezas(T)
 const bisagras=[],aros=[],uniones=[]
 for(const k of [-1,1]){
  const x=.078*k,primera=grupo.children.length
  for(const z of [-.005,.005]){
   const fijo=pieza(new T.TorusGeometry(.042,.004,10,24,Math.PI),0xb9c2ca,x,0,z,.82)
   fijo.rotation.z=k*Math.PI/2
  }
  const pivote=new T.Group()
  pivote.position.set(x,.042,0)
  grupo.add(pivote)
  const arco=pieza(new T.TorusGeometry(.042,.004,12,24,Math.PI),0xcfd4d8,0,-.042,0,.91)
  arco.rotation.z=-k*Math.PI/2
  pivote.add(arco)
  pieza(new T.CylinderGeometry(.007,.007,.019,20),0x6a747d,x,.042,0,.8).rotation.x=Math.PI/2
  caja(.021,.014,.016,0x939fa8,x,-.042,0,.81)
  bisagras.push(pivote)
  caja(.023,.026,.018,0x929eab,.041*k,0,0,.86)
  const aro=new T.Group()
  for(const parte of grupo.children.slice(primera)){
   parte.position.x-=x
   aro.add(parte)
  }
  aro.position.x=x
  grupo.add(aro)
  aros.push(aro)
  uniones.push(pieza(new T.TorusGeometry(.011,.0024,8,18),0x6b7780,.02*k,0,0,.72))
 }
 pieza(new T.TorusGeometry(.012,.0026,8,20),0x879ba6,0,0,0,.8).rotation.x=1.57
 grupo.userData.cierra=([a,b],anclas)=>{
  if(anclas)for(const [i,aro] of aros.entries()){
   const [x,y,z,u,v,w]=anclas[i],normal=new T.Vector3(u,v,w).normalize()
   aro.position.set(x,y,z)
   aro.quaternion.setFromUnitVectors(new T.Vector3(0,0,1),normal)
   const union=uniones[i],fin=new T.Vector3(i?-.041:.041,0,0).applyQuaternion(aro.quaternion).add(aro.position)
   union.position.copy(fin).multiplyScalar(.5)
   union.scale.x=fin.length()/.022
   union.quaternion.setFromUnitVectors(new T.Vector3(i?1:-1,0,0),fin.normalize())
  }
  bisagras[0].rotation.z=-1.24*(1-a)
  bisagras[1].rotation.z=1.24*(1-b)
 }
 return grupo
}
export function cargador(T){
 const {grupo,caja,tubo}=piezas(T)
 caja(.021,.104,.026,0x45494c,0,0,0,.76)
 caja(.025,.008,.034,0x191c22,0,-.055,0)
 for(let i=0;i<6;i++)tubo(.002,.0215,0x101419,0,i*.013-.03,0).rotation.z=1.57
 return grupo
}
export function pistola(T){
 const {grupo,caja,tubo,pieza}=piezas(T),acero=0x323941
 tubo(.014,.117,0x202428,0,-.008,0)
 caja(.032,.009,.038,0x171b21,0,-.067,0)
 caja(.031,.029,.181,acero,0,.079,.047,.71)
 caja(.028,.018,.137,0x20242a,0,.057,.032)
 for(const k of [-1,1]){
  caja(.005,.007,.011,0x111419,k*.009,.097,-.03)
  for(let i=0;i<9;i++)caja(.001,.021,.0018,0x10131b,k*.0157,.079,-.034+i*.004,.5).rotation.x=.23
 }
 caja(.004,.006,.007,0x111419,0,.096,.125)
 tubo(.009,.005,0x171a20,0,.079,.139,.81).rotation.x=1.571
 tubo(.006,.006,0x070809,0,.079,.139,.77).rotation.x=1.571
 caja(.011,.004,.046,acero,0,.017,.034)
 caja(.011,.031,.004,acero,0,.033,.055).rotation.x=.13
 pieza(new T.TorusGeometry(.019,.0027,8,20,1.34),0x111419,0,.046,.048,.58).rotation.z=3.18
 return grupo
}
export function funda(T){
 const {grupo,caja}=piezas(T)
 for(const k of [-1,1]){
  caja(.006,.071,.129,0x503b31,k*.021,.064,.076)
  for(let i=0;i<11;i++)caja(.001,.002,.006,0xb49b77,k*.024,.036,.022+i*.01)
 }
 caja(.042,.007,.129,0x362a26,0,.102,.076)
 caja(.042,.007,.129,0x362a26,0,.026,.076)
 caja(.014,.113,.048,0x24252a,.03,.067,.053)
 return grupo
}
export function plataforma(T){
 const {grupo,caja}=piezas(T)
 caja(1.4,.89,1,0x897b6d,0,.445,0)
 return grupo
}
