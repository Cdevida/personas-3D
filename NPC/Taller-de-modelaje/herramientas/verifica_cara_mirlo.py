"""Verificar el GLB que se entrega frente a la copia anterior a la edición."""
import cara_mirlo as c
import numpy as np
import struct,json,io
from PIL import Image
def estado(ruta):
    datos=ruta.read_bytes()
    n=struct.unpack_from('<I',datos,12)[0]
    c.g=json.loads(datos[20:20+n])
    c.b=datos[28+n:]
    assert c.g['buffers'][0]['byteLength']==len(c.b)
    def imagen(nombre):
        v=c.g['bufferViews'][next(i['bufferView'] for i in c.g['images'] if i['name']==nombre)]
        return c.b[v['byteOffset']:v['byteOffset']+v['byteLength']]
    materiales={m['name']:m for m in c.g['materials']}
    return ({(m,t['name']):c.tabla(p['attributes']['POSITION']).copy() for m,t,p in c.piezas()},
            imagen('mechon_c'),np.array(Image.open(io.BytesIO(imagen('iris'))))[:,:,3],materiales['mechon'])
for gesto in ('cara','risa'):
    previo,mechon,alpha,material=estado(c.r/('control-'+gesto+'.glb'))
    nuevo,pelo,canal,actual=estado(c.r/('nuevo-'+gesto+'.glb'))
    assert mechon==pelo and material==actual
    assert np.array_equal(alpha,canal)
    for k,v in previo.items():
        w=nuevo[k]
        assert np.isfinite(w).all()
        if k[0] in ('caida','tirantes','corto') or k[0].startswith('uña'):
            assert np.array_equal(v,w)
        if k[0]=='piel':
            x,y,z=((v-c.origen)*1000).T
            fijo=(y>38)|(y<-219)
            assert np.array_equal(v[fijo],w[fijo])
    print(gesto,'· bóveda, peinado, transparencia de ojos, cuerpo bajo el cuello y prenda sin cambios')
