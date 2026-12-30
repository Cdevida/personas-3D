"""Registro de los retratos GEO a la misma escala que la cámara de estudio."""
from PIL import Image,ImageOps
from fichero import ficha,carpeta,SAL
import retrato,sys
def textura():
    original=retrato.foto
    def foto(nombre):
        a=original(nombre)
        return ImageOps.fit(a,(1086,1448)) if nombre=='03-cara-frente' else a
    retrato.foto=foto
    retrato.piel()
    matiza()
    retrato.atlas()
    retrato.dorso()

def ojos():
    from cotas import par,pupilas,transforma
    foto,modelo=par('frente')
    p,q=pupilas(foto),pupilas(modelo)
    k=(p[1]-p[0])/(q[1]-q[0])
    modelo=transforma(modelo,k,p.mean()-k*q.mean())
    x,y=round(p.mean().real),round(p.mean().imag)
    lamina=Image.new('RGB',(1080,728),'#747474')
    for j,im in enumerate((foto,modelo)):
        lamina.paste(im.crop((x-270,y-108,x+270,y+72)).resize((1080,360),Image.Resampling.LANCZOS),(0,j*368))
    lamina.save(carpeta+'/laminas/ojos.png')
if 'ojos' in sys.argv:ojos()

def matiza():
    import numpy as np
    # Compensar el distinto balance de color del atlas de la cara y del cuerpo.
    for nombre,factor in [('piel_cabeza',ficha.tono_cara),('piel_cuerpo',ficha.tono_cuerpo)]:
        a=retrato.matriz(Image.open(SAL+nombre+'.png'))
        a*=factor
        retrato.salida(nombre,a)
    retrato.iris()
    a=retrato.matriz(Image.open(SAL+'iris.png'))
    a[:,:,:3]*=1.23
    retrato.salida('iris',a)
if 'textura' in sys.argv:textura()

def arcilla():
    a=Image.new('L',(2434,1448),110)
    for nombre,x,ancho in [('frente',0,900),('oblicua',900,1003),('cuerpo',1903,531)]:
        b=Image.open(SAL+nombre+'.png').convert('L')
        b=b.crop((93,0,993,1448)) if x==0 else b.resize((ancho,1003 if x==900 else 1448))
        a.paste(b,(x,(1448-b.height)//2))
    a.save(carpeta+'/laminas/gris.png')

def verifica():
    import json,struct,numpy as np
    from pathlib import Path
    datos=Path(SAL)
    nombres=[n+'-par.png' for n in ('arriba','cuerpo','frente','mano','lado','nuca','perfil','oblicua')]
    nombres+=['encima-03.png','encima-04.png','visor-cara.jpg','ojos.png']
    if not ficha.barba:nombres.append('gris.png')
    for n in nombres:
        with Image.open(Path(carpeta)/'laminas'/n) as im:im.verify()
    with (datos/'control-pelo.glb').open('rb') as f:
        f.seek(12)
        largo,tipo=struct.unpack('<II',f.read(8))
        glb=json.loads(f.read(largo))
    nodos=[n for n in glb['nodes'] if n.get('extras',{}).get('recoger')==ficha.recoger]
    assert nodos and all('corr_casco' in glb['meshes'][n['mesh']]['extras']['targetNames'] for n in nodos)
    q=np.load(datos/'anatomia.npz')['q']
    porcentaje=100*np.linalg.norm(q[11]-q[34])/ficha.altura
    print(len(nombres),'láminas comprobadas.',len(nodos),'mallas recogibles. Hombros',round(porcentaje,2),'%')
    assert (19 if ficha.barba else 18)<=porcentaje<=21.5
    for i in [11,34]:
        u,v=np.diff(q[i:i+3],axis=0)
        assert 12<=np.degrees(np.arccos(u@v/np.linalg.norm(u)/np.linalg.norm(v)))<=20
if 'arcilla' in sys.argv:arcilla()
if 'verifica' in sys.argv:verifica()

def cuerpo_entero():
    # Las manos equipadas sobresalen de la proporción de las láminas de campaña.
    # Ampliar el lienzo sin cambiar la escala vertical ni recortar los dedos.
    foto=retrato.foto('01-cuerpo')
    modelo=Image.open(SAL+'cuerpo.png').convert('RGB')
    centro=(ficha.recorte_cuerpo[0]+ficha.recorte_cuerpo[2])//2
    ancho=round(400*modelo.height/foto.height)
    foto=foto.crop((centro-200,0,centro+200,foto.height)).resize((ancho,modelo.height),Image.Resampling.LANCZOS)
    par=Image.new('RGB',(2*ancho,modelo.height),modelo.getpixel((0,0)))
    par.paste(foto)
    par.paste(modelo,(ancho+(ancho-modelo.width)//2,0))
    par.save(carpeta+'/laminas/cuerpo-par.png')
if 'entero' in sys.argv:cuerpo_entero()

def nacimiento():
    import numpy as np
    from cotas import par,pupilas,transforma
    foto,modelo=par('frente')
    p,q=pupilas(foto),pupilas(modelo)
    k=(p[1]-p[0])/(q[1]-q[0])
    modelo=transforma(modelo,k,p.mean()-k*q.mean())
    x,y=round(p.mean().real),round(p.mean().imag)
    # Desde la frente hacia arriba hasta localizar una banda continua oscura.
    filas=[]
    for im in [foto,modelo]:
        l=np.asarray(im.convert('L'),float)
        filas.append([y-145-int(np.argmax(np.median(l[y-145:80:-1,x+i-8:x+i+9],axis=1)<105)) for i in [-140,-85,-40,0,40,85,140]])
    print('Nacimiento a −140, −85, −40, 0, 40, 85 y 140 px del eje. Foto y modelo',filas)
    with open(SAL+'cotas.txt','a') as f:
        print('Nacimiento a −140, −85, −40, 0, 40, 85 y 140 px del eje. Foto y modelo',filas,file=f)
if 'entero' in sys.argv:nacimiento()

def proporcion():
    # El fondo del tríptico GEO cambia de brillo a ambos lados de la cabeza.
    # Medir el casco por luminancia, sin confundir el gradiente con la coronilla.
    from pathlib import Path
    import numpy as np
    centro=sum(ficha.recorte_cuerpo[::2])//2
    a=np.asarray(retrato.foto('01-cuerpo').convert('L'))[:,centro-200:centro+200]
    borde=np.flatnonzero((a<105).sum(1)>10)
    casco=int(borde[0])
    suela=int(borde[-1])
    q=np.load(SAL+'anatomia.npz')['q']
    destino=Path(SAL+'hombros.txt')
    filas=destino.read_text().splitlines()
    filas[0]=f'Foto 01 con equipo. Cima del casco {casco}, suela {suela}, altura {suela-casco} px.'
    filas=filas[:5]+[f'Separación de hombros sobre la estatura {100*np.linalg.norm(q[11]-q[34])/ficha.altura:.2f} %.']
    destino.write_text('\n'.join(filas)+'\n')
if 'entero' in sys.argv or 'medidas' in sys.argv:proporcion()
