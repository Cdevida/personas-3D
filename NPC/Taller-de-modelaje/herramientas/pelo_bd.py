"""Láminas sobre el cuero HM08 y recogido al activar el casco GEO."""
import laminas_uip as guias
from laminas_uip import argumentos,lee,dat,G,guarda,unidad,paso,esfera,Path,Image,runpy,np,io

def rodete(centro,nivel):
    # Cada haz emerge de la sujeción en la nuca, gira y vuelve bajo el nudo.
    r=np.random.default_rng(160599)
    n,m=[(61,15),(35,11),(19,8)][nivel]
    t=np.linspace(0,1,m+1)[None,:,None]
    a=np.arange(n)[:,None,None]*2.39996
    giro=a+2.9*t+.15*np.sin(7*t+a)
    radio=(.0002+.035*np.sin(t*np.pi)**.72)*r.uniform(.89,1.08,(n,1,1))
    v=np.concatenate([radio*np.cos(giro),.065*t+.003*np.sin(a+8*t),radio*np.sin(giro)],2)
    # Replegar una vuelta por el centro para ocultar la sujeción al verse de espaldas.
    cantidad=max(6,n//5)
    v[:cantidad,:,[0,2]]*=np.cos(t*2.35)
    v[:cantidad,:,1]+=.011*np.sin(t[0,:,0]*np.pi)
    normal=unidad(v-[0,.021,0])
    lado=unidad(np.cross(normal,np.gradient(v,axis=1)))
    s=np.array([-.5,.5])[None,None,:,None]
    v=v[:,:,None,:]+lado[:,:,None,:]*s*[.016,.021,.028][nivel]+centro+[0,.064,-.061]
    u=(r.integers(1,6,(n,1,1,1))+.5+.97*s)/6
    uv=np.concatenate(np.broadcast_arrays(u,(.015+.97*t[:,:,None,:])/3),-1)
    i=np.arange(n*(m+1)*2).reshape(n,m+1,2)[:,:-1,0].ravel()
    return v.reshape(-1,3),normal.repeat(2,axis=1).reshape(-1,3),uv.reshape(-1,2),(i[:,None]+[0,1,2,1,3,2]).ravel()

def rizos(punto,nivel):
    # Raíces por delante de las orejas y en el contorno inferior de la nuca.
    r=np.random.default_rng(2160)
    n,m=[(48,11),(22,7),(8,5)][nivel]
    signo=r.choice([-1,1],n)
    nuca=np.arange(n)%3==0
    a=signo*np.where(nuca,r.uniform(116,151,n),r.uniform(57,69,n))
    e=np.where(nuca,np.interp(abs(a),[116,151],[-14,-35]),np.interp(abs(a),[57,69],[29,10]))
    d=esfera(a,e)
    t=np.linspace(0,1,m+1)[None,:,None]
    fase=t*r.uniform(7,13,(n,1,1))+r.uniform(0,6,(n,1,1))
    u=unidad(np.cross(d,[0,0,1]))[:,None]
    guia=unidad(d[:,None]+t*np.array([0,0,-.32])+u*(.038*np.sin(fase)-.078)*t)
    v=punto(guia.reshape(-1,3)).reshape(n,m+1,3)
    v+=guia*(.0003+.006*t+.0021*np.sin(fase)*t)
    lado=unidad(np.cross(guia,np.gradient(v,axis=1)))
    s=np.array([-.5,.5])[None,None,:,None]
    v=v[:,:,None,:]+lado[:,:,None,:]*s*.0017*(1-.89*t[:,:,None,:])
    uv=np.concatenate(np.broadcast_arrays((r.integers(1,6,(n,1,1,1))+.5+.72*s)/6,(.02+.95*t[:,:,None,:])/3),-1)
    i=np.arange(n*(m+1)*2).reshape(n,m+1,2)[:,:-1,0].ravel()
    return v.reshape(-1,3),guia.repeat(2,axis=1).reshape(-1,3),uv.reshape(-1,2),(i[:,None]+[0,1,2,1,3,2]).ravel()

def peina(nombre,nivel,tope,centro,punto,linea):
    if nombre=='Beltran':
        # El borde del corte corto añade siete grados en el frontal.
        linea=np.array(linea)-[7,6,5,4,2,0,0,4,7,9,10,9,9]
        for v,n,uv,f in guias.peina(nombre,nivel,tope,centro,punto,linea+np.array([6,5,4,3,3,3,3,3,4,5,6,6,7])):
            tramo=v.reshape(-1,3,2,3)
            origen=tramo[:,:1].mean(2,keepdims=True)
            tramo[:]=origen+.44*(tramo-origen)
            yield v,n,uv,f
        return
    moño=rodete(centro,nivel)
    sueltos=rizos(punto,nivel)
    tope-=(len(moño[3])+len(sueltos[3]))//3
    for j,(v,n,uv,f) in enumerate(guias.peina(nombre,nivel,tope,centro,punto,linea)):
        # Onda transversal con fase continua entre raíces cercanas.
        t=uv[:,1:2]*3%1
        fase=18*t+v[:,0:1]*84
        v+=np.sin(t*np.pi)*(n*np.sin(fase)*.0026+np.cross(n,[0,1,0])*np.cos(fase)*.0035)
        v-=n*paso(.015,-.03,v[:,2:3]-centro[2])*.004
        if j==0:
            extra=(*moño[:3],moño[3]+len(v))
            yield tuple(np.concatenate(x) for x in zip((v,n,uv,f),extra))
        else:
            extra=(*sueltos[:3],sueltos[3]+len(v))
            yield tuple(np.concatenate(x) for x in zip((v,n,uv,f),extra))

def exporta(nombre):
    base=Path('Personajes',nombre,'datos')
    guias.registro=base
    guias.estilos.update(Beltran=('corto','151313 251e1a 3a302a 897e77',(.01,.12,.48),5),
                          Dafne=('trenza','22150f 40291f 674433 976d50',(.005,.016,.03),6))
    datos=np.load(base/'anatomia.npz')
    ficha=runpy.run_path(str(base.parent/'ficha.py'))
    oz=float(datos['oz'])
    centro=np.array([0,ficha['craneo'],oz+.012])
    punto=guias.cuero(datos,centro,nombre)
    imagen=guias.mapa(nombre)
    if nombre=="Dafne":
        a=np.array(imagen);a[:,:,:3]=np.uint8(a[:,:,:3]*[.78,.87,.96]);imagen=Image.fromarray(a)
    from pigmento_bd import aplica,cuero
    piel=cuero(base,ficha,oz)
    for archivo in sorted((base/'originales').glob('*.glb')):
        version=archivo.stem.split('_')[-1]

        nivel={'LOD1':1,'LOD2':2}.get(version,0)
        g,b=lee(archivo)
        cambios={}
        aplica(g,b,cambios,piel,ficha)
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
            if nombre in ('Dafne','Beltran'):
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
            if nombre=='Dafne':
                if material(p)=="mechon":
                    cantidad=[61*16,35*12,19*9][nivel]*2
                    delta[-cantidad:]=[0,.001,-.017]
            cambia(p['targets'][0]['POSITION'],delta@G.T)
            m=dict(name=material(p),doubleSided=True,alphaMode='MASK',alphaCutoff=.39,
                   pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(g['textures'])-1),metallicFactor=0,roughnessFactor=.69))
            if nombre in ('Dafne','Beltran'):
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
