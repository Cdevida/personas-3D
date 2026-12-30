"""Trenzas de tres cabos sobre el cráneo o rapado de guías cortas."""
import laminas_uip as guias
from laminas_uip import argumentos,lee,dat,G,guarda,unidad,paso,esfera,Path,Image,runpy,np,io

def tejido():
    # Tres hebras que se alternan por encima y por debajo en cada cruce.
    y,x=np.indices((1024,512),dtype='f')
    x=x/256-1
    r=np.random.default_rng(160337)
    luz=np.zeros_like(x)+.35
    altura=x*0-3
    for i in range(3):
        fase=2*np.pi*(y/1024*4+i/3)
        u=(x-.49*np.sin(fase))/.54
        arco=np.sqrt(np.maximum(0,1-u*u))
        h=.46*np.sin(2*fase)+arco
        fibras=r.normal(1,.21,240)[np.clip(((u+.01*np.sin(fase*4))*110+120).astype(int),0,239)]
        encima=(h>altura)&(abs(u)<1)
        luz[encima]=((.41+.64*arco+.13*np.sin(2*fase))*fibras)[encima]
        altura[encima]=h[encima]
    a=np.clip(luz[...,None]*[47,45,46]+r.normal(0,4,x.shape)[...,None],0,255)
    return Image.fromarray(a.astype('uint8')).convert('RGBA')

def malla(v,n,u,t):
    a,b,c,_=v.shape
    i=np.arange(a*b*c).reshape(a,b,c)[:,:-1,:-1].ravel()
    uv=np.stack(np.broadcast_arrays(u,t),-1)
    return v.reshape(-1,3),n.reshape(-1,3),uv.reshape(-1,2),(i[:,None]+[0,1,c,1,c+1,c]).ravel()

def trenzas(nivel,tope,centro,punto):
    # La sección en arco arranca a ras de piel. Los surcos dejan ver la raíz.
    cantidad=25
    lados=[5,3,2][nivel]
    vueltas=[10,7,5][nivel]
    pasos=[21,14,9][nivel]
    m=min(58,(tope-2*vueltas*pasos*lados)//(2*lados*cantidad))
    assert m>=6,(m,tope)
    t=np.linspace(0,1,m+1)[None,:,None]
    u=np.linspace(-1,1,lados+1)[None,None,:]
    j=np.linspace(-1,1,cantidad)[:,None,None]
    inicio=np.interp(abs(j),[0,.4,.7,.9,1],[35,40,47,59,75])+1.9*np.sin(34*j)+1.4*np.sin(15*j)
    ang=np.radians(inicio+(217-inicio)*t)
    lat=(1.42*j+.014*np.sin(8*t+j*9))* (1-.93*paso(.51,1,t))
    # Acercar a la sien la raíz de las trenzas laterales.
    ang-=.72*paso(.63,1,abs(j))*paso(.39,0,t)
    lat=lat+u*.054*(1-.69*paso(.64,1,t))
    d=np.stack([np.sin(lat),-np.cos(lat)*np.cos(ang),np.cos(lat)*np.sin(ang)],-1)
    base=punto(d.reshape(-1,3)).reshape(d.shape)
    alto=.0039*np.cos(1.63*u)*(.9+.1*np.sin(t*129+7*j))*(.05+.95*paso(.005,.12,t))
    v=base+d*(alto-.00055)[...,None]
    n=unidad(np.cross(np.gradient(v,axis=2),np.gradient(v,axis=1)))
    n=unidad(d*.48+.52*n*np.sign((d*n).sum(-1,keepdims=True)))
    yield malla(v,n,.5+.49*u,t*4.5+j*.33)
    # Moño bajo. Cada vuelta parte del punto de reunión y se enrolla hacia dentro.
    t=np.linspace(0,1,pasos+1)[None,:,None]
    a=2*np.pi*(np.arange(vueltas)[:,None,None]+.53*u)/vueltas+3.45*t
    r=.027*np.sin(np.pi*t)**.73*(1+.11*np.cos(np.pi*u))+.00015
    v=np.stack([r*np.cos(a),.058*t+0*a,r*np.sin(a)],-1)
    n=unidad(v-[0,.026,0])
    yield malla(v+centro+[0,.058,-.062],n,.5+.49*u,t*1.65+0*a)

def peina(nombre,nivel,tope,centro,punto,linea):
    if nombre=='Dalia':
        yield from trenzas(nivel,tope,centro,punto)
        return
    borde=np.array(linea)-[6,5,4,3,2,0,0,0,10,9,8,7,7]
    for v,n,uv,f in guias.peina(nombre,nivel,tope,centro,punto,borde):
        grupos=v.reshape(-1,3,2,3)
        raiz=grupos[:,:1].mean(2,keepdims=True)
        grupos[:]=raiz+.39*(grupos-raiz)
        yield v,n,uv,f

def exporta(nombre):
    base=Path('Personajes',nombre,'datos')
    guias.registro=base
    guias.estilos['Isidro']=('corto','645041 906f56 b49980 c9c0b7',(.19,.42,.71),4)
    datos=np.load(base/'anatomia.npz')
    ficha=runpy.run_path(str(base.parent/'ficha.py'))
    oz=float(datos['oz'])
    centro=np.array([0,ficha['craneo'],oz+.012])
    punto=guias.cuero(datos,centro,nombre)
    imagen=tejido() if nombre=='Dalia' else guias.mapa(nombre)
    from pigmento_di import aplica,cuero
    piel=cuero(base,ficha,oz)
    for archivo in sorted((base/'originales').glob('*.glb')):
        version=archivo.stem.split('_')[-1]

        nivel={'LOD1':1,'LOD2':2}.get(version,0)
        g,b=lee(archivo)
        cambios={}
        aplica(g,b,cambios,piel,ficha)
        if nombre=='Isidro':
            for mat in g['materials']:
                if mat['name']=='ceja_uip':mat['pbrMetallicRoughness']['baseColorFactor']=[.34,.235,.148,1.]
        def cambia(i,x):
            ac=g['accessors'][i];j=ac['bufferView']
            assert not ac.get('byteOffset') and not g['bufferViews'][j].get('byteStride')
            v=np.asarray(x,dtype=dat(g,b,i).dtype)
            ac['count']=len(v)
            if 'min' in ac:ac.update(min=v.min(0).tolist(),max=v.max(0).tolist())
            cambios[j]=v.tobytes()
        def tri(p):return g['accessors'][p['indices']]['count']//3
        pelo=next(m for m in g['meshes'] if m['name']=='cabello')['primitives']
        def material(p):return g['materials'][p['material']]['name']
        pelo[:]=[p for p in pelo if material(p) in ('mechon','brillo')]
        piezas=[next(p for p in pelo if material(p)==k) for k in ('mechon','brillo')]
        def total():return sum(tri(p) for m in g['meshes'] for p in m['primitives'])
        resto=sum(tri(p) for p in g["meshes"][0]["primitives"] if p["extras"]["nombre"]=="pelo") if nivel==0 else 0
        tope=min([18000,7000,2500][nivel]-resto,[90000,40000,15000][nivel]-total()+sum(map(tri,piezas)) if version.startswith('LOD') else 18000)
        assert tope>200,tope
        salida=io.BytesIO()
        (imagen.resize((1024,1024),Image.Resampling.LANCZOS) if nivel else imagen).save(salida,'PNG',compress_level=2)
        cambios[len(g['bufferViews'])]=salida.getvalue()
        g['images'].append(dict(bufferView=len(g['bufferViews']),mimeType='image/png'))
        g['bufferViews'].append(dict(buffer=0))
        g['textures'].append(dict(source=len(g['images'])-1))
        for p,(v,n,uv,f) in zip(piezas,peina(nombre,nivel,tope,centro,punto,ficha['linea'])):
            at=p['attributes']
            cambia(at['POSITION'],(v-datos['q'][5])@G.T)
            cambia(at['NORMAL'],n@G.T)
            cambia(at['TEXCOORD_0'],uv)
            cambia(at['COLOR_0'],np.ones_like(v))
            if nombre in ('Dalia','Isidro'):
                caras=f.reshape(-1,3)
                A,B,C=v[caras].transpose(1,0,2)
                invertir=(np.cross(B-A,C-A)*n[caras[:,0]]).sum(1)<0
                caras[invertir]=caras[invertir,::-1]
            cambia(p['indices'],f)
            # Mismo eje de recogida que campamento. Margen dentro del cráneo para los pelillos.
            a=v-[0,-.055,oz]
            radio=np.linalg.norm(a/[.072,.093,.099],axis=1)
            peso=paso(-.072,-.037,v[:,2]-oz)
            delta=-a*(peso*np.maximum(0,1-1/np.maximum(.01,radio)))[:,None]
            if nombre=='Dalia' and material(p)=='brillo':
                # Mantener la raíz dentro de la nuca incluso con casco sin pasamontañas.
                tramo=paso(.054,.096,v[:,1]-centro[1])
                delta[:,1]=-.028+.039*tramo
                delta[:,2]=-.012*tramo
            cambia(p['targets'][0]['POSITION'],delta@G.T)
            m=dict(name=material(p),doubleSided=True,alphaMode='MASK',alphaCutoff=.39,
                   pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(g['textures'])-1),metallicFactor=0,roughnessFactor=.69))
            if nombre in ('Dalia','Isidro'):
                m['pbrMetallicRoughness']['roughnessFactor']=.88
                m['extensions']={'KHR_materials_specular':dict(specularFactor=.16)}
                if 'KHR_materials_specular' not in g.setdefault('extensionsUsed',[]):g['extensionsUsed'].append('KHR_materials_specular')
            g['materials'][p['material']]=m
        cuenta=sum(map(tri,pelo))
        assert cuenta<=[18000,7000,2500][nivel]
        if version.startswith('LOD'):assert total()<=[90000,40000,15000][nivel]
        assert all(g["accessors"][p["attributes"]["POSITION"]]["count"]==g["accessors"][p["attributes"]["TEXCOORD_0"]]["count"] for p in pelo)
        print(nombre,version,total(),cuenta,flush=True)
        guarda(g,b,cambios,Path('Personajes',nombre,'modelo',archivo.name))


if __name__=='__main__':exporta(argumentos[0])
