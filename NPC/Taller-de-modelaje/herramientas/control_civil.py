"""Verificación de las láminas y la postura en la fase de estudio."""
from fichero import ficha,carpeta
from pathlib import Path
from PIL import Image
import numpy as np
raiz=Path(carpeta)
destino=raiz/'datos'
nombres=['frente','perfil','oblicua','nuca','lado','arriba','cuerpo','mano']
archivos=[n+'-par.png' for n in nombres]+['encima-03.png','encima-04.png','visor-cara.jpg']
if not ficha.barba:archivos.append('gris.png')
for nombre in archivos:
    with Image.open(raiz/'laminas'/nombre) as im:
        im.verify()
for nombre in ('control-cara.glb','control-risa.glb','estudio.blend','gris-03.png','gris-04.png','visor-risa.jpg','visor-cuerpo.jpg'):
    assert (destino/nombre).stat().st_size>10000,nombre
a=np.load(destino/'anatomia.npz')
q=a['q']
porcentaje=100*np.linalg.norm(q[11]-q[34])/ficha.altura
lo,hi=(19,21.5) if ficha.barba else (18,20.5)
assert lo<=porcentaje<=hi
lineas=[f'{len(archivos)} láminas verificadas. Hombros {porcentaje:.2f} % de la altura.']
for j in (11,34):
    u,v=np.diff(q[j:j+3],axis=0)
    ang=np.degrees(np.arccos((u@v)/np.linalg.norm(u)/np.linalg.norm(v)))
    assert 12<=ang<=20
    lineas.append(f'Codo {j}, {ang:.2f} grados.')
lineas.append((destino/'cotas.txt').read_text())
print(*lineas,sep='\n')
(destino/'control-civil.txt').write_text('\n'.join(lineas))
