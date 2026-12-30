"""Comparación directa de fotos aprobadas y vistas del GLB reabierto."""
from fichero import ficha,carpeta
from pathlib import Path
from PIL import Image
p=Path(carpeta)
def foto(n):return Image.open(next((p/'fotos').glob(n+'*.png'))).convert('RGB')
def render(n):return Image.open(p/'datos'/'servicio'/('LOD0-'+n+'.png')).convert('RGB')
def fila(*imagenes):
    h=max(i.height for i in imagenes)
    cuadros=[i.resize((round(i.width*h/i.height),h),Image.Resampling.LANCZOS) for i in imagenes]
    salida=Image.new('RGB',(sum(i.width for i in cuadros),h))
    x=0
    for i in cuadros:salida.paste(i,(x,0));x+=i.width
    return salida
for numero,vistas in [('01',['frente','espalda','lado']),('02',['tres','posterior']),('07',['torso','dorso']),('09',['casco','mano','rodillas'])]:
    a=foto(numero)
    imagenes=[]
    if numero in ('01','02'):
        for i,k in enumerate(vistas):
            l=a.width/len(vistas)
            imagenes.extend([a.crop((round(i*l),0,round((i+1)*l),a.height)),render(k)])
    else:imagenes=[a]+list(map(render,vistas))
    fila(*imagenes).save(p/'laminas'/('uniforme-'+numero+'.jpg'),quality=96,subsampling=0)
