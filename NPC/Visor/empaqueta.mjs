// Desde cualquier directorio, con Node 24.
import {readFileSync,writeFileSync,mkdirSync,existsSync,renameSync} from 'node:fs'
import {fileURLToPath,pathToFileURL} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
// Volver a ajustar los contactos al sustituir las mallas.
if(!process.argv.includes('--sin-calibrar'))await import('../Cuerpo/calibrar.mjs')
const modulos=decodeURI(new URL('../node_modules/',import.meta.url).pathname)
const {rolldown}=await import(pathToFileURL(modulos+'rolldown/dist/index.mjs'))
const leer=r=>JSON.parse(readFileSync(r,'utf8'))
const ids=['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']
const ruta='../Cuerpo/Movimientos.json'
const datos={ids,accion:leer("../Accion/Movimientos-accion.json"),calle:leer('../Entorno/Calle.json'),catalogo:existsSync(ruta)?leer(ruta):null}
mkdirSync('Datos',{recursive:true})
function empaquetar(nombre,ruta){
  const b=readFileSync(ruta)
  if(nombre==='Accion')validarAccion(b)
  else if(b.toString('ascii',0,4)!=='glTF'||b.readUInt32LE(8)!==b.length)throw Error('GLB incompleto '+ruta)
  const archivo='Datos/'+nombre+'.js'
  writeFileSync(archivo+'.tmp',`window.recibir('${nombre}','${b.toString('base64')}')\n`)
  renameSync(archivo+'.tmp',archivo)
}
import {carga as validarAccion} from '../Accion/accion.mjs'
empaquetar('Accion','../Accion/Movimientos-accion.bin')
empaquetar('Calle','../Entorno/Calle.glb')
for(const id of ids)for(let i=0;i<3;i++){
  const n=id+'_LOD'+i
  empaquetar(n,'../Personajes/'+id+'/'+n+'.glb')
}
const paquete=await rolldown({input:'visor.mjs',resolve:{modules:[modulos,'node_modules']},
  plugins:[{name:'datos',resolveId:n=>n==='datos'?'\0datos':null,load:n=>n==='\0datos'?'export default '+JSON.stringify(datos):null}],
  onLog(n,m,f){if(m.code==='UNRESOLVED_IMPORT')throw Error(m.message); f(n,m)}})
await paquete.write({file:'Visor.js',format:'iife',minify:true})
await paquete.close()
console.log('Visor listo · 13 modelos · '+datos.accion.length+' acciones · '+(datos.catalogo?'catálogo de Cuerpo':'catálogo local'))
