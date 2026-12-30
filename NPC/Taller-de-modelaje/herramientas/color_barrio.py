"""Restituir en el canal principal el color por vértice de las fibras exportadas por Blender."""
import json,struct,sys
from pathlib import Path
import numpy as np

def corrige(ruta):
    bruto=ruta.read_bytes()
    largo=struct.unpack_from('<I',bruto,12)[0]
    datos=json.loads(bruto[20:20+largo])
    def matriz(indice):
        a=datos['accessors'][indice]
        v=datos['bufferViews'][a['bufferView']]
        k=28+largo+v.get('byteOffset',0)+a.get('byteOffset',0)
        tipo={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
        return np.frombuffer(bruto,offset=k,dtype=tipo,count=a['count']*4).reshape(-1,4)[:,:3]
    for m in datos['meshes']:
        for p in m['primitives']:
            if datos['materials'][p['material']]['name']!='mechon':continue
            a=p['attributes']
            if 'COLOR_1' in a and np.ptp(matriz(a['COLOR_0'])) == 0:
                a['COLOR_0'],a['COLOR_1']=a['COLOR_1'],a['COLOR_0']
            assert np.ptp(matriz(a['COLOR_0']))>0
    nuevo=json.dumps(datos,separators=(',',':'),ensure_ascii=False).encode()
    nuevo+=b' '*(-len(nuevo)%4)
    total=len(bruto)+len(nuevo)-largo
    ruta.write_bytes(bruto[:8]+struct.pack('<II',total,len(nuevo))+bruto[16:20]+nuevo+bruto[20+largo:])

if __name__=='__main__':
    for nombre in ('cara','risa'):
        corrige(Path(sys.argv[1])/('control-'+nombre+'.glb'))
