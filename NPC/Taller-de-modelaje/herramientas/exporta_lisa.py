"""Añade únicamente el pelo articulado al control de estudio. Conserva los demás objetos."""
import json,struct,sys
from melena_lisa import *
args=sys.argv[1:]
sys.argv=sys.argv[:1]
from comprueba import lee,dat,mat
carpeta=Path('Personajes/Miriam/datos')
G=np.array([[1,0,0],[0,0,1],[0,-1,0]])

def guarda(g,b,cambios,ruta):
    nuevo=bytearray()
    for i,v in enumerate(g['bufferViews']):
        ini=v.get('byteOffset',0)
        x=cambios[i] if i in cambios else b[ini:ini+v['byteLength']]
        v.update(byteOffset=len(nuevo),byteLength=len(x))
        nuevo.extend(x);nuevo.extend(bytes(-len(nuevo)%4))
    g['buffers'][0]['byteLength']=len(nuevo)
    cab=json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    cab+=b' '*(-len(cab)%4)
    ruta.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(cab)+len(nuevo),len(cab),b'JSON')+cab+struct.pack('<I4s',len(nuevo),b'BIN\0')+nuevo)

def exporta(nombre='cara',muestra=False):
    datos=np.load(carpeta/'anatomia.npz')
    g,b=lee(registro/'original'/f'control-{nombre}.glb')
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
    base=json.load(open('Visor/reposo-hm08.json'))['m']['huesos']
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
    g['nodes'][0]['skin']=0
    assert g['nodes'][0]['name']=='caida'
    prim=g['meshes'][0]['primitives']
    prim.clear()
    tex=g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']
    imagen=g['images'][g['textures'][tex]['source']]
    cambios[imagen['bufferView']]=(registro/('muestra.png' if muestra else 'liso.png')).read_bytes()
    # Vaciar las vistas antiguas de la melena sin desplazar referencias ajenas.
    for i in range(6):
        a=g['accessors'][i]
        a['count']=1
        a.pop('min',None);a.pop('max',None)
        cambios[a['bufferView']]=bytes(16)
    for k,(v,n,uv,p,f) in enumerate(melena_lisa(datos,muestra=muestra,crear_atlas=False)):
        m=dict(name=['fondo_liso','mechon','pelillos'][k],doubleSided=True,
               pbrMetallicRoughness=dict(baseColorTexture=dict(index=tex),metallicFactor=0,roughnessFactor=.68,
                                         baseColorFactor=[.57,.57,.57,1] if not k else [1,1,1,1]),
               extensions={'KHR_materials_specular':dict(specularFactor=.18)})
        if k==1:m.update(alphaMode='MASK',alphaCutoff=.41)
        if k:g['materials'].append(m)
        else:g['materials'][0]=m
        atributos=dict(POSITION=agrega(v@G.T),NORMAL=agrega(n@G.T),TEXCOORD_0=agrega(uv,'VEC2'),
            JOINTS_0=agrega(np.tile([5,4,3,0],(len(v),1)),'VEC4',5121),WEIGHTS_0=agrega(np.c_[p,np.zeros(len(v))],'VEC4'))
        prim.append(dict(material=len(g['materials'])-1 if k else 0,attributes=atributos,indices=agrega(f.ravel(),'SCALAR',5123),extras=dict(nombre='pelo')))
    ruta=carpeta/f'lisa-{nombre}.glb'
    guarda(g,b,cambios,ruta)
    print(ruta,sum(g['accessors'][p['indices']]['count']//3 for p in prim))

if __name__=='__main__':
    muestra='muestra' in args
    if 'atlas' in args:atlas(muestra=muestra)
    exporta(muestra=muestra)
    if 'risa' in args:exporta('risa')
