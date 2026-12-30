"""Contraste de la manga en la 07 y con luz Estudio, y paso aproximado de cuadrícula."""
from fichero import carpeta,ficha
from pathlib import Path
import numpy as np
from PIL import Image
p=Path(carpeta)
def muestra(ruta,caja):
    a=np.asarray(Image.open(ruta).convert('RGB').crop(caja),float)
    return a.mean((0,1)).round().astype(int)
m=ficha.sexo=='M'
print('Media RGB en la manga. El encuadre y los pliegues cambian entre tomas.')
print('07',muestra(next((p/'fotos').glob('07*.png')),(690,293,725,384) if m else (633,293,676,394)))
for d in [p/'datos'/'antes-campaña',p/'laminas']:
    if (d/'campaña.jpg').exists():print(d.name,muestra(d/'campaña.jpg',(98,997,137,1142)))
# Medición en la propia foto. Usar la altura de la bandera porque el ancho está escorzado.
x,y=(670,163) if m else (594,135)
a=np.asarray(Image.open(next((p/'fotos').glob('07*.png'))).convert('RGB').crop((x,y,x+75,y+90)),float)
r,g,b=a.transpose(2,0,1)
puntos=np.argwhere((r>109)&(r>1.8*b)&((g<r*.42)|(g>r*.68))&(b<70))
ejes=np.linalg.eigh(np.cov(puntos.T))[1]
alto=np.ptp(np.percentile(puntos@ejes,[1,99],axis=0),axis=0).max()+1
print('Altura visible de la bandera en px y nominal en mm',round(float(alto),1),56)
# Conteo manual del paso en el antebrazo y en la muestra plana.
print('Paso aproximado sobre la manga en mm',round((3 if m else 4)*56/float(alto),1))
print('Paso de la macro de 07 en mm',round((11 if m else 16)*(1000*ficha.repeticion[0])/(1008 if m else 1440),1))
