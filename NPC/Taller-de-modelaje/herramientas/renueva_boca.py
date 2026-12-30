"""Trasplanta sólo las arcadas y la pared interior sobre copias de Registro.
Se mantienen incluso los índices de los accesores ajenos a la boca.
"""
from pathlib import Path
import pickle,sys,json,struct
import numpy as np
import boca
argumentos=sys.argv[1:]
sys.argv=sys.argv[:1]
from comprueba import lee,dat,mat
raiz=Path(__file__).resolve().parents[1]
copias=raiz/'Registro/antes-de-la-risa'
dental={'esmalte_dental':'esmalte','dientes':'dientes','paladar':'paladar'}
G=np.array([[1,0,0],[0,0,1],[0,-1,0.]])
def a_base(g,b):
    # Deshacer la pista de reposo sobre el hueso de la cabeza.
    padres={i:k for k,o in enumerate(g['nodes']) for i in o.get('children',[])}
    locales=[[n.get('rotation',[0,0,0,1]),n.get('translation',[0,0,0])] for n in g['nodes']]
    a=next(a for a in g['animations'] if a['name']=='reposo')
    for ch in a['channels']:
        t=ch['target']
        if t['path'] in ('rotation','translation'):
            locales[t['node']][int(t['path']=='translation')]=dat(g,b,a['samplers'][ch['sampler']]['output'])[0]
    def mundo(i):
        m=mat(*locales[i])
        return mundo(padres[i])@m if i in padres else m
    piel=g['skins'][0]
    h=piel['joints'][5]
    assert g['nodes'][h]['name'].endswith('Head')
    ib=dat(g,b,piel['inverseBindMatrices'])[5].reshape(4,4).T
    m=np.linalg.inv(mundo(h)@ib)
    return m[:3,:3]@G,m[:3,3]

def geometria(lista,R,T):
    v=np.concatenate([z['v'] for z in lista])@R.T+T
    d=np.concatenate([z['D'] for z in lista])@R.T
    f=[];k=0
    for z in lista:
        for i,j,l,m in z['f']:f.extend([(i+k,j+k,l+k),(i+k,l+k,m+k)])
        k+=len(z['v'])
    f=np.array(f)
    a,b,c=v[f].transpose(1,0,2)
    cruz=np.cross(b-a,c-a)
    valido=np.linalg.norm(cruz,axis=1)>1.e-13
    f=f[valido];cruz=cruz[valido]
    n=np.zeros_like(v)
    for i in range(3):np.add.at(n,f[:,i],cruz)
    # La pared se cierra con la primera y última columna coincidentes.
    if lista[0]['n']=='paladar':
        for i in (0,39,78):n[i]=n[i+38]=n[i]+n[i+38]
    mod=np.linalg.norm(n,axis=1)
    assert mod.min()>1e-14
    n/=mod[:,None]
    atributos=dict(POSITION=v,NORMAL=n,TEXCOORD_0=np.zeros((k,2)),JOINTS_0=np.tile([5,0,0,0],(k,1)),WEIGHTS_0=np.tile([1,0,0,0],(k,1)))
    if lista[0]['col'] is not None:atributos['COLOR_0']=np.c_[np.concatenate([z['col'] for z in lista]),np.ones(k)]
    return atributos,f.reshape(-1,1),d

def escribe(ruta,piezas):
    original=copias/ruta.name
    g,b=lee(original)
    R,T=a_base(g,b)
    cambios={}
    def cambia(i,x):
        ac=g['accessors'][i];j=ac['bufferView'];vista=g['bufferViews'][j]
        assert not ac.get('byteOffset') and not vista.get('byteStride')
        v=np.asarray(x,dtype=dat(g,b,i).dtype)
        ac['count']=len(v)
        if 'min' in ac:ac.update(min=v.min(0).tolist(),max=v.max(0).tolist())
        cambios[j]=v.tobytes()
    for p in g['meshes'][0]['primitives']:
        material=g['materials'][p['material']]
        nombre=material['name']
        if nombre=='lengua':
            for i,vector in [(7,[0,.019,-.029]),(8,[0,.005,-.009])]:
                indice=p['targets'][i]['POSITION']
                assert sum(t['POSITION']==indice for t in p['targets'])==1
                cambia(indice,np.tile(R@vector,(g['accessors'][indice]['count'],1)))
        if nombre not in dental:continue
        boca.acabado(material)
        atributos,f,d=geometria([z for z in piezas if z['n']==dental[nombre]],R,T)
        assert atributos.keys()==p['attributes'].keys()
        for k,i in p['attributes'].items():cambia(i,atributos[k])
        cambia(p['indices'],f)
        usados={}
        libres=list(dict.fromkeys(t['POSITION'] for t in p['targets']))
        for k,t in enumerate(p['targets']):
            x=d[:,k].astype('f')
            clave=x.tobytes()
            if clave not in usados:
                if libres:i=libres.pop(0)
                else:
                    i=len(g['accessors'])
                    g['accessors'].append(dict(bufferView=len(g['bufferViews']),componentType=5126,count=0,type='VEC3',min=[],max=[]))
                    g['bufferViews'].append(dict(buffer=0,target=34962,byteLength=0))
                cambia(i,x)
                usados[clave]=i
            t['POSITION']=usados[clave]
        for i in libres:cambia(i,np.zeros_like(d[:,0]))
    nuevo=bytearray()
    for j,v in enumerate(g['bufferViews']):
        ini=v.get('byteOffset',0)
        datos=cambios[j] if j in cambios else b[ini:ini+v['byteLength']]
        v.update(byteOffset=len(nuevo),byteLength=len(datos))
        nuevo.extend(datos);nuevo.extend(bytes(-len(nuevo)%4))
    g['buffers'][0]['byteLength']=len(nuevo)
    cab=json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    cab+=b' '*(-len(cab)%4)
    temporal=ruta.with_suffix('.boca')
    with temporal.open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(cab)+len(nuevo),len(cab),b'JSON'))
        f.write(cab);f.write(struct.pack('<I4s',len(nuevo),b'BIN\0'));f.write(nuevo)
    compara(original,temporal)
    temporal.replace(ruta)

def compara(original,nueva):
    g,b=lee(original);h,c=lee(nueva)
    for k in g:
        if k not in ('buffers','accessors','bufferViews','meshes','materials'):assert g[k]==h[k],k
    assert len(g['meshes'])==len(h['meshes'])
    assert len(g['materials'])==len(h['materials'])
    for a,z in zip(g['materials'],h['materials']):
        if a['name'] not in dental:assert a==z
    editados=set()
    for m,r in zip(g['meshes'],h['meshes']):
        assert {k:m[k] for k in m if k!='primitives'}=={k:r[k] for k in r if k!='primitives'}
        assert len(m['primitives'])==len(r['primitives'])
        for p,q in zip(m['primitives'],r['primitives']):
            nombre=g['materials'][p['material']]['name']
            assert p['extras']==q['extras'] and p['material']==q['material']
            if nombre=='lengua':
                assert p==q
                editados.update(p['targets'][i]['POSITION'] for i in (7,8))
                estado='sólo abrir y sonrisa'
            elif nombre in dental:
                editados.update([p['indices'],*p['attributes'].values(),*[t['POSITION'] for t in p['targets']]])
                estado='boca'
            else:
                assert p==q
                for i in [p['indices'],*p['attributes'].values(),*[j for t in p.get('targets',[]) for j in t.values()]]:
                    assert dat(g,b,i).tobytes()==dat(h,c,i).tobytes(),(original,nombre,i)
                estado='idéntica'
            print(original.name,m['name'],nombre,estado)
    vistas={g['accessors'][i]['bufferView'] for i in editados}
    for i,a in enumerate(g['accessors']):
        if i not in editados:assert a==h['accessors'][i]
    for i,v in enumerate(g['bufferViews']):
        if i in vistas:continue
        z=h['bufferViews'][i];x=v.get('byteOffset',0);y=z.get('byteOffset',0)
        assert b[x:x+v['byteLength']]==c[y:y+z['byteLength']],i
    print(original.name,'Conservados todos los extras, nodos, texturas, huesos y animaciones.')

if __name__=='__main__':
    nombre,*niveles=argumentos
    carpeta=raiz/'Personajes'/nombre
    P,E,A=pickle.load(open(carpeta/'datos/preparado.pkl','rb'))
    for nivel in niveles or ['LOD0','LOD1','LOD2','cine','cuerpo']:
        ruta=next((carpeta/'modelo').glob('*_'+nivel+'.glb'))
        piezas=[dict(z) for z in P if z['n'] in ('piel','esmalte','dientes')]
        boca.ajusta(piezas,E['x'],nivel)
        escribe(ruta,piezas)
