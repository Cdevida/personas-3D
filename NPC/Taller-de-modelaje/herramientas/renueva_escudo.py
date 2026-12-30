"""Reexportar solo el escudo. Comparar byte a byte todos los demás datos del GLB."""
from pathlib import Path
import struct,json,sys
from escudo_talla import geometria
import numpy as np
import copy
raiz=Path('Registro/antes-escudo')
def lee(p):
    with p.open('rb') as f:
        n=struct.unpack('<I',f.read(20)[12:16])[0]
        g=json.loads(f.read(n))
        f.read(8)
        return g,f.read()
def trozo(g,b,i):
    v=g['bufferViews'][i]
    j=v.get('byteOffset',0)
    return memoryview(b)[j:j+v['byteLength']]
def genera(p,salida):
    antes,b=lee(p)
    g=copy.deepcopy(antes)
    m=next(m for m in g['meshes'] if m['name']=='escudo')
    datos=geometria(dict(LOD0=2048,LOD1=1024,LOD2=512,cine=4096)[p.stem.split('_')[-1]])
    cambios={}
    ids=set()
    for pr in m['primitives']:
        k=g['materials'][pr['material']]['name']
        if k not in datos:continue
        v,n,u,t=datos.pop(k)
        for i,a in [(pr['attributes']['POSITION'],v),(pr['attributes']['NORMAL'],n),(pr['attributes']['TEXCOORD_0'],u),(pr['indices'],t.ravel())]:
            ac=g['accessors'][i]
            assert ac.get('byteOffset',0)==0
            x=a.astype({5126:'<f4',5123:'<u2',5125:'<u4'}[ac['componentType']])
            assert np.isfinite(x).all()
            ac['count']=len(x)
            if 'min' in ac:ac.update(min=x.min(0).tolist(),max=x.max(0).tolist())
            cambios[ac['bufferView']]=x.tobytes()
            ids.add(i)
    assert not datos
    binario=bytearray()
    for i,v in enumerate(g['bufferViews']):
        d=cambios.get(i,trozo(antes,b,i))
        v.update(byteOffset=len(binario),byteLength=len(d))
        binario+=d
        binario+=bytes(-len(binario)%4)
    g['buffers'][0]['byteLength']=len(binario)
    j=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
    j+=b' '*(-len(j)%4)
    tmp=salida.with_suffix('.provisional')
    with tmp.open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(binario),len(j),b'JSON'))
        f.write(j)
        f.write(struct.pack('<I4s',len(binario),b'BIN\0'))
        f.write(binario)
    nuevo,c=lee(tmp)
    assert nuevo==g
    for k in antes.keys()-{'accessors','buffers','bufferViews'}:assert antes[k]==nuevo[k],k
    for i,a in enumerate(antes['accessors']):
        if i not in ids:assert nuevo['accessors'][i]==a and a['bufferView'] not in cambios
    for i in range(len(antes['bufferViews'])):
        if i not in cambios:assert trozo(antes,b,i)==trozo(nuevo,c,i)
    for m in g['meshes']:
        if m['name']=='escudo':continue
        for pr in m['primitives']:
            for i in [*pr['attributes'].values(),pr['indices'],*[i for t in pr.get('targets',[]) for i in t.values()]]:
                assert i not in ids
    tri=sum(g['accessors'][pr['indices']]['count']//3 for m in g['meshes'] for pr in m['primitives'])
    assert tri<={'LOD0':90000,'LOD1':40000,'LOD2':15000,'cine':1000000}[p.stem.split('_')[-1]]
    print(p.name,tri,'triángulos. Idénticas',', '.join(m['name'] for m in g['meshes'] if m['name']!='escudo'))
    tmp.replace(salida)
for nombre in sys.argv[1:]:
    for p in sorted(raiz.glob('UIP_'+nombre+'_*.glb')):
        salida=Path('Personajes',nombre,'modelo',p.name)
        if p.stem.endswith('cuerpo'):
            assert p.read_bytes()==salida.read_bytes()
            print(p.name,'íntegro')
        else:genera(p,salida)
