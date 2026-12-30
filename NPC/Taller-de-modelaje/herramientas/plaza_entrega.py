"""Índice independiente de la fase de estudio y cuentas de cada binario final."""
from pathlib import Path
import json,struct
from fichero import carpeta
p=Path(carpeta)
l=p/'laminas'
s=['<!doctype html><meta charset="utf-8"><style>body{background:#24252a;color:#eee;font:18px system-ui;margin:4%}a{color:#acf}img{width:100%}td,th{padding:.35em 1em;text-align:right}section{display:grid;grid-template-columns:1fr 1fr;gap:1em}</style>',f'<title>{p.name} · Calle</title><h1>{p.name}</h1>','<table><tr><th>Modelo</th><th>Triángulos</th><th>Pelo con cejas y barba</th><th>Huesos</th></tr>']
for ruta in sorted((p/'modelo').glob('*.glb')):
    with ruta.open('rb') as f:
        f.seek(12)
        n,t=struct.unpack('<II',f.read(8))
        g=json.loads(f.read(n))
    def cuenta(pelo):
        return sum(g['accessors'][o['indices']]['count']//3 for m in g['meshes'] for o in m['primitives'] if not pelo or o['extras']['nombre']=='pelo')
    print(ruta.name,cuenta(False),cuenta(True))
    s.append(f'<tr><td><a href="../modelo/{ruta.name}">{ruta.stem}</a></td><td>{cuenta(False)}</td><td>{cuenta(True)}</td><td>{len(g["skins"][0]["joints"])}</td></tr>')
s.append('</table><p><a href="../datos/control-calle.txt">Comprobación</a> · <a href="../datos/valida-calle.txt">Validación</a> · <a href="../datos/color-calle.txt">Piel en ocho puntos</a></p>')
for grupo,titulo in [('cuatro','Fotos y visor'),('cuerpo','Cuatro vistas'),('detalle','Cabeza, manos, ropa, calzado y risa'),('lejos','Escala de calle'),('pasos','Andar, correr, agacharse y sentarse'),('gestos','Saludo, brazos cruzados y teléfono')]:
    s.append(f'<h2>{titulo}</h2><a href="calle-{grupo}.jpg"><img src="calle-{grupo}.jpg"></a>')
if p.name=='Miriam':s.append('<p><a href="../datos/cruces-calle.txt">Falda y piernas</a> · <a href="../datos/cruces-brazos.txt">Brazos y torso</a></p>')
s.append('<h2>Referencia y LOD0 en Blender</h2><section>')
for vista in ['frente','espalda','lado','tres','torso','dorso','cara']:
    s.append(f'<a href="calle-{vista}.png"><img src="calle-{vista}.png"></a>')
(l/'calle.html').write_text('\n'.join(s)+'</section>')
# La 01 contiene un único perfil. Para el otro costado usamos la 02 sin invertirlo.
from PIL import Image,ImageDraw,ImageFont,ImageOps
cuerpo=Image.open(l/'calle-cuerpo.jpg')
pares=Image.new('RGB',(2220,2450),'#24252a')
rotulo=ImageDraw.Draw(pares)
letra=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',27)
for i,(num,centro) in enumerate([('01',.20),('01',.81),('01',.5),('02',.25)]):
    a=Image.open(next((p/'fotos').glob(num+'*.png')))
    x=a.width*centro
    izq=max(0,min(a.width-.445*a.height,x-.2225*a.height))
    ref=a.crop((int(izq),0,int(izq+.445*a.height),a.height))
    b=cuerpo.crop((600*i,0,600*i+600,1100))
    u,v=1110*(i%2),1225*(i//2)
    rotulo.text((u+20,v+15),'Foto '+num+(' · tres cuartos' if i==3 else ''),font=letra)
    rotulo.text((u+560,v+15),'Visor · '+['Frente','Perfil izquierdo','Espalda','Perfil derecho'][i],font=letra)
    pares.paste(ImageOps.contain(ref,(490,1100)),(u,v+66))
    pares.paste(b,(u+490,v+66))
pares.save(l/'calle-cuatro.jpg',quality=96)
