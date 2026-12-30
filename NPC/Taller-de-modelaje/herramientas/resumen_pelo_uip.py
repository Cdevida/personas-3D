"""Comparativa de las capturas a escala nativa. Totales de los GLB publicados."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from exporta_laminas import lee
import json
registro=Path('Registro/pelo-uip')
personas='Araceli Begoña Sebastián Almudena Fabián Álvaro Asier'.split()
l=Image.new('RGB',(5240,7*970+120),'#151c22')
d=ImageDraw.Draw(l)
def texto(x,y,s,tam=43,color='#ffd4a2'):
    d.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',tam),fill=color)
for i,s in enumerate(['Referencia · 03','Antes','Después','Tres cuartos','Nuca']):
    texto(50+i*1040,24,s,56)
tabla={}
for i,nombre in enumerate(personas):
    n=nombre.translate(str.maketrans('ñáÁ','naA'))
    carpeta=Path('Personajes')/n
    intento=(registro/n/'elegido.txt').read_text().strip()
    if (registro/f'{n}-final.jpg').exists():intento='final'
    filas=[]
    for nivel in range(3):
        g,b=lee(next((carpeta/'modelo').glob(f'*LOD{nivel}.glb')))
        total=pelo=0
        for m in g['meshes']:
            for p in m['primitives']:
                t=g['accessors'][p['indices']]['count']//3
                total+=t
                if m['name']=='cabello':pelo+=t
        assert pelo<=[18000,7000,2500][nivel] and total<=[90000,40000,15000][nivel]
        filas.append((pelo,total))
    tabla[n]=filas
    y=120+i*970
    texto(50,y,nombre,48)
    texto(600,y+6,'Triángulos de pelo / total con equipo     '+'      '.join(f'LOD{k}    {p} / {t}' for k,(p,t) in enumerate(filas)),39,'#eee')
    foto=Image.open(next((carpeta/'fotos').glob('03*')))
    l.paste(ImageOps.fit(foto,(1020,867),centering=(.5,0)),(40,y+70))
    for j,k in enumerate(['antes',intento]):
        a=Image.open(registro/f'{n}-{k}.jpg')
        l.paste(a.crop((0,35,1080,953)).resize((1020,867)),(1080+j*1040,y+70))
    for j in (1,2):
        l.paste(a.crop((1080*j,35,1080*j+1080,953)).resize((1020,867)),(2120+j*1040,y+70))
l.save(registro/'Siete.jpg',quality=95,subsampling=0)
(registro/'triangulos.json').write_text(json.dumps(tabla,indent=2))
