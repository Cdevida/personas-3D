"""Verificar pelo y conservar todos los datos de las demás piezas. Comparar y montar."""
from pelo_ra import *
from PIL import ImageDraw,ImageFont,ImageOps
from copy import deepcopy
from shutil import copyfile

def independiente(g,b,ruta):
    nodo=next(o for o in g['nodes'] if o['name']=='caida')
    malla=deepcopy(g['meshes'][nodo['mesh']])
    p=malla['primitives'][0]
    mat=deepcopy(g['materials'][p['material']])
    tex=mat['pbrMetallicRoughness']['baseColorTexture']
    im=deepcopy(g['images'][g['textures'][tex['index']]['source']])
    tex['index']=0
    p['material']=0
    piel=deepcopy(g['skins'][0])
    articulaciones=piel['joints']
    nodos=[dict(name='caida',mesh=0,skin=0)]+[deepcopy(g['nodes'][i]) for i in articulaciones]
    for o in nodos:
        if 'children' in o:o['children']=[articulaciones.index(j)+1 for j in o['children']]
    piel.update(joints=list(range(1,55)),skeleton=1)
    indices=[piel['inverseBindMatrices'],p['indices']]
    piel['inverseBindMatrices']=0
    p['indices']=1
    for k,j in p['attributes'].items():
        p['attributes'][k]=len(indices)
        indices.append(j)
    accesos=[deepcopy(g['accessors'][i]) for i in indices]
    vistas=[g['bufferViews'][im['bufferView']]]
    im['bufferView']=0
    for a in accesos:
        vistas.append(g['bufferViews'][a['bufferView']])
        a['bufferView']=len(vistas)-1
    nuevo=dict(asset=g['asset'],scene=0,scenes=[dict(nodes=[0,1])],nodes=nodos,skins=[piel],meshes=[malla],
        materials=[mat],textures=[dict(source=0)],images=[im],buffers=[{}],accessors=accesos,bufferViews=deepcopy(vistas),
        extensionsUsed=list(mat.get('extensions',{})))
    guarda(nuevo,b,{},ruta)

def comprueba(g,b):
    pelo=next(m for m in g['meshes'] if m['name']=='caida')['primitives'][0]
    a=pelo['attributes']
    v=dat(g,b,a['POSITION'])
    w=dat(g,b,a['WEIGHTS_0'])
    f=dat(g,b,pelo['indices']).reshape(-1,3)
    assert all(np.isfinite(dat(g,b,i)).all() for i in a.values())
    assert len(g['skins'][0]['joints'])==54 and np.allclose(w.sum(1),1) and w.min()>=0
    assert len(f)<=18000 and f.max()<len(v)
    assert 'COLOR_0' not in a and np.allclose(np.linalg.norm(dat(g,b,a['NORMAL']),axis=1),1,atol=.00001)
    assert g['materials'][pelo['material']]['alphaMode']=='MASK'
    return len(f)

def compara(n,r,carpeta):
    visor=Image.open(r/'entrega.jpg')
    hoja=Image.new('RGB',(4320,2250),'#1c2026')
    texto=ImageDraw.Draw(hoja)
    for i,(numero,x,y,l,titulo) in enumerate([(3,0,0,1086,'Frente'),(4,0,0,887,'Tres cuartos'),(4,887,0,887,'Perfil'),(5,0,0,627,'Nuca')]):
        a=Image.open(next((carpeta.parent/'fotos').glob(f'0{numero}*')))
        recorte=a.crop((x,y,x+l,y+l)).resize((1080,1080),Image.Resampling.LANCZOS)
        hoja.paste(recorte,(1080*i,0))
        texto.text((1080*i+30,1100),f'{titulo}   /   Foto 0{numero} arriba   ·   Visor abajo',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',35),fill='white')
    hoja.paste(visor.crop((0,0,4320,1080)),(0,1170))
    hoja.save(r/(n+'.jpg'),quality=96,subsampling=0)
    copyfile(r/(n+'.jpg'),carpeta.parent/'laminas'/'pelo-ra.jpg')

def entrega(n):
    r=Path('Registro/rizo-ra',n)
    carpeta=Path('Personajes',n,'datos')
    assert (r/'anatomia.npz').read_bytes()==(carpeta/'anatomia.npz').read_bytes()
    archivos=[]
    for gesto in ('cara','risa'):
        original=r/f'control-{gesto}.glb'
        previo,d=lee(original)
        ruta=carpeta/f'ra-{gesto}.glb'
        g,b=lee(ruta)
        cantidad=comprueba(g,b)
        assert [m for m in g['meshes'] if m['name']!='caida']==[m for m in previo['meshes'] if m['name']!='caida']
        assert [m for m in g['materials'] if m['name']!='mechon']==[m for m in previo['materials'] if m['name']!='mechon']
        for m in previo['meshes']:
            if m['name']=='caida':continue
            for p in m['primitives']:
                for i in [*p['attributes'].values(),p['indices']]:
                    assert np.array_equal(dat(previo,d,i),dat(g,b,i))
        for im in previo['images']:
            if im['name']=='mechon_c':continue
            def lee_imagen(h,binario):
                vista=h['bufferViews'][im['bufferView']]
                i=vista.get('byteOffset',0)
                return binario[i:i+vista['byteLength']]
            assert lee_imagen(g,b)==lee_imagen(previo,d)
        if gesto=='cara':
            destino=r/f'Pelo_{n}.glb'
            independiente(g,b,destino)
            assert comprueba(*lee(destino))==cantidad
        archivos.append((ruta,carpeta/original.name,original))
        print(n,gesto,cantidad,'triángulos')
    compara(n,r,carpeta)
    archivos.extend([(r/'atlas.png',carpeta/'mechon_c.png',r/'mechon_c.png'),(r/'caida.npz',carpeta/'caida.npz',r/'antes-caida.npz')])
    for src,dst,original in archivos:
        assert dst.read_bytes() in (original.read_bytes(),src.read_bytes()),dst
    for src,dst,original in archivos:
        tmp=dst.with_suffix('.nuevo-ra')
        copyfile(src,tmp)
        tmp.replace(dst)

if __name__=='__main__':
    for n in args:entrega(n)
