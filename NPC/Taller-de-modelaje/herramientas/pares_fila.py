"""Láminas UIP para los estudios con seis fotos y las capturas del visor."""
from fichero import ficha,carpeta
from pathlib import Path
from PIL import Image,ImageOps
import sys
p=Path(carpeta)
destino=p/'laminas'
def fila(imagenes,nombre,h):
    cuadros=[i.resize((round(i.width*h/i.height),h),Image.Resampling.LANCZOS) for i in imagenes]
    salida=Image.new('RGB',(sum(i.width for i in cuadros),h))
    x=0
    for i in cuadros:
        salida.paste(i,(x,0))
        x+=i.width
    salida.save(destino/(nombre+'.jpg'),quality=96,subsampling=0)
def foto(n):return Image.open(next((p/'fotos').glob(n+'*.png'))).convert('RGB')
def render(n):return Image.open(p/'datos'/'servicio'/('LOD0-'+n+'.png')).convert('RGB')
if 'visor' in sys.argv:
    cuerpo=Image.open(destino/'visor-uip-cuerpo.jpg')
    cara=Image.open(destino/'visor-uip-casco.jpg')
    fila([foto('03'),cara.crop((0,1240,600,1840)),cara.crop((1800,1240,2400,1840))],'visor-cara',900)
    fila([foto('01').crop(ficha.recorte_cuerpo),cuerpo.crop((0,0,600,1100)),cuerpo.crop((1200,0,1800,1100)),cuerpo.crop((600,0,1200,1100)),foto('01').crop(ficha.recorte_perfil)],'visor-foto-01',1100)
else:
    for numero,vistas in [('01',['frente','espalda','lado']),('02',['tres','posterior'])]:
        a=foto(numero)
        imagenes=[]
        for i,k in enumerate(vistas):
            l=a.width/len(vistas)
            imagenes.extend([a.crop((round(i*l),0,round((i+1)*l),a.height)),render(k)])
        fila(imagenes,'uniforme-'+numero,1480)
    fila([render(n) for n in ('torso','dorso','casco','mano','rodillas')],'uniforme-detalles',990)
