"""Trasplante sobre controles articulados. No escribe en Personajes."""
from exporta_lisa import lee,dat,guarda,args,G
from entrega_ra import comprueba
from pathlib import Path
import numpy as np
from copy import deepcopy
raiz=Path('Registro/pelo-horneado')

def pieza(g,b,ruta):
    """Conservar el orden Bip01 y las dos texturas en un GLB solo de pelo."""
    nodo=next(o for o in g['nodes'] if o['name']=='caida')
    malla=deepcopy(g['meshes'][nodo['mesh']])
    p=malla['primitives'][0]
    mat=deepcopy(g['materials'][p['material']])
    piel=deepcopy(g['skins'][nodo['skin']])
    huesos=piel['joints']
    nodos=[dict(name='caida',mesh=0,skin=0)]+[deepcopy(g['nodes'][i]) for i in huesos]
    for o in nodos:
        if 'children' in o:o['children']=[huesos.index(j)+1 for j in o['children']]
    piel.update(joints=list(range(1,55)),skeleton=1)
    indices=[piel['inverseBindMatrices'],p['indices']]
    piel['inverseBindMatrices']=0
    p['indices']=1
    p['material']=0
    for k,j in p['attributes'].items():
        p['attributes'][k]=len(indices)
        indices.append(j)
    vistas=[]
    imagenes=[]
    for i,tex in enumerate([mat['pbrMetallicRoughness']['baseColorTexture'],mat['normalTexture']]):
        im=deepcopy(g['images'][g['textures'][tex['index']]['source']])
        vistas.append(g['bufferViews'][im['bufferView']])
        im['bufferView']=tex['index']=i
        imagenes.append(im)
    accesos=[deepcopy(g['accessors'][i]) for i in indices]
    for a in accesos:
        vistas.append(g['bufferViews'][a['bufferView']])
        a['bufferView']=len(vistas)-1
    nuevo=dict(asset=g['asset'],scene=0,scenes=[dict(nodes=[0,1])],nodes=nodos,skins=[piel],meshes=[malla],
        materials=[mat],textures=[dict(source=0),dict(source=1)],images=imagenes,buffers=[{}],accessors=accesos,bufferViews=deepcopy(vistas),
        extensionsUsed=list(mat.get('extensions',{})))
    guarda(nuevo,b,{},ruta)
    assert comprueba(*lee(ruta))==comprueba(g,b)

def montar(nombre,malla,escala=.4,corte=.32,origen=None):
    """Recibe posiciones y normales de Blender, UV de imagen, caras y pesos cabeza/cuello/pecho."""
    carpeta=raiz/nombre
    origen=origen or carpeta/'original/control-cara.glb'
    g,b=lee(origen)
    v,n,u,f,p=malla
    assert len(f)<=18000 and np.allclose(p.sum(1),1) and p.min()>=0 and np.isfinite(v).all()
    nodo=next(o for o in g['nodes'] if o['name']=='caida')
    assert all(g['nodes'][g['skins'][nodo['skin']]['joints'][j]]['name'].endswith(k) for j,k in [(5,'Head'),(4,'Neck')])
    prim,=g['meshes'][nodo['mesh']]['primitives']
    m=g['materials'][prim['material']]
    assert m['name']=='mechon'
    cambios={}
    def cambia(i,x):
        ac=g['accessors'][i]
        j=ac['bufferView']
        assert not ac.get('byteOffset') and not g['bufferViews'][j].get('byteStride')
        tipo=dat(g,b,i).dtype
        ac['count']=len(x)
        if 'min' in ac:ac.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        cambios[j]=np.asarray(x,dtype=tipo).tobytes()
    at=prim['attributes']
    for k,x in [('POSITION',v@G.T),('NORMAL',n@G.T),('TEXCOORD_0',u),('JOINTS_0',np.tile([5,4,3,0],(len(v),1))),('WEIGHTS_0',np.c_[p,p[:,0]*0])]:
        cambia(at[k],x)
    cambia(prim['indices'],f.ravel())
    tex=m['pbrMetallicRoughness']['baseColorTexture']['index']
    im=g['images'][g['textures'][tex]['source']]
    cambios[im['bufferView']]=(carpeta/'color.png').read_bytes()
    m.update(alphaMode='MASK',alphaCutoff=corte,doubleSided=True,normalTexture=dict(index=len(g['textures']),scale=escala))
    g['textures'].append(dict(source=len(g['images'])))
    g['images'].append(dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='mechon_n'))
    cambios[len(g['bufferViews'])]=(raiz/'atlas/normal.png').read_bytes()
    g['bufferViews'].append(dict(buffer=0))
    ruta=carpeta/'montado.glb'
    guarda(g,b,cambios,ruta)
    final,binario=lee(ruta)
    print(nombre,comprueba(final,binario),'triángulos')
    h,d=lee(origen)
    for i,vista in enumerate(h['bufferViews']):
        if i in cambios:continue
        j=vista.get('byteOffset',0)
        k=final['bufferViews'][i].get('byteOffset',0)
        l=vista['byteLength']
        assert d[j:j+l]==binario[k:k+l]
    pieza(final,binario,carpeta/f'Pelo_{nombre}.glb')
    np.savez(carpeta/'caida.npz',v=v,normal=n,uv=u*[1,-1]+[0,1],caras=f,pesos=p,huesos=[5,4,3])
