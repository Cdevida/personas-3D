"""Intersección exacta entre el pelo comprimido y las piezas solidarias de la cabeza."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from fichero import carpeta
sys.argv=sys.argv[:1]
from comprueba import lee,dat
from mathutils.bvhtree import BVHTree
for ruta in sorted(Path(carpeta,'modelo').glob('*.glb')):
    if 'cuerpo' in ruta.stem: continue
    g,b=lee(ruta)
    def grupos(nombre):
        return next(m['primitives'] for m in g['meshes'] if m.get('name')==nombre)
    def material(p):return g['materials'][p['material']]['name']
    def arbol(p):
        v=dat(g,b,p['attributes']['POSITION']).copy()
        if 'targets' in p:v+=dat(g,b,p['targets'][0]['POSITION'])
        return BVHTree.FromPolygons(v.tolist(),dat(g,b,p['indices']).reshape(-1,3).tolist(),all_triangles=True)
    casco=[(material(p),arbol(p)) for p in grupos('casco')]
    total=0
    for p in grupos('cabello'):
        pelo=arbol(p)
        for k,m in casco:
            n=len(m.overlap(pelo))
            if n:print(ruta.stem,material(p),k,n)
            total+=n
    print(ruta.stem,'pares en contacto o cruce',total)
