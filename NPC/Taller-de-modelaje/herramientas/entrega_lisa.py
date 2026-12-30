"""Verifica los controles, separa el peinado y coloca las referencias junto al visor."""
from exporta_lisa import *
from PIL import ImageDraw,ImageFont
from shutil import copyfile

def independiente():
    g,b=lee(carpeta/'lisa-cara.glb')
    piel=g['skins'][0]
    prim=g['meshes'][0]['primitives']
    materiales=[g['materials'][p['material']] for p in prim]
    nodos=[g['nodes'][0]]+[g['nodes'][i] for i in piel['joints']]
    for nodo in nodos:
        if 'children' in nodo:nodo['children']=[piel['joints'].index(i)+1 for i in nodo['children']]
    piel.update(joints=list(range(1,55)),skeleton=1)
    g['scenes'][0]['nodes']=[0,1]
    g.update(nodes=nodos,meshes=g['meshes'][:1],materials=materiales,images=g['images'][:1],
             textures=g['textures'][:1],extensionsUsed=['KHR_materials_specular'])
    vistas=[g['images'][0]['bufferView']]
    g['images'][0]['bufferView']=0
    usados=[piel['inverseBindMatrices']]
    piel['inverseBindMatrices']=0
    for j,p in enumerate(prim):
        p['material']=j
        materiales[j]['pbrMetallicRoughness']['baseColorTexture']['index']=0
        for k in p['attributes']:
            usados.append(p['attributes'][k])
            p['attributes'][k]=len(usados)-1
        usados.append(p['indices'])
        p['indices']=len(usados)-1
    g['accessors']=[g['accessors'][i] for i in usados]
    for a in g['accessors']:
        vistas.append(a['bufferView'])
        a['bufferView']=len(vistas)-1
    g['bufferViews']=[g['bufferViews'][i] for i in vistas]
    guarda(g,b,{},registro/'Melena_Miriam.glb')

def valida(ruta):
    g,b=lee(ruta)
    assert len(g['skins'][0]['joints'])==54
    caras=0
    for p in g['meshes'][0]['primitives']:
        a=p['attributes']
        assert 'COLOR_0' not in a
        v=dat(g,b,a['POSITION'])
        assert all(np.isfinite(dat(g,b,i)).all() for i in a.values())
        w=dat(g,b,a['WEIGHTS_0'])
        assert np.allclose(w.sum(1),1) and w.min()>=0 and w.max()<=1
        assert np.allclose(np.linalg.norm(dat(g,b,a['NORMAL']),axis=1),1,atol=.00001)
        f=dat(g,b,p['indices']).reshape(-1,3)
        assert f.max()<len(v)
        caras+=len(f)
        print(ruta.name,g['materials'][p['material']]['name'],len(f))
    assert caras<=18000
    print('Total',caras)
    if ruta.name.startswith('lisa-'):
        original=registro/'original'/ruta.name.replace('lisa-','control-')
        h,d=lee(original)
        assert g['meshes'][1:]==h['meshes'][1:]
        assert g['nodes'][1:len(h['nodes'])]==h['nodes'][1:]
        assert g['materials'][1:len(h['materials'])]==h['materials'][1:]
        for j,v in enumerate(h['bufferViews'][7:],7):
            w=g['bufferViews'][j]
            i,k=v['byteOffset'],w['byteOffset']
            assert b[k:k+w['byteLength']]==d[i:i+v['byteLength']]
        destino=carpeta/original.name
        assert destino.read_bytes() in (original.read_bytes(),ruta.read_bytes())
        tmp=destino.with_suffix('.lisa')
        copyfile(ruta,tmp)
        tmp.replace(destino)

def pares():
    fotos=carpeta.parent/'fotos'
    visor=Image.open(registro/'cara.jpg')
    hoja=Image.new('RGB',(4320,2250),'#1c2026')
    texto=ImageDraw.Draw(hoja)
    for i,(numero,x,y,l,titulo) in enumerate([(3,0,0,1086,'Frente'),(4,73,0,705,'Tres cuartos'),(4,999,0,775,'Perfil'),(5,0,0,627,'Nuca')]):
        a=Image.open(next(fotos.glob(f'0{numero}*')))
        recorte=a.crop((x,y,x+l,y+l)).resize((1080,1080),Image.Resampling.LANCZOS)
        hoja.paste(recorte,(1080*i,0))
        texto.text((1080*i+30,1100),f'{titulo}   /   Foto 0{numero} arriba   ·   Visor abajo',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',35),fill='white')
    hoja.paste(visor.crop((0,0,4320,1080)),(0,1170))
    hoja.save(registro/'Miriam.jpg',quality=97,subsampling=0)
    copyfile(registro/'Miriam.jpg',carpeta.parent/'laminas'/'melena-lisa.jpg')

if __name__=='__main__':
    independiente()
    for ruta in (registro/'Melena_Miriam.glb',carpeta/'lisa-cara.glb',carpeta/'lisa-risa.glb'):valida(ruta)
    pares()
