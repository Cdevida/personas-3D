"""Empaquetado de tubos y nacimiento suavizado con sus pesos y materiales."""
import io
import numpy as np
from PIL import Image

def vetas():
    r=np.random.default_rng(11)
    tono=np.full(512,184.)
    for _ in range(900):
        i=r.integers(512)
        franja=tono[i:i+r.integers(1,4)]
        franja[:]=franja*.35+r.uniform(70,255)*.65
    b=io.BytesIO()
    Image.fromarray(np.tile(tono.astype('u1'),(64,1))).convert('RGB').save(b,'PNG')
    return b.getvalue()

def descanso(origen):
    # La misma fracción en el borde y en la pestaña para que cierren juntos.
    return {'Mateo':.166,'Lucia':.187,'Carmen':.157,'Ramon':.203}[origen.name.split('_')[-1]]

def peina(g,pon,origen,lod):
    def atributo(x,t=5126):
        x=np.asarray(x,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[t])
        n=x.shape[1]
        a=dict(bufferView=pon(x.tobytes(),target=34963 if n==1 else 34962),componentType=t,
               count=len(x),type='SCALAR' if n==1 else 'VEC'+str(n))
        if n==3:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        g['accessors'].append(a)
        return len(g['accessors'])-1
    huesos=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    cabeza=[huesos.index('Bip01 '+n) for n in ('Head','Neck','Spine2')]+[0]
    m=g['meshes'][0]
    for nombre in ('Pelo','Nacimiento'):
        q=np.load(origen/f'{nombre}{lod}.npz')
        puntos=q['p'].copy()
        if origen.name.endswith('Mateo'):
            # Ajustar también el nacimiento a la copa, sin mover las patillas.
            from vello import paso
            puntos[:,2]-=.013*paso(1.775,1.799,puntos[:,1])*paso(.050,.102,puntos[:,2])
            puntos[:,1]-=.012*paso(1.784,1.84,puntos[:,1])
        if lod==2 and origen.name.endswith('Mateo'):
            peso=np.clip((puntos[:,1]-1.715)/.046,0,1)*np.clip((.080-puntos[:,2])/.060,0,1)
            puntos[:,0]*=1-.14*peso
            puntos[:,2]+=.014*peso
        n=len(puntos)
        atributos=dict(POSITION=atributo(puntos),NORMAL=atributo(q['n']),COLOR_0=atributo(q['c']),
                       JOINTS_0=atributo(np.tile(cabeza,(n,1)),5121),WEIGHTS_0=atributo(q['pesos']))
        prim=dict(attributes=atributos,indices=atributo(q['t'].reshape(-1,1),5123),material=len(g['materials']))
        if lod<2:
            g['accessors'].append(dict(componentType=5126,count=n,type='VEC3',min=[0]*3,max=[0]*3))
            prim['targets']=[dict(POSITION=len(g['accessors'])-1) for _ in m['weights']]
        pbr=dict(metallicFactor=0,roughnessFactor=.63)
        mat=dict(name=nombre,pbrMetallicRoughness=pbr)
        if nombre=='Pelo':
            atributos['TEXCOORD_0']=atributo(q['uv'])
            pbr['baseColorTexture']=dict(index=len(g['textures']))
            g['textures'].append(dict(source=len(g['images']),sampler=0))
            g['images'].append(dict(name='Vetas',bufferView=pon(vetas()),mimeType='image/png'))
        else:
            mat['alphaMode']='BLEND'
            pbr['roughnessFactor']=.78
        g['materials'].append(mat)
        m['primitives'].append(prim)

    v,t=pestanas(origen,lod)
    reposo=descanso(origen)
    v[:,0]+=reposo*v[:,1]
    v[:,1]*=1-reposo
    n=len(v)
    atributos=dict(POSITION=atributo(v[:,0]),NORMAL=atributo(np.tile([0,0,1],(n,1))),JOINTS_0=atributo(np.tile(cabeza,(n,1)),5121),WEIGHTS_0=atributo(np.tile([1,0,0,0],(n,1))))
    prim=dict(attributes=atributos,indices=atributo(t.reshape(-1,1),5123),material=len(g['materials']))
    if lod<2:prim['targets']=[dict(POSITION=atributo(v[:,j])) for j in range(1,17)]
    m['primitives'].append(prim)
    g['materials'].append(dict(name='Pestañas',doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[.018,.009,.006,1],metallicFactor=0,roughnessFactor=.86)))

def pestanas(origen,lod):
    import json
    filas=json.loads((origen/'pestanas.json').read_text())
    azar=np.random.default_rng(42)
    mujer=origen.name.endswith(('Carmen','Lucia'))
    puntos=[]
    caras=[]
    for ojo in filas:
        fila=np.array(ojo)
        fila=fila[5:]
        lado=np.sign(fila[0,0,0])
        paso=np.linspace(0,1,len(fila))
        def raiz(s):
            j=min(len(fila)-2,int(s*(len(fila)-1)))
            return fila[j]+(fila[j+1]-fila[j])*(s-paso[j])*(len(fila)-1)
        def punto(s,x,y,z):
            v=raiz(s)
            v[0]+=[x*lado,y,z]
            v[1]+=[0,-y*1.6-z*.46,0]
            puntos.append(v)
        for i,s in enumerate(np.linspace(.07,.99,32)):
            k=len(puntos)
            a=np.sin(s*np.pi)**.5*(1 if mujer else .62)
            punto(s,0,-.00065*a,.00032)
            punto(s,0,.00095*a,.00065)
            if i:caras.extend([[k-2,k-1,k],[k,k-1,k+1]])
        for s in np.linspace(.10,.99,[74,38,12][lod]):
            s+=azar.uniform(-.005,.005)
            largo=(.0075 if mujer else .0041)*azar.uniform(.72,1.12)*np.sin(s*np.pi*.88)**.6
            lateral=(s-.4)*.98+azar.normal(0,.085)
            k=len(puntos)
            for x in (-1,1):
                punto(s,x*.00025,0,.00015)
                punto(s,x*.00016+lateral*largo*.47,largo*.21,largo*.55)
            punto(s,lateral*largo,largo*azar.uniform(.63,.91),largo*.87)
            caras.extend([[k,k+1,k+2],[k+1,k+3,k+2],[k+1,k+3,k+4]])
    return np.array(puntos),np.array(caras)
