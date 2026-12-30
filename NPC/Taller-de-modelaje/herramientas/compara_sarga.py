"""Fotografías aprobadas y capturas reales en Estudio. Sin cambiar luz ni proporciones."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import sys

def compara(nombre):
    p=Path('Personajes')/nombre
    d=p/'laminas'
    def foto(prefijo):
        return Image.open(next((p/'fotos').glob(prefijo+'-*.png'))).convert('RGB')
    def vistas(cual,caja):
        return [Image.open(carpeta/('visor-geo-'+cual+'.jpg')).crop(caja) for carpeta in (p/'datos'/'antes-sarga',d)]
    c=foto('01')
    retrato=foto('03')
    frente,espalda,lado=(c.crop((round(i*c.width/3),0,round((i+1)*c.width/3),c.height)) for i in range(3))
    siete=foto('07')
    pelo=foto('05')
    ancho=pelo.width//3
    torso=siete.crop((0,int(.24*siete.height),siete.width//2,siete.height))
    filas=[
        (1096,[frente,*vistas('uniforme',(0,0,598,1096))]),
        (600,[torso,*vistas('uniforme',(0,1117,598,1715))]),
        (600,[lado.crop((0,c.height*.16,lado.width,c.height*.82)),*vistas('uniforme',(600,175,1199,896))]),
        (600,[frente.crop((0,c.height*.5,frente.width,c.height)),*vistas('uniforme',(0,546,598,1096))]),
        (600,[retrato,*vistas('cara',(1201,618,1799,1216))]),
        (600,[pelo.crop((ancho,0,2*ancho,pelo.height)),*vistas('cara',(1801,618,2399,1216))]),
        (600,[pelo.crop((0,0,ancho,pelo.height)),*vistas('cara',(601,1236,1199,1834))])]
    lamina=Image.new('RGB',(1840,110+sum(h+10 for h,_ in filas)),'#20242a')
    texto=ImageDraw.Draw(lamina)
    fuente=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',31)
    for i,t in enumerate([nombre+'   /   Foto','Antes','Después']):
        texto.text((12+610*i,32),t,fill='#eeeeee',font=fuente)
    y=100
    for alto,fila in filas:
        for i,im in enumerate(fila):
            a=ImageOps.contain(im,(600,alto),Image.Resampling.LANCZOS)
            lamina.paste(a,(10+i*610+(600-a.width)//2,y+(alto-a.height)//2))
        y+=alto+10
    lamina.save(d/'revision-geo.jpg',quality=97,subsampling=0)
if __name__=='__main__':compara(sys.argv[1])
