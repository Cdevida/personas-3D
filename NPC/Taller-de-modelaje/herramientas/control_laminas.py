"""Comprueba la sustitución antes de pasar los diez modelos al visor."""
from exporta_laminas import *
from io import BytesIO
from shutil import copyfile

def bloque(g,b,i):
    v=g['bufferViews'][i]
    j=v.get('byteOffset',0)
    return b[j:j+v['byteLength']]

def revisa(original,nuevo):
    g,b=lee(nuevo)
    h,d=lee(original)
    for k in ('nodes','animations','skins','scenes','textures'):
        assert g[k]==h[k],k
    tri=0
    pelo=0
    nivel=original.stem.split('_')[-1]
    for m,m0 in zip(g['meshes'],h['meshes'],strict=True):
        for p,q in zip(m['primitives'],m0['primitives'],strict=True):
            mat=g['materials'][p['material']]
            cuenta=g['accessors'][p['indices']]['count']//3
            tri+=cuenta
            if mat['name'] not in ('mechon','brillo'):
                assert p==q and mat==h['materials'][q['material']]
                for i in [*p['attributes'].values(),p['indices'],*(x['POSITION'] for x in p.get('targets',[]))]:
                    assert np.array_equal(dat(g,b,i),dat(h,d,i))
                continue
            pelo+=cuenta
            a=p['attributes']
            assert np.all(dat(g,b,a['JOINTS_0'])[:,0]==5) and np.all(dat(g,b,a['WEIGHTS_0'])[:,0]==1)
            if 'laminas' in mat['extras']:
                assert mat['alphaMode']=='MASK' and mat['doubleSided'] and mat['alphaCutoff']==.5
                uv=dat(g,b,a['TEXCOORD_0'])
                assert uv.min()>=0 and uv.max()<=1
                lado=1024 if nivel in ('LOD1','LOD2') else 2048
                for j in (6,7):
                    imagen=Image.open(BytesIO(bloque(g,b,g['images'][j]['bufferView'])))
                    assert imagen.size==(lado,lado)
                    if j==6:assert imagen.getchannel('A').getextrema()==(0,255)
    for i,imagen in enumerate(g['images']):
        if i==0 and 'Yeray' in original.name:
            from cuero_platino import pinta
            R,T=a_base(h,d)
            assert imagen['mimeType']=='image/png'
            assert bloque(g,b,imagen['bufferView'])==pinta(h,d,dat,R,T+R[:,2]*.020)
            continue
        assert imagen==h['images'][i]
        if i not in (6,7):assert bloque(g,b,imagen['bufferView'])==bloque(h,d,imagen['bufferView'])
    assert tri<=dict(LOD0=90000,LOD1=40000,LOD2=15000).get(nivel,1000000)
    assert pelo<=dict(LOD1=9000,LOD2=2500).get(nivel,18000)
    print(original.name,tri,'triángulos totales,',pelo,'de pelo')

if __name__=='__main__':
    cambios=[]
    for original in sorted((registro/'original').glob('*.glb')):
        _,nombre,nivel=original.stem.split('_')
        raiz=Path('Personajes')/nombre
        nuevo=raiz/'datos'/f'ajuste-{nivel}.glb'
        destino=raiz/'modelo'/original.name
        revisa(original,nuevo)
        if 'instalar' in argumentos:
            assert destino.read_bytes() in (original.read_bytes(),nuevo.read_bytes()),destino
            cambios.append((nuevo,destino))
    for nuevo,destino in cambios:
        temporal=destino.with_suffix('.mixto')
        copyfile(nuevo,temporal)
        temporal.replace(destino)
