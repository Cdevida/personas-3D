"""Revisión con la misma luz y encuadre del visor a ambos lados del cambio."""
from PIL import Image,ImageOps,ImageDraw,ImageFont
from pathlib import Path
import sys
n=sys.argv[1]
p=Path('Personajes')/n
d=p/'laminas'
antes=p/'datos/antes'
def lee(ruta):
    return Image.open(ruta).convert('RGB')
def visor(ruta,tipo,rect):
    return lee(ruta/f'calle-{tipo}.jpg').crop(rect)
def foto(tipo):
    a=lee(antes/f'calle-{tipo}.png')
    return a.crop((0,0,a.width//2,a.height))
hoja=Image.new('RGB',(1840,3040),'#1c2026')
t=ImageDraw.Draw(hoja)
def titulo(x,y,s,k=26):
    t.text((x,y),s,font=ImageFont.truetype('DejaVuSans.ttf',k),fill='#f4ede0')
def pon(a,i,y,h):
    hoja.paste(ImageOps.contain(a,(600,h),Image.Resampling.LANCZOS),(12+i*608+(600-round(a.width*min(600/a.width,h/a.height)))//2,y))
titulo(12,10,('Sofía' if n=='Sofia' else n)+'    /    Ciudadanos                                      Visor   ·   Estudio   ·   LOD0',32)
for i,s in enumerate(['Referencia','Antes','Después']):titulo(18+i*608,63,s)
for fila,(tipo,grupo,rect,h,y) in enumerate([('frente','cuerpo',(0,0,600,1093),1093,106),('cara','detalle',(0,0,600,597),597,1210),('torso','detalle',(0,617,600,1214),597,1820)]):
    ref=foto(tipo)
    if tipo=='cara':
        ref=ImageOps.fit(ref,(600,597),centering=(.5,.38 if n=='Sofia' else .23))
    pon(ref,0,y,h)
    for i,r in enumerate([antes,d],1):pon(visor(r,grupo,rect),i,y,h)
for i,s in enumerate(['0,5 s','1 s','1,5 s']):titulo(18+608*i,2432,'Risa del modelo   ·   '+s)
for j,s in enumerate(['antes','final']):
    a=lee(d/f'calle-risa-{s}.jpg')
    titulo(18,2483+272*j,'Antes' if not j else 'Después')
    for i in range(3):pon(a.crop((i*602,267,i*602+600,493)),i,2522+272*j,226)
hoja.save(d/'revision.png')
