// Desde el taller, node Visor/pruebas/inicio.mjs Registro/gestos/mirados
import * as T from '../three/three.module.min.js'
import {iniciaObjeto} from '../inicio-objeto.js'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const dir=process.argv[2],lee=n=>JSON.parse(readFileSync(dir+'/'+n))
const lista=lee('medidas.json')
assert.equal(new Set(lista.map(x=>x.n)).size,698)
const resumen=[]
for(const {n,objetos} of lista){
  for(const o of objetos){
    const c=new T.Group(),m=new T.Object3D(),seguimiento=[]
    c.add(m)
    assert.equal(o.posicion.length,3,n)
    const p=o.posicion,q=[0,0,0,1],ve=[o.inicio===0]
    const accion=new T.AnimationMixer(c)
    const clip=new T.AnimationClip(n,.5,[new T.VectorKeyframeTrack('.position',[0,.5],[...p,...p]),new T.BooleanKeyframeTrack('.visible',[0,.5],[...ve,...ve])])
    iniciaObjeto(T,c,{...o,p,q,ve},seguimiento,()=>a.getEffectiveWeight())
    const a=accion.clipAction(clip).fadeIn(.35).play()
    const mano=o.nombre!=='emisora'&&(o.hueso===13||o.hueso===36||o.enMano)
    for(const dt of [0,.02,.08,.08,.08,.08,.02]){
      accion.update(dt)
      seguimiento.forEach(f=>f())
      let visible=false
      c.traverseVisible(h=>{if(h===m)visible=true})
      assert.equal(visible,ve[0]&&(!mano||a.time>=.35),n)
      assert.ok(c.position.distanceTo(new T.Vector3(...p))<1e-5,n)
    }
    resumen.push({n,objeto:o.nombre,mano,inicio:o.inicio,vectorMedido:!!o.posicion})
  }
}
writeFileSync(dir+'/inicio.json',JSON.stringify(resumen,null,1))
console.log(new Set(resumen.map(x=>x.n)).size,resumen.length,resumen.filter(x=>x.vectorMedido).length)
