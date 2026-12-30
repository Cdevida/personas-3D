"""Verificar el GLB de estudio, sus texturas y la cuenta por material."""
import json,struct
from pathlib import Path
from PIL import Image
from io import BytesIO
import numpy as np
d=Path('Personajes/Manuel/datos')
informe=[]
for gesto in ('cara','risa'):
    ruta=d/('control-'+gesto+'.glb')
    datos=ruta.read_bytes()
    longitud=struct.unpack_from('<I',datos,12)[0]
    doc=json.loads(datos[20:20+longitud])
    cuerpo=datos[20+longitud:]
    cuentas={}
    for m in doc['meshes']:
        for p in m['primitives']:
            mat=doc['materials'][p['material']]
            nombre=mat['name']
            cuentas[nombre]=cuentas.get(nombre,0)+doc['accessors'][p['indices']]['count']//3
            if nombre in ('mechon','fondo_peinado'):
                assert 'COLOR_0' not in p['attributes']
                tex=mat['pbrMetallicRoughness']['baseColorTexture']['index']
                vista=doc['bufferViews'][doc['images'][doc['textures'][tex]['source']]['bufferView']]
                i=vista.get('byteOffset',0)+8
                a=np.asarray(Image.open(BytesIO(cuerpo[i:i+vista['byteLength']])))
                assert a.shape[2]==4 and a[:,:,0].mean()>a[:,:,2].mean()+10
                if nombre=='mechon':
                    mat.update(alphaMode='BLEND',doubleSided=True)
                    mat.pop('alphaCutoff',None)
                    assert a[:,:,3].min()==0
    pelo=sum(cuentas[k] for k in ('mechon','fondo_peinado','goma'))
    assert pelo<=18000
    informe.append(f'{gesto} · recogido con goma {pelo}, estudio completo {sum(cuentas.values())}. {cuentas}')
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    ruta.write_bytes(struct.pack('<4sIIII',b'glTF',2,20+len(js)+len(cuerpo),len(js),0x4e4f534a)+js+cuerpo)
print(*informe,sep='\n')
(d/'triangulos.txt').write_text('\n'.join(informe)+'\n')
