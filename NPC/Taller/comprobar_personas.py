"""Verifica el contrato de los doce GLB comparándolos con los originales."""
from pathlib import Path
import sys
raiz=Path(__file__).resolve().parent
sys.path.insert(0,str(raiz/'py'))
import numpy as np
sys.path.insert(0,str(raiz/'fabrica'))
from conserva import original,separa,brazos
from lectura import lee,datos

edades={'Policia_Mateo':34,'Policia_Lucia':29,'Policia_Ramon':52,'Ciudadana_Carmen':41}
destino=Path(sys.argv[1]) if len(sys.argv)>1 else raiz.parent/'Personajes'

def comprueba_prendas(g,b,o,a):
    import io
    from PIL import Image,ImageDraw
    def imagen(modelo,binario,canal):
        m=modelo['meshes'][0]['primitives'][1]
        mat=modelo['materials'][m['material']]
        referencia=mat.get(canal) or mat['pbrMetallicRoughness'][canal]
        im=modelo['images'][modelo['textures'][referencia['index']]['source']]
        v=modelo['bufferViews'][im['bufferView']]
        j=v.get('byteOffset',0)
        return binario[j:j+v['byteLength']]
    for canal in ('normalTexture','metallicRoughnessTexture','occlusionTexture'):
        assert imagen(g,b,canal)==imagen(o,a,canal)
    antes=imagen(o,a,'baseColorTexture')
    ahora=imagen(g,b,'baseColorTexture')
    if not o['scenes'][0]['extras']['id'].startswith('Policia'):
        assert antes==ahora
        return
    original=Image.open(io.BytesIO(antes)).convert('RGB')
    nueva=Image.open(io.BytesIO(ahora)).convert('RGB')
    assert nueva.size==original.size
    uv,piel=brazos(o,a)
    mascara=Image.new('1',original.size)
    dibujo=ImageDraw.Draw(mascara)
    for t in uv[~piel]*original.width:
        dibujo.polygon(t.ravel().tolist(),1)
    diferencia=np.any(np.asarray(original)!=np.asarray(nueva),axis=2)
    assert not (diferencia & np.asarray(mascara)).any(),'Han cambiado píxeles de la ropa'

def comprueba(nombre,lod):
    archivo=destino/nombre/f'{nombre}_LOD{lod}.glb'
    g,b=lee(archivo)
    o,a=original(nombre,lod)
    d=lambda i:datos(g,b,i)
    ref=lambda i:datos(o,a,i)
    assert g['nodes']==o['nodes'] and g['skins'][0]['joints']==o['skins'][0]['joints']
    assert all(g['nodes'][i]['name'].startswith('Bip01 ') for i in g['skins'][0]['joints'])
    assert np.array_equal(d(g['skins'][0]['inverseBindMatrices']),ref(o['skins'][0]['inverseBindMatrices']))
    extras=g['scenes'][0]['extras']
    assert extras==o['scenes'][0]['extras'] and extras['id']==nombre and extras['edad']==edades[nombre]
    assert len(g['animations'])==53 and set(extras['movimientos'])=={m['name'] for m in g['animations']}
    for x,y in zip(g['animations'],o['animations'],strict=True):
        assert x['name']==y['name'] and x['channels']==y['channels']
        for s,t in zip(x['samplers'],y['samplers'],strict=True):
            assert s.get('interpolation')==t.get('interpolation')
            for k in ('input','output'):
                assert np.array_equal(d(s[k]),ref(t[k])),(x['name'],k)
                for campo in ('componentType','normalized','type'):
                    assert g['accessors'][s[k]].get(campo)==o['accessors'][t[k]].get(campo)
    assert all('bufferView' in im and 'uri' not in im for im in g['images'])
    assert all(v.get('byteOffset',0)+v['byteLength']<=len(b) for v in g['bufferViews'])
    m=g['meshes'][0]
    nombres=m.get('extras',{}).get('targetNames',[])
    assert nombres==o['meshes'][0].get('extras',{}).get('targetNames',[])
    assert len(nombres)==len(m.get('weights',[]))==(16 if lod<2 else 0)
    magnitudes=np.zeros(len(nombres))
    total=pelo=0
    for p in m['primitives']:
        material=g['materials'][p['material']]
        indices=d(p['indices']).ravel()
        assert len(indices)%3==0
        total+=len(indices)//3
        if material['name'] in ('Pelo','Nacimiento'):
            pelo+=len(indices)//3
            if material['name']=='Pelo':assert material.get('alphaMode','OPAQUE')=='OPAQUE'
        atributos=p['attributes']
        n=len(d(atributos['POSITION']))
        assert indices.max()<n
        if material['name'].endswith('_head'):
            esquinas=d(atributos['POSITION'])[indices.reshape(-1,3)]
            assert np.linalg.norm(esquinas-np.roll(esquinas,1,axis=1),axis=2).max()<.10
        for i in atributos.values():
            assert len(d(i))==n and np.isfinite(d(i)).all()
        assert np.allclose(np.linalg.norm(d(atributos['NORMAL']),axis=1),1,atol=.001)
        for i in [atributos['POSITION']]+[t['POSITION'] for t in p.get('targets',[])]:
            v=d(i)
            a_pos=g['accessors'][i]
            assert np.allclose(v.min(0),a_pos['min'],atol=1e-6) and np.allclose(v.max(0),a_pos['max'],atol=1e-6)
        assert d(atributos['JOINTS_0']).max()<len(g['skins'][0]['joints'])
        assert np.allclose(d(atributos['WEIGHTS_0']).sum(1),1,atol=.0002)
        assert len(p.get('targets',[]))==len(nombres)
        for j,t in enumerate(p.get('targets',[])):
            q=d(t['POSITION'])
            assert q.shape==(n,3) and np.isfinite(q).all()
            magnitudes[j]=max(magnitudes[j],np.max(abs(q[indices])))
    assert np.all(magnitudes>1e-5),dict(zip(nombres,magnitudes))
    # Cada esquina vestida conserva sus UV, sus normales y sus pesos óseos.
    t,h=separa(o,a)
    cuerpo=m['primitives'][1]
    for clave,i in cuerpo['attributes'].items():
        assert np.array_equal(d(i)[d(cuerpo['indices']).ravel()],ref(o['meshes'][0]['primitives'][1]['attributes'][clave])[t[~h].ravel()])
    comprueba_prendas(g,b,o,a)
    assert 0<pelo<=22000 and 'Pelo' in [m['name'] for m in g['materials']]
    if lod==0:
        assert total<=(72000 if nombre.endswith('Carmen') else 65000)
        assert archivo.stat().st_size<=16000000
    print(f'{archivo.stem:25} {total:5} triángulos, {pelo:5} de pelo, {archivo.stat().st_size/1e6:5.2f} MB, 53 movimientos, {len(nombres):2} gestos')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Ejecutar sin -O para activar las comprobaciones')
    assert len(list(destino.glob('*/*.glb')))==12
    for nombre in edades:
        assert len(list((destino/nombre).glob('*.glb')))==3
        for lod in range(3):comprueba(nombre,lod)
