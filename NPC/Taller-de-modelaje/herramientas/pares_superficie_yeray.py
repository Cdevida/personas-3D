"""Comparativa de las fotos aprobadas con las dos versiones en Estudio."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
r=Path('Registro/remate-yeray')
p=Path('Personajes/Yeray/fotos')
f=Image.open(next(p.glob('03*')))
l=Image.open(next(p.glob('04*')))
def letra(tam):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',tam)
vistas=[Image.open(r/(n+'.jpg')) for n in ('antes','despues')]
def cuadro(nombre,filas,ancho):
    alto=sum(h+66 for _,h,*_ in filas)+90
    hoja=Image.new('RGB',(3*ancho+56,alto),'#20252a')
    t=ImageDraw.Draw(hoja)
    for i,k in enumerate(['Foto','Antes','Después']):
        t.text((14+ancho//2+(ancho+14)*i,45),k,'white',letra(37),anchor='mm')
    y=90
    for titulo,h,ref,original,captura in filas:
        t.text((16,y+24),titulo,'#c7dce4',letra(30),anchor='lm')
        y+=52
        for i,im in enumerate([ref,*vistas]):
            x=14+(ancho+14)*i
            a=im.crop(original if i==0 else captura)
            a.thumbnail((ancho,h),Image.Resampling.LANCZOS)
            if a.width<ancho and a.height<h:
                factor=min(ancho/a.width,h/a.height)
                a=a.resize((round(a.width*factor),round(a.height*factor)),Image.Resampling.LANCZOS)
            hoja.paste(a,(x+(ancho-a.width)//2,y+(h-a.height)//2))
        y+=h+14
    hoja.save(r/nombre,quality=96,subsampling=0)
cuadro('comparacion.jpg',[
    ('Frente · 03',960,f,(127,50,979,902),(0,0,960,960)),
    ('Tres cuartos · 04',960,l,(142,30,640,528),(1440,0,2400,960)),
    ('Perfil · 04',960,l,(1028,34,1520,526),(2880,0,3840,960)),
    ('Cadena corta · 03',520,f,(141,764,961,1208),(1440,1255,2400,1775))],960)
cuadro('detalle.jpg',[
    ('Cejas · 03',242,f,(326,378,777,539),(206,366,766,566)),
    ('Oreja · 04',530,l,(1260,219,1490,438),(3130,357,3690,887)),
    ('Plata · 03',375,f,(278,829,838,1204),(1640,1270,2200,1645))],560)
