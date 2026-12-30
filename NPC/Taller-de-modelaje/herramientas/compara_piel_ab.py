"""Compara el mismo gesto con las mismas luces. Los ocho puntos se miden por separado."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
n=sys.argv[1]
p=Path('Personajes')/n
d=Path('Registro/piel-ab')/n
def abre(r):return Image.open(r).convert('RGB')
def escala(i,w,h):return i.resize((w,h),Image.Resampling.LANCZOS)
def texto(i,x,y,s,t=31):ImageDraw.Draw(i).text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',t),fill='#e6e9ef')
f=abre(p/'fotos/03-cara-frente.png')
a,z=[abre(d/k/'rostros.jpg') for k in ('antes','despues')]
for t in (120,300,900):
    for k,i in [('antes',a),('despues',z)]:
        escala(i,3*t,2*t).save(d/k/f'{t}.png')
def toma(i):return i.crop((0,900,900,1800))
hoja=Image.new('RGB',(2700,2280),'#1a2028')
for j,(titulo,im) in enumerate(zip(['Foto 03','Antes','Después'],[f,toma(a),toma(z)])):
    texto(hoja,22+900*j,17,n.replace('Begona','Begoña')+'   /   '+titulo,36)
    if not j:
        lado=int(im.width*1.23)
        im=im.crop(((im.width-lado)//2,0,(im.width+lado)//2,lado))
    hoja.paste(escala(im,900,900),(j*900,80))
for j,(titulo,i) in enumerate([('Antes',a),('Después',z)]):
    x=1360*j
    texto(hoja,x+16,1000,titulo+'   ·   Estudio   /   LOD0')
    hoja.paste(escala(i,1338,892),(x,1060))
    hoja.paste(escala(i,360,240),(x+18,1980))
    texto(hoja,x+400,2070,'120 px    /    con casco y sin él',25)
hoja.save(d/'comparacion.jpg',quality=96,subsampling=0)
tabla=Image.new('RGB',(1410,1240),'#1a2028')
for j,(titulo,ruta) in enumerate([('Antes',d/'antes'),('Después',p/'laminas')]):
    texto(tabla,24,620*j+9,titulo,27)
    tabla.paste( abre(ruta/'ocho-puntos.png'),(0,620*j+55))
tabla.save(d/'ocho-puntos.png')
