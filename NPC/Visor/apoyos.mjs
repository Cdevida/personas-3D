// Comprobar la misma interpolación que reproduce el visor, incluidas las puntas.
import {readFileSync as leer} from 'node:fs'
import {Cuerpo,leeGlb} from '../Cuerpo/cuerpo.mjs'
import {vertice,deformado} from '../Cuerpo/malla.mjs'
import {clips,carga} from '../Accion/accion.mjs'

export function apoyos(){
  carga(leer('../Accion/Movimientos-accion.bin'))
  let muestras=0,peor=0,fallos=0
  for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
    const b=leer('../Personajes/'+id+'/'+id+'_LOD0.glb')
    const d=leeGlb(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),c=new Cuerpo(d)
    const pies=[[],[]]
    for(const a of d.malla.partes)for(const i of a.indices){
      const j=a.j[i*4]
      if([8,9,31,32].includes(j))pies[+(j>=31)].push(vertice(d.malla,a,i))
    }
    if(pies.some(p=>!p.length))throw Error('Falta la malla de los pies')
    for(const [nombre,pista] of Object.entries(clips(id))){
      let minimo=0
      for(let i=0;i<pista.n;i++){
        c.muestra(pista,i/60,c.q,c.pel);c.fk()
        muestras++
        for(const [lado,pie] of pies.entries()){
          const j=lado?31:8
          if(Math.min(c.w[j].p[1],c.w[j+1].p[1])>.35)continue
          for(const v of pie)minimo=Math.min(minimo,deformado(v,c.w)[1])
        }
      }
      if(minimo<-.01){fallos++;console.log(id,nombre,minimo)}
      peor=Math.min(minimo,peor)
    }
  }
  console.log(muestras,'poses · peor hundimiento de pies en mm',-1000*peor)
  if(fallos)throw Error(fallos+' pistas con hundimiento superior a 1 cm')
}
