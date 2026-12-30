"""Verificar que se mantienen los datos binarios ajenos a la superficie."""
import sys
n=sys.argv[1]
sys.argv=sys.argv[:1]
from comprueba import lee
from pathlib import Path
for archivo in sorted((Path('Registro/piel-ab')/n/'antes/modelo').glob('*.glb')):
    g,b=lee(archivo)
    nuevo,datos=lee(Path('Personajes')/n/'modelo'/archivo.name)
    def lee_bloque(doc,binario,i):
        v=doc['bufferViews'][i]
        j=v.get('byteOffset',0)
        return binario[j:j+v['byteLength']]
    cambia={g['images'][i]['bufferView'] for i in [0,1,2]}
    if n=='Begona':
        ceja=next(p for p in g['meshes'][0]['primitives'] if g['materials'][p['material']]['name']=='ceja_uip')
        cambia.add(g['accessors'][ceja['attributes']['POSITION']]['bufferView'])
    for i in range(len(g['bufferViews'])):
        if i not in cambia:
            assert lee_bloque(g,b,i)==lee_bloque(nuevo,datos,i),(archivo,i)
    for k in ('nodes','skins','animations','scenes','textures'):
        assert g[k]==nuevo[k],k
    for m,t in zip(g['materials'],nuevo['materials']):
        if m['name'] not in ['ceja_uip','cabeza','cuerpo']:assert m==t
    print(archivo.stem,'· sin cambios fuera de las superficies previstas')
