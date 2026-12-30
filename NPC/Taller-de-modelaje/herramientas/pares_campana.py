"""Fotografías aprobadas a la izquierda y GLB reabierto en Blender a la derecha."""
from fichero import carpeta,ficha
from pathlib import Path
from PIL import Image
p=Path(carpeta)
destino=p/'laminas'
def foto(n):return Image.open(next((p/'fotos').glob(n+'*.png'))).convert('RGB')
def recorta(a,x,y,w,h):
    return a.crop(tuple(round(d) for d in (x*a.width,y*a.height,(x+w)*a.width,(y+h)*a.height)))
def render(n):return Image.open(p/'datos'/'servicio'/('LOD0-'+n+'.png')).convert('RGB')
def fila(*imagenes):
    h=max(i.height for i in imagenes)
    cuadros=[i.resize((round(i.width*h/i.height),h),Image.Resampling.LANCZOS) for i in imagenes]
    salida=Image.new('RGB',(sum(i.width for i in cuadros),h))
    x=0
    for i in cuadros:salida.paste(i,(x,0));x+=i.width
    return salida
def guarda(n,*pares):
    filas=[fila(*par) for par in pares]
    ancho=max(i.width for i in filas)
    salida=Image.new('RGB',(ancho,sum(i.height for i in filas)),(104,104,104))
    y=0
    for i in filas:salida.paste(i,((ancho-i.width)//2,y));y+=i.height
    salida.save(destino/(n+'.jpg'),quality=96,subsampling=0)
m=ficha.sexo=='M'
a=foto('01')
b=foto('02')
t=foto('07')
centros=(.211,.503,.779) if m else (.203,.498,.792)
guarda('uniforme-01',tuple(i for k,n in enumerate(['frente','espalda','lado']) for i in (recorta(a,centros[k]-.117,0,.234,1),render(n))))
guarda('uniforme-02',tuple(i for k,n in enumerate(['tres','posterior']) for i in (recorta(b,.50*k,0,.50,1),render(n))))
guarda('uniforme-07',*((recorta(t,x,0,.34 if m else .49,.59 if m else .53),render(n)) for x,n in zip([.16,.5] if m else [.005,.503],['torso','dorso'])))
guarda('detalles', (render('casco'),render('mano'),render('rodillas')))
visor=Image.open(destino/'visor.jpg')
guarda('rostro-servicio',(foto('03'),visor.crop((0,0,600,600)),visor.crop((1806,1204,2406,1804))))
# Cada fila contiene foto aprobada, GLB anterior y GLB actual con el mismo encuadre.
antes=p/'datos'/'antes-campaña'
if (antes/'uniforme-01.jpg').exists():
    def anterior(n):return Image.open(antes/(n+'.jpg')).convert('RGB')
    def serie(n,pares):
        hoja=anterior('uniforme-'+n)
        x=y=0
        filas=[]
        for referencia,vista in pares:
            nueva=render(vista)
            altura=max(referencia.height,nueva.height)
            ancho=round(nueva.width*altura/nueva.height)
            if n=='07':x=hoja.width-ancho
            else:x+=round(referencia.width*altura/referencia.height)
            vieja=hoja.crop((x,y,x+ancho,y+altura))
            filas.append((referencia,vieja,nueva))
            if n=='07':y+=altura
            else:x+=ancho
        guarda('revision-'+n,*filas)
    serie('01',[(recorta(a,centros[k]-.117,0,.234,1),n) for k,n in enumerate(['frente','espalda','lado'])])
    serie('02',[(recorta(b,.50*k,0,.50,1),n) for k,n in enumerate(['tres','posterior'])])
    serie('07',[(recorta(t,x,0,.34 if m else .49,.59 if m else .53),n) for x,n in zip([.16,.5] if m else [.005,.503],['torso','dorso'])])
    vieja=anterior('detalles')
    guarda('revision-botas',(recorta(a,centros[0]-.094,.57,.188,.43),vieja.crop((vieja.width-810,0,vieja.width,1140)),render('rodillas')))
    for nombre in ('campaña','maniobras','visor','equipo','niveles','axilas'):
        if (antes/(nombre+'.jpg')).exists() and (destino/(nombre+'.jpg')).exists():
            guarda('cambio-'+nombre,(anterior(nombre),Image.open(destino/(nombre+'.jpg'))))
