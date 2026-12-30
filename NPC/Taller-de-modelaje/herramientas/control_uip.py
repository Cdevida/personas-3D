"""Verificación del estudio previo al uniforme. Coordenadas de Blender en metros."""
from fichero import SAL, ficha, carpeta
from pathlib import Path
import numpy as np
from PIL import Image
import json, struct

ruta = Path(SAL)
a = np.load(ruta/'anatomia.npz')
q, v, w = a['q'], a['x'], a['W']
ancho = np.linalg.norm(q[11]-q[34])
razon = ancho/ficha.altura
informe = [f'Hombros {ancho*100:.2f} cm sobre {ficha.altura*100:.0f} cm, {100*razon:.2f} %']
assert .19 <= razon <= .215
for i in [11,34]:
    u, t = np.diff(q[i:i+3], axis=0)
    angulo = np.degrees(np.arccos(u@t/np.linalg.norm(u)/np.linalg.norm(t)))
    informe.append(f'Codo {i}, {angulo:.2f} grados')
    assert 12 <= angulo <= 20
# Extremos de la sección del tronco, sin peso dominante de brazo.
centro = (w[:,:4].sum(1) > .54) & (abs(v[:,0]) < ancho*.54)
tramo = (q[11,2]-v[:,2])/(q[11,2]-q[0,2]-.082)
informe.append('Tramo, anchura, saliente anterior y posterior en mm respecto al origen')
frentes=[]
for t in (.24,.35,.48,.60,.78,.88):
    puntos = v[centro & (abs(tramo-t)<.055)]*1000
    frente = -puntos[:,1].min()
    frentes.append(frente)
    informe.append(f'{t:.2f} {np.ptp(puntos[:,0]):.1f} {frente:.1f} {puntos[:,1].max():.1f}')
assert max(frentes[:2]) >= max(frentes[2:])-.5, frentes
with (ruta/'control-pelo.glb').open('rb') as archivo:
    archivo.seek(12)
    longitud, tipo = struct.unpack('<II', archivo.read(8))
    glb = json.loads(archivo.read(longitud))
n=0
for nodo in glb['nodes']:
    if 'mesh' not in nodo:continue
    assert nodo['extras']['recoger']==ficha.recoger
    malla = glb['meshes'][nodo['mesh']]
    assert malla['extras']['targetNames']==['corr_casco'] and malla['weights']==[0]
    for prim in malla['primitives']:
        acceso=glb['accessors'][prim['targets'][0]['POSITION']]
        assert max(abs(np.array(acceso['min']+acceso['max'])))>0
    n+=1
assert n
informe.append(f'{n} mallas de pelo con variante de casco en reposo a cero')
for nombre in ['frente-par','perfil-par','oblicua-par','nuca-par','lado-par','arriba-par','mano-par','cuerpo-par','encima-03','encima-04','visor-cara']:
    fichero = Path(carpeta)/'laminas'/(nombre+('.jpg' if nombre=='visor-cara' else '.png'))
    with Image.open(fichero) as im:im.verify()
informe.append('Diez láminas y visor comprobados')
print(*informe,sep='\n')
(ruta/'control-uip.txt').write_text('\n'.join(informe)+'\n')
