"""Recuento sobre los diez binarios y comparación de las dos arcillas originales."""
from pathlib import Path
import struct,json
from PIL import Image
raiz=Path('Registro/fila-diez')
raiz.mkdir(exist_ok=True,parents=True)
grises=[]
lineas=['# Línea UIP · Araceli y Begoña','','[Gris de las dos](gris.png) · [Formación, viseras y avance](fila.jpg) · [Rendimiento](ritmo.txt) · [Apoyos](paso.txt)','',
        '| Modelo | Triángulos totales | Cabello | Huesos |','|---|---:|---:|---:|']
for n in ('Araceli','Begona'):
    p=Path('Personajes',n)
    grises.append(Image.open(p/'laminas/gris.png').convert('RGB'))
    for nivel in ('LOD0','LOD1','LOD2','cine','cuerpo'):
        ruta=p/'modelo'/f'UIP_{n}_{nivel}.glb'
        with ruta.open('rb') as archivo:
            archivo.seek(12)
            tam,tipo=struct.unpack('<I4s',archivo.read(8))
            g=json.loads(archivo.read(tam))
        cuenta=lambda m:sum(g['accessors'][t['indices']]['count']//3 for t in m['primitives'])
        total=sum(map(cuenta,g['meshes']))
        pelo=sum(cuenta(m) for m in g['meshes'] if m.get('name')=='cabello')
        huesos=len(g['skins'][0]['joints'])
        assert total<=dict(LOD0=90000,LOD1=40000,LOD2=15000).get(nivel,1000000)
        assert huesos==54 and (nivel!='LOD0' or 0<pelo<=18000)
        lineas.append(f'| [{ruta.stem}](../../{ruta}) | {total} | {pelo} | {huesos} |')
for n in ('Araceli','Begona'):
    p=Path('Personajes',n)
    l=p/'laminas'
    lineas+=['','## '+n.replace('Begona','Begoña'),'']
    for titulo,nombres in [('Estudio','cuerpo-par.png frente-par.png oblicua-par.png perfil-par.png nuca-par.png lado-par.png arriba-par.png mano-par.png encima-03.png encima-04.png'),('Blender del modelo de juego','uniforme-01.jpg uniforme-02.jpg uniforme-detalles.jpg'),('Visor','visor-cara.jpg visor-uip-cuerpo.jpg visor-uip-casco.jpg visor-uip-fila.jpg visor-uip-movimiento.jpg uip-paso.jpg uip-agarre.jpg control-sisa.jpg control-manga.jpg control-apoyo.jpg pelo-120.png visor-color.jpg ocho-puntos.png')]:
        lineas+=[titulo,'',' · '.join(f'[{Path(k).stem}](../../{l/k})' for k in nombres.split() if (l/k).exists()),'']
    lineas+=[f'[Anchos de mandíbula y cuello](../../{p}/datos/anchos-gris.txt) · [Frente en gris al 50 %](../../{p}/datos/gris-03.png) · [Perfil en gris al 50 %](../../{p}/datos/gris-04.png)','',f'[Casco](../../{p}/datos/casco-malla.txt) · [Cruces al levantar el brazo](../../{p}/datos/cruces-fila.txt) · [Agarre del escudo](../../{p}/datos/asa.txt)','']
    lineas+=[f'[Control de color](../../{p}/datos/color-Estudio.txt) · [Validación](../../{p}/datos/comprobacion.txt)']
    control=(p/'datos/color-Estudio.txt').read_text().splitlines()[1:]
    fallos=[x.split(' (')[0].lower() for x in control if x.endswith('Revisar')]
    lineas+=['',f'En Estudio pasan {8-len(fallos)} de 8 zonas. Fuera de tolerancia quedan '+', '.join(fallos)+'.']
lineas+=['','## Cómo leer las láminas','','En gris, Araceli arriba y Begoña abajo. Las superposiciones de datos son anteriores al color. Las de laminas comparan el estudio acabado. Las tomas de Blender de uniforme proceden de los LOD0 con el equipo montado. Los controles de manga, agarre y movimiento son muestras del visor. Las distancias negativas indican penetración. La piel se compara en la versión cuerpo para poder ver el antebrazo sin equipo. La referencia de este último es la foto 06. El dorso y el antebrazo comparten el mismo ajuste de color.','', 'La mano izquierda mantiene el agarre al ocultar el escudo. Las vistas de movimiento no cubren todas las transiciones ni todos los niveles. Las pruebas de casco comparan los triángulos con el pelo recogido. No verifican la posición intermedia al quitar el casco.']
lineas+=['','## Revisión visual y de rendimiento\n\nOcho escudos en LOD1, Covadonga de relevo a 1,55 m y Álvaro de capitán. [Vista del ensayo](avance.jpg). La RTX 4060 portátil a 1280 × 720 dio 60,00 imágenes por segundo tras el arranque y 54,96 de media con una pausa de 2,03 s. Se conserva LOD1. El texto fijo de visor.js aún anuncia seis. En paso.txt, recorrido es la coordenada Z máxima con mínimo cero. Covadonga avanza detrás de la fila y permanece en Z negativa.\n\nLas caras en gris se distinguen por pómulos, mandíbula y comisuras, pero se ven más jóvenes y rígidas que en las fotos aprobadas. Bajo el ángulo mandibular aún falta anchura. En Estudio la frente se aclara y la mandíbula izquierda se oscurece demasiado. Tras dos ajustes globales se mantuvo el tono sin retoques locales. Hay una transición visible en el cuello de perfil.\n\nSe eligió el segundo peinado de cada una. En Araceli el nacimiento queda duro y la punta se separa algo sin casco. En Begoña las canas se agrupan en la nuca, la coronilla queda lisa y la patilla apenas asoma. Se corrigieron los 32 cruces de Araceli en LOD2. Los ocho modelos con casco pasan el control de pelo recogido.\n\nHay intersecciones internas entre brazo y manga en ambas. No se aprecia piel expuesta en las muestras de sisa a 90° y 150°. En Begoña aparece un pliegue angular en el tiro por detrás. Las suelas quedan a 1 mm del suelo en las doce muestras de cada una al agacharse. En LOD0 la distancia de la palma al asa ronda 2,6 mm. Se usaron las referencias locales aprobadas, sin consultar imágenes externas.']
out=Image.new('RGB',(max(i.width for i in grises),sum(i.height for i in grises)),'#686868')
out.paste(grises[0])
out.paste(grises[1],(0,grises[0].height))
out.save(raiz/'gris.png')
(raiz/'LEEME.md').write_text('\n'.join(lineas)+'\n')
print('\n'.join(lineas[4:16]))
