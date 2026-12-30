"""Verificar el cabello por material, incluidos los mapas de hebras."""
import sys
from pathlib import Path
from fichero import carpeta
sys.argv=sys.argv[:1]
from comprueba import lee,dat
import numpy as np
p=Path(carpeta)
def cabello(ruta):
    g,b=lee(ruta)
    salida={}
    for m in g['meshes']:
        for prim in m['primitives']:
            mat=g['materials'][prim['material']]
            if prim['extras']['nombre']!='pelo' or mat['name']=='ceja':continue
            for n,i in dict(prim['attributes'],indices=prim['indices']).items():
                salida[mat['name'],n]=dat(g,b,i)
            t=mat['pbrMetallicRoughness'].get('baseColorTexture')
            if t:
                im=g['images'][g['textures'][t['index']]['source']]
                v=g['bufferViews'][im['bufferView']]
                k=v.get('byteOffset',0)
                salida[mat['name'],'mapa']=np.frombuffer(b[k:k+v['byteLength']],np.uint8)
    return salida
for f in sorted((p/'modelo').glob('*.glb')):
    a=cabello(p/'remate/antes'/f.name)
    b=cabello(f)
    print(f.name,len(a),[k for k in a.keys()|b.keys() if k not in a or k not in b or not np.array_equal(a[k],b[k])])
