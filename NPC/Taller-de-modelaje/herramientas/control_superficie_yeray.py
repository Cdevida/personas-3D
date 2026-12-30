"""Verificar el perímetro de la intervención antes de sustituir los GLB."""
import remate_yeray as r
import numpy as np
from comprueba import lee,dat
import shutil
instala='instala' in r.argumentos
copias=[]
for n in ('LOD0','LOD1','LOD2','cine','cuerpo'):
    r.carga(n)
    destino=r.P/'modelo'/r.ruta.name
    origen=r.P/'datos'/('remate-'+n+'.glb') if instala else destino
    g,b=lee(origen)
    assert g['nodes']==r.g['nodes'] and g['animations']==r.g['animations']
    assert g['materials'][:len(r.g['materials'])]==r.g['materials']
    rostro=r.piezas['cabeza']['attributes']
    editables=[r.g['accessors'][rostro[k]]['bufferView'] for k in ('POSITION','NORMAL')]
    editables.extend(r.g['images'][i]['bufferView'] for i in [0,2])
    editables.extend(r.g['accessors'][r.piezas[k]['indices']]['bufferView'] for k in ('ceja','oro') if k in r.piezas)
    for i in range(len(r.g['bufferViews'])):
        if i in editables:continue
        v=g['bufferViews'][i]
        j=v.get('byteOffset',0)
        assert r.bloque(i)==b[j:j+v['byteLength']],(n,i)
    v=r.pos('cabeza')
    x,y,z=v.T
    pabellon=(abs(x)>63)&(y>1603)&(y<1689)&(z>18)&(z<71)
    for k in ('POSITION','NORMAL'):
        cambio=np.any(r.atributo('cabeza',k)!=dat(g,b,rostro[k]),1)
        assert not np.any(cambio&~pabellon)
    total=sum(g['accessors'][q['indices']]['count']//3 for m in g['meshes'] for q in m['primitives'])
    assert total<={'LOD0':90000,'LOD1':40000,'LOD2':15000}.get(n,1000000)
    print(n,total,'triángulos. Rostro fuera de la oreja y movimientos intactos.')
    copias.append((origen,destino))
if instala:
    for origen,destino in copias:origen.replace(destino)
