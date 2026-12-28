import {writeFileSync,readFileSync} from 'node:fs'
import {Cuerpo,leeGlb} from './cuerpo.mjs'
import {carga,reparto} from './datos.mjs'
import {AGARRES,resolver} from './agarres.mjs'
const tabla={}
for(const id of reparto){
 const c=new Cuerpo(carga(id)),datos=tabla[id]={}
 c.mallas=[c.d.malla,...[1,2].map(j=>{
   const f=readFileSync(new URL('../Personajes/'+id+'/'+id+'_LOD'+j+'.glb',import.meta.url))
   return leeGlb(f.buffer.slice(f.byteOffset,f.byteOffset+f.length)).malla
 })]
 for(const [n,a] of Object.entries(AGARRES)){
  datos[n]={}
  for(const l of 'RL')if(a[l]){
   const {par,distancias,...pose}=resolver(c,n,l)
   if(process.argv.includes("--detalle"))console.log(id,n,l,distancias.join(' '),par.slice(0,5).map(Math.round).join(' '))
   datos[n][l]=pose
  }
 }
}
writeFileSync(new URL('./posturas.mjs',import.meta.url),'// Generado con calibrar.mjs\nexport default '+JSON.stringify(tabla,(k,v)=>typeof v==='number'?+v.toFixed(7):v)+'\n')
