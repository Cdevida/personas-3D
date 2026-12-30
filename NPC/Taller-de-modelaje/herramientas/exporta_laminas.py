"""Reemplaza exclusivamente las dos primitivas del peinado y sus dos mapas."""
import sys,json,struct
from pelo_laminas import *
argumentos=sys.argv[1:]
sys.argv=sys.argv[:1]
from comprueba import lee,dat,mat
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


def exporta(nombre,nivel):
    carpeta=Path('Personajes')/nombre
    original=next((registro/'original').glob('*_'+nombre+'_'+nivel+'.glb'))
    ruta=carpeta/'datos'/('ajuste-'+nivel+'.glb')
    g,b=lee(original)
    indice={'LOD1':1,'LOD2':2}.get(nivel,0)
    parametros={'Yeray':('onda',.082,1,'483d35','f5e6d3'),'Aminata':('rizo',.052,1,'3a221f','c7695d')}[nombre]
    tipo=parametros[0]
    mapas_base=registro/f'{tipo}-{1024 if indice else 2048}'
    R,T=a_base(g,b)
    # El montaje vestido de azahar_juego.montar eleva HM08 dos centímetros.
    T=T+R[:,2]*.020
    cambios={}
    def cambia(i,x):
        ac=g['accessors'][i];j=ac['bufferView'];vista=g['bufferViews'][j]
        assert not ac.get('byteOffset') and not vista.get('byteStride')
        v=np.asarray(x,dtype=dat(g,b,i).dtype)
        ac['count']=len(v)
        if 'min' in ac:ac.update(min=v.min(0).tolist(),max=v.max(0).tolist())
        cambios[j]=v.tobytes()
    piezas=[p for p in g['meshes'][0]['primitives'] if g['materials'][p['material']]['name'] in ('mechon','brillo')]
    assert len(piezas)==2
    for p,((v,n,uv,c),f) in zip(piezas,pelo_laminas(nombre,*parametros,nivel=indice)):
        m=g['materials'][p['material']]
        atributos=p['attributes']
        assert np.all(dat(g,b,atributos['JOINTS_0'])[:,0]==5)
        if 'COLOR_0' not in atributos:
            atributos['COLOR_0']=len(g['accessors'])
            g['accessors'].append(dict(bufferView=len(g['bufferViews']),componentType=5126,count=0,type='VEC4'))
            g['bufferViews'].append(dict(buffer=0,target=34962,byteLength=0))
        for k,x in dict(POSITION=v@R.T+T,NORMAL=n@R.T,TEXCOORD_0=uv,COLOR_0=c,
                        JOINTS_0=np.tile([5,0,0,0],(len(v),1)),WEIGHTS_0=np.tile([1,0,0,0],(len(v),1))).items():
            cambia(atributos[k],x)
        cambia(p['indices'],f.reshape(-1,1))
        for i in {t['POSITION'] for t in p['targets']}:cambia(i,np.zeros_like(v))
        m.update(emissiveFactor=[.005,.0033,.0036] if tipo=='rizo' else [.009,.007,.005],alphaMode='MASK',alphaCutoff=.5,doubleSided=True,normalTexture=dict(index=7,scale=.48),
                 pbrMetallicRoughness=dict(baseColorTexture=dict(index=6),metallicFactor=0,roughnessFactor=.79),
                 extras=dict(laminas=tipo))
        if tipo=="rizo" and indice<2 and m["name"]=="brillo":
            m.pop("normalTexture")
            m.pop("alphaCutoff")
            m.update(alphaMode="OPAQUE",extras=dict(tirabuzones=True),pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.63))
    for j,sufijo in [(6,'.png'),(7,'-n.jpg')]:
        imagen=g['images'][g['textures'][j]['source']]
        assert imagen['name']==('mechon_c' if j==6 else 'mechon_n')
        cambios[imagen['bufferView']]=Path(str(mapas_base)+sufijo).read_bytes()
    if nombre=='Yeray':
        from cuero_platino import pinta
        imagen=g['images'][0]
        cambios[imagen['bufferView']]=pinta(g,b,dat,R,T)
        imagen['mimeType']='image/png'
    nuevo=bytearray()
    for j,v in enumerate(g['bufferViews']):
        ini=v.get('byteOffset',0)
        datos=cambios[j] if j in cambios else b[ini:ini+v['byteLength']]
        v.update(byteOffset=len(nuevo),byteLength=len(datos))
        nuevo.extend(datos);nuevo.extend(bytes(-len(nuevo)%4))
    g['buffers'][0]['byteLength']=len(nuevo)
    cab=json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    cab+=b' '*(-len(cab)%4)
    temporal=ruta.with_suffix('.temporal')
    with temporal.open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(cab)+len(nuevo),len(cab),b'JSON'))
        f.write(cab);f.write(struct.pack('<I4s',len(nuevo),b'BIN\0'));f.write(nuevo)
    temporal.replace(ruta)
    print(ruta,sum(g['accessors'][p['indices']]['count']//3 for p in piezas))
if __name__=='__main__':
    nombre,*niveles=argumentos
    for nivel in niveles:
        if nivel=='mapas':mapas('rizo' if nombre=='Aminata' else 'onda')
        else:exporta(nombre,nivel)
