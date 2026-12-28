"""Lectura de los accesores contiguos y dispersos de la fábrica."""
import json, struct
import numpy as np

def lee(p):
    d=p.read_bytes()
    marca,version,total,n=struct.unpack_from('<4sIII',d)
    assert (marca,version,total)==(b'glTF',2,len(d))
    return json.loads(d[20:20+n]),d[28+n:]

def datos(g,b,i):
    a=g['accessors'][i]
    def bloque(v,t):
        vista=g['bufferViews'][v['bufferView']]
        tipos={5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
        return np.frombuffer(b,dtype=tipos[t],count=vista['byteLength']//np.dtype(tipos[t]).itemsize,offset=vista.get('byteOffset',0))
    if 'bufferView' in a:
        return bloque(a,a['componentType']).reshape(a['count'],-1)
    z=np.zeros((a['count'],3),'f')
    if 'sparse' in a:
        s=a['sparse']
        z[bloque(s['indices'],s['indices']['componentType'])]=bloque(s['values'],5126).reshape(-1,3)
    return z
