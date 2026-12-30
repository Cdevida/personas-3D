"""Mide deltoides y altura de la cabeza en la imagen frontal a 1,6 cabezas."""
from fichero import ficha,carpeta,SAL
from PIL import Image
import numpy as np
def mide(foto,region):
    a=np.asarray(foto.convert('RGB'),float)
    mascara=np.linalg.norm(a-a[:,:8].mean((0,1)),axis=2)> 30
    corona=np.where(mascara.sum(1)>foto.width*.03)[0][0]
    x=foto.width//2
    i,j=[round(foto.height*r/1024) for r in region]
    menton=i+np.argmin(a[i:j,x-8:x+8].mean((1,2)))
    alto=menton-corona
    y=round(corona+alto*1.6)
    cols=np.where(mascara[y])[0]
    ancho=cols[-1]-cols[0]+1
    return f'Coronilla {corona}, sombra bajo la barbilla {menton}, fila {y}, anchura {ancho} / {alto} = {ancho/alto:.2f} cabezas'
foto=Image.open(carpeta+'/fotos/01-cuerpo.png').crop(ficha.recorte_cuerpo)
a=mide(foto,(146,172))
b=mide(Image.open(SAL+'cuerpo.png'),(139,174))
informe='Foto 01. '+a+'\nEstudio. '+b+'\n'
print(informe)
datos=np.load(SAL+'anatomia.npz')
q=datos['q']
for i in [11,34]:
    u,v=np.diff(q[i:i+3],axis=0)
    angulo=np.degrees(np.arccos(np.clip(u@v/np.linalg.norm(u)/np.linalg.norm(v),-1,1)))
    informe+=f'Codo {i}. Flexión {angulo:.1f}°\n'
informe+=f'Distancia entre centros articulares de hombros {100*np.linalg.norm(q[11]-q[34]):.1f} cm\n'
open(SAL+'hombros.txt','w').write(informe)
if getattr(ficha,'militar',False):
    from compara import compara
    compara('costado','01-cuerpo',ficha.recorte_perfil,'estudio')
