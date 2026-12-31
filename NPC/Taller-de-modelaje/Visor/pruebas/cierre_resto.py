"""Rehacer el estado desde el inventario congelado y las decisiones de inspección."""
from resto import *
from collections import Counter
def aviso(x,suelo=False):
 a=[v for v in avisos(x) if (v[1] in ('aire','hundimiento'))==suelo and v[0]>0]
 if not a:return '—'
 _,k,t,v=a[0]
 u=' mm' if k.rstrip('ID') in ['brazos','aire','hundimiento','cara'] else '°'
 if k.startswith('metida'):v*=100;u='%'
 if k.startswith('pecho'):u='%'
 return f'{k} {v:.2f}{u} a {t:.2f} s'+(f' y {len(a)-1} más' if len(a)>1 else '')
a=datos('antes/claudia.json')
assert a.keys()==tabla.keys()
grupos=lee('grupos.json')
decisiones=lee('criterio.json')
for actor in ['claudia','bruno']:
 antes=lee(f'seleccion-{actor}-antes.json')
 assert len(antes)==27 and antes==lee(f'seleccion-{actor}-despues.json') and all('firma'in x for x in antes)
firmas=set()
for actor in ['claudia','bruno']:
 nombres=[]
 for lista in sorted((p/'base61').glob('lote*.txt')):
  ruta='base61/'+actor+'-{}-'+lista.stem+'.json'
  x=lee(ruta.format('antes'))
  assert x==lee(ruta.format('despues')) and all('firma' in r for r in x)
  assert {r['n']for r in x}==set(lista.read_text().split())
  nombres.extend(r['n']for r in x)
 assert len(set(nombres))==len(nombres)==152 and set(seleccion)<=set(nombres)
 firmas.update(nombres)
assert len(firmas)==152
base61={l.split('|')[2].strip('`'):l.split('|')for l in (p/'base61/LISTA.md').read_text().splitlines() if re.match(r'^\|\d+\|',l)}
assert {n for n,l in base61.items() if l[7].startswith(('aprobado','arreglado','vale así'))}<=firmas
assert not firmas.intersection(n for c in orden[2:7] for n in grupos[c])
informe=['# Pendientes fuera de Selección','',
'Se han vuelto a medir los 698 originales en Claudia a 60 Hz. La radio nueva entra en el control de Selección. Para los 27 se comparan las firmas de las rotaciones, la pelvis, la corrección del suelo y las pistas de objetos en los dos cuerpos con semilla fija. Coinciden antes y después. Se excluyen del recuento de pendientes por aprobación del autor.','',
'Cada enlace lleva a tres planos generales y tres detalles correspondientes. Las vistas se tomaron en el visor con la RTX. Los máximos se mantienen aunque el gesto se acepte a la vista. Los giros de hombro indican el exceso sobre el tope. Las zonas de pecho y cara son aproximaciones geométricas. No se verificaron colisiones exhaustivas con ropa ni equipo. El [contraste de la camilla en Blender](oficios/contraste-camilla.png) usa los triángulos ya posados del visor, sin texturas. Los cambios se aplican en JavaScript y no se exportó un GLB animado. Sin referencias externas por trabajar sin red.','']
informe+=['## Contactos y límites de la prueba','',
'Se muestreó la piel de la derecha cada 0,2 s contra el volumen del móvil y la empuñadura de la utilería antes de soltarla. Las seis cifras indican la mayor separación mínima de palma, pulgar, índice, medio, anular y meñique, en mm. Un valor negativo indica penetración. El auricular se mide contra una referencia que gira con la cabeza. No se midió la yema del índice izquierdo contra los píxeles de la pantalla.','',
'Gesto | Cuerpo | Muñeca derecha | Solape máximo en mm | Separaciones en mm | Error de auricular en mm','---|---|---|---|---|---']
for n,c in [('hacer_una_foto','cotidiano'),('emergencias','gestos'),('tirar_arma','gestos')]:
 for actor in ['claudia','bruno']:
  x=datos(c+'/'+actor+'-despues.json')[n]['peor']
  separacion=' · '.join(str(x[f'huecoder{i}Mm'][0]) for i in range(6))
  informe.append('|'.join([n,actor.capitalize(),str(x['muñecaD'][0])+'°',str(max(0,x['solapeMm'][0])),separacion,str(x.get('auricularMm',['—'])[0])]))
informe+=['','El arma de rendición conserva la geometría muy angular de Biblioteca. La manga levantada de Claudia forma picos en la axila. La prueba de risa muestra los dientes claros en [Vera](vera-risa.jpg) y [Bruno](bruno-risa.jpg).','']
informe+=['## Cinco grupos y 61 gestos','',
'Las 152 pistas protegidas coinciden en Claudia y en Bruno con las de base61. Incluyen Selección, Cotidiano y Gestos ya aprobados. Se comparan huesos, pelvis, corrección vertical y pistas de objetos. La comparación de firmas no cubre materiales ni el dibujo de la escena. [Método de revisión](../METODO.md).','',
'Las acciones de pareja como cachear y reducir y esposar quedan fuera del catálogo individual del visor. Tampoco hay una fila de atención al herido ni de alto con arma entre estas 61. La camilla se prueba sin paciente. El visor no aporta carrocería, asiento ni moto para verificar contactos con ellos.','',
'En los mangos se calcula cada 0,1 s la distancia entre piel deformada y cilindro de 120 mm de largo centrado en el agarre durante el cierre completo. Cada valor indica el peor instante de cada zona. El último indica la penetración más profunda en ese volumen. Las medidas son aproximaciones en mm y no describen bordes, guardas ni el resto de la herramienta.','',
'Gesto | Cuerpo | Mano | Palma | Pulgar | Índice | Medio | Anular | Meñique | Penetración','---|---|---|---|---|---|---|---|---|---']
for grupo in orden[2:7]:
 for actor in ['claudia','bruno']:
  for n,o in sorted(datos(grupo+'/'+actor+'-despues.json').items()):
   v=o['peor']
   for lado in 'DI':
    if 'penetra'+lado in v:
     valores=[v[f'mango{lado}{i}'][0]for i in range(6)]+[max(0,v['penetra'+lado][0])]
     informe.append('|'.join([n,actor.capitalize(),lado]+[f'{x:.1f}' for x in valores]))
informe+=['','El intervalo de agarre completo excluye aproximación y suelta. En el cambio a pistola se mide el guardamanos izquierdo del fusil de Armas-realistas. La pistola se revisa en imagen. Se comprueba que la pieza del cinturón y la de la mano tienen visibilidad opuesta en las tomas de intervención cuando el modelo trae esa pieza. No se midió cada superficie del equipo.','']
familias=lee('base186/familias.json')
familia={n:f for f,ns in familias.items()for n in ns}
assert set(familia)==set(grupos['armas']+grupos['calle']) and len(familia)==186
for actor in ('claudia','bruno'):
 protegidos=[]
 for lista in sorted((p/'base186').glob('lote*.txt')):
  carpeta='base61' if lista.stem<'lote11' else 'base186'
  previo=lee(f'{carpeta}/{actor}-antes-{lista.stem}.json')
  assert previo==lee(f'base186/{actor}-despues-{lista.stem}.json')
  assert {x['n']for x in previo}==set(lista.read_text().split()) and all('firma'in x for x in previo)
  protegidos.extend(x['n']for x in previo)
 assert len(set(protegidos))==len(protegidos)==213 and firmas<=set(protegidos)
 assert not set(protegidos).intersection(familia)
informe+=['## Radio y control de cambios','',
'Vistas de espalda en reposo, al hablar y al volver al cinturón con '+', '.join(f'[{a}](radios/{a}.jpg)' for a in ('Marisa','Emilio','Vera','Bruno','Claudia'))+'. La malla independiente se oculta durante la sustitución y recupera su estado al salir. Claudia conserva el recorte de triángulos.','',
'Las firmas de 213 pistas en cada cuerpo coinciden con los lotes de referencia. Se conservan las 152 referencias de base61 y se añaden las 61 de base186. El cambio de visibilidad de la radio se prueba aparte, también al interrumpir.','',
'## Armas y Calle por familias','',
'Cada fila individual tiene sus propias mediciones. Las imágenes se comparten por familia. La tabla identifica la variante fotografiada, con tres instantes de cuerpo entero y tres detalles por persona. Los máximos de separación y penetración en mm corresponden al cilindro de agarre, con las dos manos en bate y barra. No miden el filo ni los eslabones. El guion largo indica que no se ha medido ese volumen.','',
'El desplazamiento horizontal de cada tobillo se toma con talón y punta bajos durante al menos cuatro intervalos. Los ciclos de marcha en el sitio requieren el avance del personaje en el juego. No se ha comprobado ese avance aquí. Los avisos de giro en impactos se mantienen para poder localizar los fotogramas.','',
'Familia | Variantes | Cuerpo | Muestra | Separación | Penetración | Giro máximo por fotograma','---|---|---|---|---|---|---']
for item in lee('base186/tanda-despues.json'):
 ficha0=item['lista'][0]
 muestra=ficha0['n']
 f=familia[muestra]
 actor=ficha0['modelo']
 grupo='armas' if muestra in grupos['armas'] else 'calle'
 valores=datos(f'{grupo}/{actor.lower()}-despues.json')
 assert all(n in valores for n in familias[f])
 def maximo(prefijo):
  lista=[v[0]for n in familias[f] for k,v in valores[n]['peor'].items()if k.startswith(prefijo)]
  return f'{max(0,max(lista)):.1f}' if lista else '—'
 informe.append('|'.join([f,str(len(familias[f])),actor,muestra,maximo('mango'),maximo('penetra'),maximo('tiron')+'°']))
informe+=['','El [contraste de Blender](calle/contraste-bate.png) usa los triángulos posados del bate en el visor con Claudia, sin texturas. En las recargas se ha revisado el agarre por muestreo. Falta comprobar la continuidad de todos los objetos secundarios en las entregas.','']
for actor in ['claudia','bruno']:
 mediciones={n:x for grupo in ['armas','calle'] for n,x in datos(f'{grupo}/{actor}-despues.json').items()}
 assert mediciones.keys()==familia.keys()
 valor,nombre,t=max((v[0],n,v[1]) for n,x in mediciones.items()if 'andar' not in n for k,v in x['peor'].items()if k.startswith('desplazamiento'))
 informe+= [f"{actor.capitalize()} registra el desplazamiento de tobillo más largo fuera de los ciclos de marcha en `{nombre}`, {valor:.1f} mm hasta {t:.2f} s. En la [vista del apoyo](calle/{actor}-{nombre}-apoyo.jpg) el talón empieza a despegar durante el impulso.",'']
informe+=['En [Bruno a los 5,2 s](armas/bruno-ametralladora_cadera_recargar-apoyo.jpg) se bajó el codo derecho para quitar el giro interior del hombro. La caja de la ametralladora se revisa aparte al cambiar de mano.','']
cuenta=Counter()
for n in seleccion:
 if n in tabla:tabla[n][7]='aprobado · Selección'
for c in orden:
 nombres=grupos[c]
 revisados=[n for n in nombres if n in decisiones]
 if revisados:
  informe+=['## '+c.capitalize(),'','Gesto y causa | Claudia | Bruno | Decisión','---|---|---|---']
  b=datos(c+'/bruno-antes.json')
  despues=[datos(c+'/'+actor+'-despues.json') for actor in ['claudia','bruno']]
 for n in nombres:
  if n not in decisiones:
   cuenta[c]+=1
   tabla[n][5]=aviso(a[n]);tabla[n][6]=aviso(a[n],True)
   if 'pendiente' not in tabla[n][7]:tabla[n][7]='pendiente'
   continue
  estado,causa,nota=decisiones[n]
  if estado=='pendiente':cuenta[c]+=1
  fila=[f'`{n}` · {causa}']
  for actor,x,y in zip(['claudia','bruno'],[a[n],b[n]],despues):
   enlaces=[]
   for etapa,z in zip(['antes','despues'],[x,y[n]]):
    ruta=f'{c}/{actor}-{familia.get(n,n)}-{etapa}.jpg'
    assert (p/ruta).stat().st_size>10000
    enlaces.append(f'[{etapa.replace("despues","después")} · {aviso(z)}]({ruta})')
   fila.append(' → '.join(enlaces))
   detalle=f'{c}/{actor}-{n}-detalle.jpg'
   if (p/detalle).is_file():fila[-1]+=f' · [detalle de la transición]({detalle})'
  fila.append(estado+' · '+nota)
  informe.append('|'.join(fila))
  tabla[n][3:8]=[aviso(a[n]),causa+' · '+nota,aviso(despues[0][n]),aviso(despues[0][n],True),estado]
 informe.append('')
assert sum(cuenta.values())==sum('pendiente' in x[7] for x in tabla.values())
resumen='Quedan '+str(sum(cuenta.values()))+' pendientes. '+' · '.join(f'{c} {cuenta[c]}' for c in orden)+'.'
print(resumen)
(p/'REVISION.md').write_text('\n'.join(informe[:2]+[resumen,'']+informe[2:])+'\n')
lineas=base[:2]+['## Segunda medición y revisión por grupos','',resumen,'',
'[Comparativas y decisiones para ambos cuerpos](resto/REVISION.md). En los grupos revisados se comparan las medidas de Claudia de esta pasada. En los demás se conserva el historial y se actualizan los avisos pendientes. El suelo se registra aparte.','']+base[2:]
for i,l in enumerate(lineas):
 if re.match(r'^\|\d+\|',l):lineas[i]='|'.join(tabla[l.split('|')[2].strip('`')])
(p/'LISTA.tmp').write_text('\n'.join(lineas)+'\n')
(p/'LISTA.tmp').replace(p.parent/'LISTA.md')
