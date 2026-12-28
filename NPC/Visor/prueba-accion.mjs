import {writeFileSync,mkdirSync,readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {apoyos} from './apoyos.mjs'

export async function probarAccion(pagina,tramo){
  const indice=parseInt(tramo,10),mitad=tramo.slice(1)
  const lista=await pagina.evaluate(()=>visor.movimientosAccion)
  assert.equal(lista.length,55)
  const grupos=[...new Set(lista.map(f=>f.grupo))]
  assert.equal(grupos.length,7)
  if(indice===7)return controles(pagina)
  const grupo=grupos[indice]
  assert(grupo,'Elige un grupo de 0 a 6')
  const todas=lista.filter(f=>f.grupo===grupo)
  const corte=indice===2?6:Math.ceil(todas.length/2)
  const fichas=mitad==='a'?todas.slice(0,corte):mitad==='b'?todas.slice(corte):todas
  const parcial='/tmp/visor-lamina-'+indice+'.png'
  const previa=mitad==='b'?readFileSync(parcial,'base64'):null
  mkdirSync('Capturas/Accion',{recursive:true})
  const inicio=await pagina.evaluate(async({grupo,fichas,todas,previa})=>{
    const v=visor
    v.accion(fichas[0].nombre)
    v.comparar(true)
    document.querySelector('#catalogo').hidden=true
    const columnas=todas.some(f=>f.tienePareja)?4:2
    const casillas={}
    let num=0
    for(const f of todas){
      casillas[f.nombre]=num
      num+=f.tienePareja?2:1
    }
    const lienzo=document.createElement('canvas'),ancho=510,alto=279
    lienzo.width=columnas*(ancho+6)+12;lienzo.height=88+(alto+35)*Math.ceil(num*2/columnas)
    const g=lienzo.getContext('2d')
    g.fillStyle='#181b1e';g.fillRect(0,0,lienzo.width,lienzo.height)
    g.fillStyle='#ffd097';g.font='bold 30px Georgia';g.fillText(grupo,12,39)
    g.fillStyle='#dbd6cd';g.font='16px system-ui'
    const titulos=['Mitad','Instante clave','Mitad','Instante clave']
    for(let i=0;i<columnas;i++)g.fillText(titulos[i],12+(ancho+6)*i,73)
    if(previa){
      const anterior=new Image()
      anterior.src='data:image/png;base64,'+previa
      await anterior.decode()
      g.drawImage(anterior,0,0)
    }
    window.lamina={lienzo,g,ancho,alto,casillas,columnas}
    window.cuenta=()=>v.motor.info.programs.length
    return cuenta()
  },{grupo,fichas,todas,previa})
  for(const [i,f] of fichas.entries()){
    const medidas=await pagina.evaluate(({i,f})=>{
      const v=visor,{g,ancho,alto,casillas,columnas}=lamina
      g.fillStyle='#fff0d9';g.font='bold 17px system-ui'
      const clave={saltar_la_valla:.43,saltar_corriendo:.6,trepar_un_muro:.75,descolgarse:.3,saltar_desde_alto:.38,rodar_por_el_suelo:.41,tirarse_al_suelo:.78,
        pasar_por_debajo:.66,arrastrarse:.76,caer_de_frente:.8,caer_de_espaldas:.81,levantarse_de_espaldas:.77,levantarse_boca_abajo:.72,
        sacar_la_pistola:.32,guardar_la_pistola:.69,recargar:.58,asomarse_y_cubrirse:.32,sacar_el_bate:.69,levantar_las_manos:.85}
      let coste=0
      for(const pareja of f.tienePareja?[true,false]:[true]){
        const casilla=casillas[f.nombre]+(pareja?0:1)
        const x=12+casilla*2%columnas*(ancho+6),y=88+Math.floor(casilla*2/columnas)*(alto+35)
        g.fillText(f.titulo+(f.tienePareja?(pareja?'  ·  Con pareja':'  ·  Solo'):''),x,y+17)
        for(const k of [0,1]){
          const antes=performance.now()
          v.accion(f.nombre,{pareja})
          coste=Math.max(coste,performance.now()-antes)
          const a=v.tomaAccion,b=a.parejas[0]
          if(v.actores.length!==(pareja&&f.tienePareja?4:2)||a.parejas[0].p.sexo===a.parejas[1].p.sexo)throw Error('Reparto '+f.nombre)
          const t=k?(b.par?.instante??b.pista.impacto?.instante??f.duracion*(clave[f.nombre]??.69)):f.duracion/2
          v.avanzar(t);v.pintar()
          for(const p of v.actores){
            const c=p.ensayo
            if(c.q.some(q=>!q.every(Number.isFinite))||!p.raiz.visible||p.raiz.position.y!==0)throw Error(f.nombre+' '+p.nombre)
            for(const h of c.w){
              const r=p.raiz.position.clone().fromArray(h.p).applyMatrix4(p.raiz.matrixWorld).project(v.camara)
              if(Math.max(Math.abs(r.x),Math.abs(r.y))>1)throw Error('Fuera de plano '+f.nombre)
            }
            for(const o of Object.values(p.accion.piezas))if(o.visible&&['valla','muro','plataforma'].includes(o.name)&&Math.abs(o.matrixWorld.elements[13])>.001)throw Error('Base de '+o.name)
          }
          if(f.nombre==='disparar'&&k&&!b.p.accion.fuego.visible)throw Error('Falta el fogonazo')
          g.drawImage(v.motor.domElement,x+(ancho+6)*k,y+25,ancho,alto)
        }
      }
      return [coste,cuenta()]
    },{i,f})
    console.log(f.nombre,'preparación (ms), programas',medidas)
  }
  const tras=await pagina.evaluate(()=>cuenta())
  const fin=await pagina.evaluate(fichas=>{
    for(const f of fichas){
      visor.accion(f.nombre,{con:'Ciudadana_Carmen'})
      visor.avanzar(f.duracion*.36);visor.pintar()
    }
    return cuenta()
  },fichas)
  console.log('Programas al abrir, tras una vuelta y al repetir',inicio,tras,fin)
  assert.equal(inicio,tras);assert.equal(tras,fin)
  if(mitad==='a'){
    const imagen=await pagina.evaluate(()=>lamina.lienzo.toDataURL())
    writeFileSync(parcial,Buffer.from(imagen.split(',')[1],'base64'))
    return
  }
  const jpg=await pagina.evaluate(()=>lamina.lienzo.toDataURL('image/jpeg',.95))
  writeFileSync('Capturas/Accion/'+(indice+1)+'-'+grupo+'.jpg',Buffer.from(jpg.split(',')[1],'base64'))
  if(indice===0)apoyos()
}

async function controles(pagina){
  await pagina.setViewportSize({width:960,height:540})
  await pagina.evaluate(()=>{
    const v=visor
    v.ir('Movimientos')
    document.querySelector('#familia').lastElementChild.click()
    v.accion('directo_derecho',{con:'Ramón'})
    if(v.actores[1].nombre!=='Ramón')throw Error('Elección de pareja')
    document.querySelector('#pareja').click()
    if(v.actores.length!==1)throw Error('Solo')
    document.querySelector('#pareja').click()
    document.querySelector('#paso').click()
    if(Math.abs(v.tomaAccion.tiempo-1/60)>1e-6)throw Error('Avance manual')
    v.avanzar(v.tomaAccion.instante-1/60);v.pintar()
  })
  const foto=nombre=>pagina.screenshot({path:'/tmp/visor-accion-'+nombre+'.png'})
  await foto('pareja')
  for(const [i,n] of ['disparar','batazo_lateral','recargar'].entries()){
    await pagina.evaluate(([i,n])=>{
      const a=document.querySelector('#calidad')
      a.value=i+1;a.onchange()
      visor.accion(n);visor.plano('manos')
      visor.avanzar(visor.tomaAccion.instante);visor.pintar()
    },[i,n])
    await foto(n)
  }
  await pagina.setViewportSize({width:390,height:790})
  await pagina.evaluate(()=>{
    const a=document.querySelector('#calidad')
    a.value=1;a.onchange()
    visor.accion('reducir_y_esposar')
    visor.comparar(true);visor.avanzar(1.95);visor.pintar()
  })
  await foto('movil')
  await pagina.evaluate(()=>{
    const v=visor
    v.comparar(false);v.accion('saltar_corriendo')
    v.avanzar(v.tomaAccion.duracion+.24)
    if(v.tomaAccion.luz!==0)throw Error('Corte visible')
    v.avanzar(.26+.5)
    const a=v.actores[0].ensayo.pel.slice()
    v.accion('saltar_corriendo')
    for(let i=0;i<30;i++)v.avanzar(1/60)
    if(a.some((x,i)=>Math.abs(x-v.actores[0].ensayo.pel[i])>1e-6))throw Error('Tiempo no reproducible')
    v.reproducir('andar')
    v.pintar()
    if(v.tomaAccion||v.actores[0].ensayo.nombre!=='andar')throw Error('Retorno al catálogo')
    v.reanudar();v.accion('saltar_desde_alto')
    v.pintar(.1);v.pintar(.1);v.ir('Calle');v.pintar(.2);v.detener()
    if(v.personas.some(p=>p.accion.grupo.visible))throw Error('Objetos de acción en la calle')
    if(v.motor.getContext().getError())throw Error('Error gráfico')
  })
}
