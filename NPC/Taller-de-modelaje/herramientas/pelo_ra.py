"""Añade el cabello al control sin reexportar ni modificar las demás piezas."""
from exporta_lisa import guarda,lee,dat,mat,G,args
from rizo_suelto import *
from pathlib import Path
import runpy,json
def exporta(nombre,cuarto=False):
    registro=Path('Registro/rizo-ra')/nombre
    carpeta=Path('Personajes',nombre,'datos')
    datos=np.load(registro/'anatomia.npz')
    ficha=runpy.run_path(str(registro/'ficha.py'))
    if nombre=='Rosalia':malla,im=rizo_suelto(datos,cuarto=cuarto)
    else:
        from onda_gris import onda_gris
        malla,im=onda_gris(datos,ficha,cuarto)
    v,n,uv,f,p=malla
    assert len(f)<=18000 and np.allclose(p.sum(1),1) and np.isfinite(v).all()
    print(nombre,len(f),v.min(0),v.max(0))
    im.save(registro/'atlas.png',compress_level=2)
    np.savez(registro/'caida.npz',v=v,normal=n,uv=uv*[1,-1]+[0,1],caras=f,pesos=p,huesos=[5,4,3])
    for gesto in (['cara'] if cuarto else ['cara','risa']):
        g,b=lee(registro/f'control-{gesto}.glb')
        monta(g,b,datos,ficha,registro,carpeta/f'ra-{gesto}.glb',malla)

def monta(g,b,datos,ficha,registro,ruta,malla):
    cambios={}
    def agrega(x,tipo='VEC3',codigo=5126):
        x=np.asarray(x,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[codigo])
        j=len(g['bufferViews'])
        cambios[j]=x.tobytes()
        g['bufferViews'].append(dict(buffer=0))
        a=dict(bufferView=j,componentType=codigo,type=tipo,count=len(x))
        if tipo=='VEC3':a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        g['accessors'].append(a)
        return len(g['accessors'])-1
    z=np.load('herramientas/marcos.npz')
    base=json.load(open('Visor/reposo-hm08.json'))[ficha['sexo'].lower()]['huesos']
    huesos=[]
    mundo=[]
    for i,n in enumerate(z['nombres']):
        padre=z['padre'][i]
        R=mundo[padre][:3,:3] if padre>=0 else np.eye(3)
        p0=datos['q'][padre] if padre>=0 else np.zeros(3)
        t=R.T@G@(datos['q'][i]-p0)
        q=base[n]
        mundo.append((mundo[padre] if padre>=0 else np.eye(4))@mat(q,t))
        j=len(g['nodes'])
        if padre>=0:g['nodes'][huesos[padre]].setdefault('children',[]).append(j)
        else:g['scenes'][0]['nodes'].append(j)
        huesos.append(j)
        g['nodes'].append(dict(name=str(n),rotation=q,translation=t.tolist()))
    inv=agrega(np.linalg.inv(mundo).transpose(0,2,1).reshape(-1,16),'MAT4')
    g['skins']=[dict(joints=huesos,inverseBindMatrices=inv,skeleton=huesos[0])]
    nodo=next(o for o in g['nodes'] if o['name']=='caida')
    nodo['skin']=0
    prim=g['meshes'][nodo['mesh']]['primitives'][0]
    v,n,uv,f,p=malla
    m=g['materials'][prim['material']]
    tex=m['pbrMetallicRoughness']['baseColorTexture']['index']
    imagen=g['images'][g['textures'][tex]['source']]
    cambios[imagen['bufferView']]=(registro/'atlas.png').read_bytes()
    m.update(alphaCutoff=.35,doubleSided=True)
    for i,x in [(prim['indices'],f.ravel()),*[(prim['attributes'][k],a) for k,a in [('POSITION',v@G.T),('NORMAL',n@G.T),('TEXCOORD_0',uv)]]]:
        ac=g['accessors'][i]
        tipo=dat(g,b,i).dtype
        ac['count']=len(x)
        if 'min' in ac:ac.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        cambios[ac['bufferView']]=np.asarray(x,dtype=tipo).tobytes()
    prim['attributes'].update(JOINTS_0=agrega(np.tile([5,4,3,0],(len(v),1)),'VEC4',5121),
        WEIGHTS_0=agrega(np.c_[p,np.zeros(len(v))],'VEC4'))
    guarda(g,b,cambios,ruta)
if __name__=='__main__':exporta(args[0],'cuarto' in args)
