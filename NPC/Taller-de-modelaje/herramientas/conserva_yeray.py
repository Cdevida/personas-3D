"""Verifica las partes aprobadas antes de instalar los cinco niveles."""
import sys
instalar='instalar' in sys.argv
sys.argv=sys.argv[:1]
from comprueba import lee,dat,np
from pathlib import Path
p=Path('Personajes/Yeray')
def piezas(g):
    return {g['materials'][q['material']]['name']:q for q in g['meshes'][0]['primitives']}
def datos(q):
    yield q['indices']
    yield from q['attributes'].values()
    for t in q['targets']:yield from t.values()
def imagen(g,b,i):
    v=g['bufferViews'][g['images'][i]['bufferView']]
    j=v.get('byteOffset',0)
    return b[j:j+v['byteLength']]
rutas=[]
for ruta in sorted(Path('Registro/antes-cara-yeray/modelo').glob('*.glb')):
    nivel=ruta.stem.split('_')[-1]
    destino=p/'modelo'/ruta.name
    prueba=p/'datos'/('prueba-'+nivel+'.glb') if instalar else destino
    g,b=lee(prueba)
    h,o=lee(ruta)
    assert h['nodes']==g['nodes']
    for i in range(2,len(g['images'])):assert imagen(g,b,i)==imagen(h,o,i)
    assert piezas(g).keys()==piezas(h).keys()
    for n,q in piezas(g).items():
        if n in ('cabeza','cuerpo','ojos','pestanas','ceja','lengua','esmalte_dental','dientes','paladar'):continue
        for i,j in zip(datos(q),datos(piezas(h)[n]),strict=True):
            assert np.array_equal(dat(g,b,i),dat(h,o,j)),(n,i)
    def cuenta(n):return g['accessors'][piezas(g)[n]['indices']]['count']//3
    total=sum(cuenta(n) for n in piezas(g))
    pelo=sum(cuenta(n) for n in ('mechon','brillo'))
    print(nivel,total,'triángulos, láminas',pelo)
    assert total<={'LOD0':90000,'LOD1':40000,'LOD2':15000}.get(nivel,1000000) and pelo<=18000
    rutas.append((prueba,destino))
assert len(rutas)==5
if instalar:
    for prueba,destino in rutas:prueba.replace(destino)
