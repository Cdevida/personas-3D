"""Verificar las diez láminas y los GLB de estudio, sin pedir niveles de juego."""
from PIL import Image
from pathlib import Path
import json,struct
for n in ('Rosalia','Anselmo'):
    p=Path('Personajes',n)
    d=p/'datos'
    l=p/'laminas'
    lista=[x+'-par.png' for x in ('frente','oblicua','perfil','cuerpo','costado','mano','lado','nuca','arriba')]+['risa.png']
    for f in lista+['encima-01.png','encima-03.png','encima-04.png','gris.png','color.png','visor-cara.jpg','escalas.jpg']:
        with Image.open(l/f) as im:im.verify()
    print(n,len(lista),'láminas')
    for tipo in ['cara','risa']:
        b=(d/f'control-{tipo}.glb').read_bytes()
        cab,version,tam,k=struct.unpack_from('<4sIII',b)
        assert cab==b'glTF' and tam==len(b) and version==2
        g=json.loads(b[20:20+k])
        total=0
        for m in g['meshes']:
            for prim in m['primitives']:
                mat=g['materials'][prim['material']]
                if mat['name']!='mechon':continue
                assert 'COLOR_0' not in prim['attributes'] and 'NORMAL' in prim['attributes']
                assert 'baseColorTexture' in mat['pbrMetallicRoughness']
                total+=g['accessors'][prim['indices']]['count']//3
        assert 0<total<=18000
        print(tipo,total)
    print((d/'control.txt').read_text())
    lineas=(d/'color.txt').read_text().split('Estudio ·')[-1].splitlines()
    print(lineas[1])
    print((d/'anchos-gris.txt').read_text())
