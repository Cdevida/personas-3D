"""Muestras independientes de la foto, el frontal de Blender y la captura de Estudio."""
from fichero import ficha,carpeta
from pathlib import Path
from PIL import Image
import numpy as np
p=Path(carpeta)
d=p/'datos'
def muestra(im,coords,k):
    return np.array([np.asarray(im.crop((x-k,y-k,x+k,y+k)).convert('RGB')).mean((0,1)) for x,y in coords])
if __name__=='__main__':
    a=muestra(Image.open(p/'fotos/03-cara-frente.png'),ficha.muestras,22)
    b=muestra(Image.open(d/'frente.png'),ficha.muestras,22)
    lineas=['Medias sRGB en frente, mejilla derecha y cuello. Foto y Blender 44 × 44, visor 28 × 28.']
    valores=[('Foto',a,ficha.muestras),('Blender',b,ficha.muestras)]
    visor=p/'laminas/visor-cara.jpg'
    if visor.exists():valores.append(('Estudio',muestra(Image.open(visor),ficha.visor,14),ficha.visor))
    for n,v,c in valores:
        lineas.extend([n+' '+str(c),str(v.round(1)),f'Diferencia máxima {abs(v-a).max():.2f}',str((v-a).round(1))])
    texto='\n'.join(lineas)+'\n'
    print(texto)
    (d/'color.txt').write_text(texto)
