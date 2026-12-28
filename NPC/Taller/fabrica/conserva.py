"""Reutiliza el cuerpo vestido y la animación exacta de cada GLB de partida."""
from pathlib import Path
import numpy as np
from lectura import lee,datos

def separa(g,b):
    # La fábrica une ojos, boca y gorra al atlas de la ropa. Son las únicas
    # islas rígidas de la cabeza por encima del cuello.
    m=g['meshes'][0]['primitives'][1]
    d=lambda clave:datos(g,b,m['attributes'][clave])
    cabeza=g['skins'][0]['joints'].index(next(i for i,n in enumerate(g['nodes']) if n['name']=='Bip01 Head'))
    alto=np.linalg.inv(datos(g,b,g['skins'][0]['inverseBindMatrices'])[cabeza].reshape(4,4).T)[1,3]
    fijo=(d('JOINTS_0')[:,0]==cabeza)&(d('WEIGHTS_0')[:,0]==1)&(d('POSITION')[:,1]>alto-.034)
    t=datos(g,b,m['indices']).reshape(-1,3)
    return t,fijo[t].all(1)

def original(nombre,lod):
    return lee(Path(__file__).resolve().parents[1]/'Anteriores'/nombre/f'{nombre}_LOD{lod}.glb')

def movimientos(g,anterior):
    o,b=anterior
    assert [n['name'] for n in g['nodes']]==[n['name'] for n in o['nodes']]
    g['nodes']=o['nodes']
    animaciones={a['name']:a for a in o['animations']}
    pares={g['skins'][0]['inverseBindMatrices']:o['skins'][0]['inverseBindMatrices']}
    for a in g['animations']:
        ref=animaciones[a['name']]
        assert a['channels']==ref['channels']
        for s,t in zip(a['samplers'],ref['samplers'],strict=True):
            for k in ('input','output'):
                pares[s[k]]=t[k]
    return pares

def ropa(g,anterior,pon,lod):
    import copy
    o,b=anterior
    t,h=separa(o,b)
    m=copy.deepcopy(o['meshes'][0]['primitives'][1])
    indices=t[~h]
    puntos,indices=np.unique(indices.ravel(),return_inverse=True)
    def agrega(a):
        g['accessors'].append(a)
        return len(g['accessors'])-1
    m['indices']=agrega(dict(bufferView=pon(indices.astype('<u2').tobytes(),target=34963),componentType=5123,type='SCALAR',count=len(indices)))
    for nombre,i in m['attributes'].items():
        a=o['accessors'][i].copy()
        x=datos(o,b,i)[puntos]
        a.update(count=len(puntos),bufferView=pon(x.tobytes(),target=34962))
        if 'min' in a:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        m['attributes'][nombre]=agrega(a)
    if lod<2:
        i=agrega(dict(type='VEC3',componentType=5126,count=len(puntos),min=[0]*3,max=[0]*3))
        m['targets']=[dict(POSITION=i) for _ in m['targets']]
    m['material']=len(g['materials'])
    mat=copy.deepcopy(o['materials'][1])
    pbr=mat['pbrMetallicRoughness']
    vistos={}
    for clave in (pbr['baseColorTexture'],pbr['metallicRoughnessTexture'],mat['normalTexture'],mat['occlusionTexture']):
        i=clave['index']
        if i not in vistos:
            im=o['images'][o['textures'][i]['source']].copy()
            v=o['bufferViews'][im['bufferView']]
            j=v.get('byteOffset',0)
            contenido=b[j:j+v['byteLength']]
            if clave is pbr['baseColorTexture'] and o['scenes'][0]['extras']['id'].startswith('Policia'):
                from PIL import Image
                import io
                foto=piel_expuesta(o,b,Image.open(io.BytesIO(contenido)))
                salida=io.BytesIO()
                foto.save(salida,'PNG')
                contenido=salida.getvalue()
                im['mimeType']='image/png'
            im['bufferView']=pon(contenido)
            vistos[i]=len(g['textures'])
            g['textures'].append(dict(sampler=0,source=len(g['images'])))
            g['images'].append(im)
        clave['index']=vistos[i]
    g['materials'][1]['name']=f'Ojos y boca {lod}'
    g['materials'].append(mat)
    g['meshes'][0]['primitives'].insert(1,m)

def recorte(g,b):
    from PIL import Image,ImageDraw,ImageFilter
    m=g['meshes'][0]['primitives'][1]
    t,h=separa(g,b)
    # Conservar solo los texeles de las islas de ojos, dientes, lengua y gorra.
    uv=datos(g,b,m['attributes']['TEXCOORD_0'])
    mascara=Image.new('L',(512,512))
    dibujo=ImageDraw.Draw(mascara)
    for triangulo in (uv[t[h]]*512).astype(int):
        dibujo.polygon(triangulo.flatten().tolist(),255)
    return t[h].astype('<u4'),mascara.filter(ImageFilter.MaxFilter(7))

def suaviza(g,b):
    """Relajar el surco inferior sin mover el borde húmedo del ojo."""
    m=g['meshes'][0]['primitives'][0]
    def d(k):return datos(g,b,m['attributes'][k])
    t=datos(g,b,m['indices']).reshape(-1,3)
    p,n=d('POSITION'),d('NORMAL')
    u,v=d('TEXCOORD_0').T
    # La misma parametrización del rostro en cada LOD.
    peso=np.exp(-((abs(u-.5)-.070)/.040)**4-((v-.591)/.024)**4)
    peso*=np.clip((.611-v)/.008,0,1)
    i,j=t.ravel(),np.roll(t,1,axis=1).ravel()
    z=np.maximum(1,np.bincount(i,minlength=len(p)))[:,None]
    for q,r in ((p,6),(n,26)):
        for _ in range(r):
            suma=np.zeros_like(q)
            np.add.at(suma,i,q[j])
            q+=.58*peso[:,None]*(suma/z-q)
    n/=np.maximum(1e-8,np.linalg.norm(n,axis=1,keepdims=True))
    # Medir la concavidad en cada lado respecto a la línea entre párpado y
    # pómulo. Los apoyos se ajustan localmente para respetar el perfil de la nariz.
    from vello import paso
    for lado in (-1,1):
        a=(u-.5)*lado
        x,y,z=p.T
        peso=paso(.035,.056,a)*paso(.112,.090,a)*paso(.554,.573,v)*paso(.611,.602,v)
        zona=np.flatnonzero(peso>0)
        def apoyo(centro):
            indices=np.flatnonzero((a>.034)&(a<.124)&(abs(v-centro)<.006)&(n[:,2]>.5))
            dx=(x[indices][None,:]-x[zona,None])*1000
            pesos=np.exp(-(dx/5.5)**2-((v[indices]-centro)/.0038)**2)
            pesos/=np.maximum(pesos.sum(1,keepdims=True),1e-20)
            # Compensar la pendiente transversal antes de promediar.
            fondo=z[indices]+.001*dx*n[indices,0]/n[indices,2]
            return pesos@y[indices],(pesos*fondo).sum(1),pesos@n[indices]
        alto,arriba,na=apoyo(.606)
        bajo,abajo,nb=apoyo(.557)
        t=np.clip((y[zona]-bajo)/np.maximum(.001,alto-bajo),0,1)
        profundidad=np.clip(t*arriba+(1-t)*abajo-z[zona],0,.006)
        mitad=.5*peso[zona]
        z[zona]+=mitad*profundidad
        normal=t[:,None]*na+(1-t[:,None])*nb
        n[zona]+=mitad[:,None]*(normal-n[zona])
    n/=np.maximum(1e-8,np.linalg.norm(n,axis=1,keepdims=True))

def iluminacion(im,origen):
    """Suavizar la sombra ya horneada bajo el ojo sin borrar el poro."""
    from PIL import Image
    foto=np.array(im)
    alto,ancho=foto.shape[:2]
    i,j=int(alto*.54),int(alto*.62)
    y,x=np.ogrid[i:j,0:ancho]
    peso=np.exp(-((abs(x/ancho-.5)-.070)/.044)**4-((y/alto-.589)/.021)**2)
    a=foto[i:j,:,:3]
    # Igualar el tono difuso al del pómulo, respetando la alta frecuencia.
    from PIL import ImageFilter
    suave=np.asarray(im.convert('RGB').filter(ImageFilter.GaussianBlur(12)),dtype=float)
    referencia=suave[int(.553*alto),int(.58*ancho)]
    ajuste=referencia-suave[i:j]
    from vello import paso
    a_u=abs(x/ancho-.5)
    luz=paso(.031,.052,a_u)*paso(.115,.087,a_u)*paso(.541,.591,y/alto)*paso(.615,.598,y/alto)
    intensidad=1.0 if origen.name.endswith('Lucia') else .84 if origen.name.endswith('Carmen') else .65
    ajuste=.94*peso[:,:,None]*ajuste
    claro=intensidad*luz[:,:,None]*[6,7,7]
    a[:]=np.clip(a+ajuste+claro,0,255)
    return Image.fromarray(foto)

def gorra(g,b):
    # La copa debe dejar margen al cráneo en la frente y al pelo de las sienes.
    m=g['meshes'][0]['primitives'][1]
    q=datos(g,b,m['attributes']['POSITION'])
    visor=(q[:,1]>1.762)|((q[:,1]>1.749)&(q[:,2]<.060))
    q[visor,0]*=1.038
    q[visor,2]+=.006*np.clip((q[visor,2]-.064)/.052,0,1)
    x,y,z=q.T
    copa=np.clip((y-1.785)/.055,0,1)*visor
    visera=np.clip((z-.125)/.047,0,1)*visor
    y-=.010*copa+visera*(.013+.011*(x/.07)**2)
    z+=.019*visera
    a=g['accessors'][m['attributes']['POSITION']]
    a.update(min=q.min(0).tolist(),max=q.max(0).tolist())

def expresion(g,b,nombre,lod):
    import json
    from lectura import datos
    m=g['meshes'][0]['primitives'][0]
    a=m['attributes']['POSITION']
    p=datos(g,b,a)
    ref=json.loads((nombre/'pestanas.json').read_text())
    altura=np.mean(np.array(ref)[:,12,0,1])-.007
    x,y,z=p.T
    h=y-altura
    def suave(a,b,q):
        t=np.clip((q-a)/(b-a),0,1)
        return t*t*(3-2*t)
    quien=nombre.name.split('_')[-1]
    if quien=='Lucia':
        menton=suave(-.070,-.114,h)*suave(.035,.107,z)
        x*=1-.09*menton
        y+=.005*menton
        z-=.002*menton
    if quien=='Mateo':
        mejilla=np.exp(-((h+.063)/.03)**2)*suave(.027,.058,abs(x))*suave(.01,.08,z)
        x*=1-.142*mejilla
        barbilla=np.exp(-((h+.104)/.023)**2)*suave(.047,.100,z)
        x*=1-.082*barbilla
        z+=.0045*barbilla
        # Dejar espacio bajo la copa rebajada.
        z-=.009*suave(1.775,1.802,y)*suave(.053,.108,z)
        y-=.012*suave(1.784,1.840,y)
        z-=.005*mejilla
        y+=.004*suave(-.084,-.132,h)*suave(.043,.106,z)
    if quien=='Carmen':
        # Extender el borde inferior del cuello detrás de la abertura de la camisa.
        escote=suave(1.416,1.390,y)*suave(.043,.024,abs(x))*suave(.016,.043,z)
        y-=.049*escote
        z+=.005*escote
    if lod<2:
        parpadeo=m['targets'][0]['POSITION']
        q=datos(g,b,parpadeo)
        from cabello import descanso
        reposo=descanso(nombre)
        p+=q*reposo
        valores=g['accessors'][parpadeo]['sparse']['values']
        inicio=g['bufferViews'][valores['bufferView']]['byteOffset']
        desplazamientos=np.frombuffer(b,dtype='<f4',count=3*g['accessors'][parpadeo]['sparse']['count'],offset=inicio)
        desplazamientos*=1-reposo
        final=datos(g,b,parpadeo)
        g['accessors'][parpadeo].update(min=final.min(0).tolist(),max=final.max(0).tolist())
    g['accessors'][a].update(min=p.min(0).tolist(),max=p.max(0).tolist())

def reduce(g,b,origen,lod):
    """Sustituye la piel lejana por una reducción que mantiene las líneas de contacto."""
    import os,struct,subprocess
    base,binario=lee(origen/'lod0.glb')
    binario=bytearray(binario)
    suaviza(base,binario)
    expresion(base,binario,origen,0)
    alta=base['meshes'][0]['primitives'][0]
    baja=g['meshes'][0]['primitives'][0]
    atributo=lambda clave:datos(base,binario,alta['attributes'][clave])
    p=atributo('POSITION')
    uv=atributo('TEXCOORD_0')
    u,v=uv.T
    borde=(abs(u-.5)<.055)&(abs(v-.471)<.015)
    ojos=(abs(abs(u-.5)-.071)<.036)&(abs(v-.628)<.023)
    # En el globo hay muchas vueltas interiores que nunca asoman.
    # Anclar solo el párpado exterior para no agotar la malla en las cuencas.
    delante=p[:,2]>np.quantile(p[ojos,2],.80)-(.0028 if lod==1 else .0007)
    ojos &= delante
    if lod==2:
        borde &= abs(v-.471)<.007
        ojos &= (abs(abs(u-.5)-.071)<.028)
    zona=(abs(u-.5)<.126)&(v>.428)&(v<.695)
    mascara=np.where(borde|ojos,2,zona.astype(int)).astype('u1')
    if lod==2 and origen.name.endswith('Mateo'):
        # Conservar ambos laterales del cuello entre la mandíbula y la camisa.
        for lado in (-1,1):
            for altura in (1.596,1.628):
                punto=[lado*.060,altura,.040]
                mascara[np.argmin(np.linalg.norm(p-punto,axis=1))]=2
    exe=Path(os.environ.get('CARGO_TARGET_DIR',Path(__file__).resolve().parents[1]/'target'))/'release/reduce'
    entrada=struct.pack('<II',len(p),4050 if lod==1 else 2700)+p.tobytes()
    entrada+=np.c_[atributo('NORMAL'),uv].tobytes()+mascara.tobytes()
    entrada+=datos(base,binario,alta['indices']).tobytes()
    salida=subprocess.run([exe],input=entrada,stdout=subprocess.PIPE,check=True)
    usados,t=np.unique(np.frombuffer(salida.stdout,'<u4'),return_inverse=True)
    esquinas=p[usados][t.reshape(-1,3)]
    aristas=esquinas-np.roll(esquinas,1,axis=1)
    assert np.linalg.norm(aristas,axis=2).max()<.10, 'Simplificación excesiva'
    def anade(x):
        b.extend(b'\0'*(-len(b)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=x.nbytes))
        b.extend(x.tobytes())
        return len(g['bufferViews'])-1
    def cambia(i,x):
        a=g['accessors'][i]
        a.update(count=len(x),bufferView=anade(x))
        if 'min' in a:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
    cambia(baja['indices'],t.astype('<u4'))
    for nombre,i in baja['attributes'].items():cambia(i,atributo(nombre)[usados])
    for d,s in zip(baja.get('targets',[]),alta['targets']):
        a=g['accessors'][d['POSITION']]
        q=datos(base,binario,s['POSITION'])[usados]
        activos=np.flatnonzero(np.any(q!=0,axis=1)).astype('<u4')
        a.update(count=len(q),min=q.min(0).tolist(),max=q.max(0).tolist())
        a['sparse']=dict(count=len(activos),indices=dict(bufferView=anade(activos),componentType=5125),
                         values=dict(bufferView=anade(q[activos])))

def brazos(o,b):
    """Seleccionar las dos islas que contienen los dedos sin incluir las mangas."""
    m=o['meshes'][0]['primitives'][1]
    d=lambda k:datos(o,b,m['attributes'][k])
    nombres=[o['nodes'][i]['name'] for i in o['skins'][0]['joints']]
    mano=np.array(['Finger' in h or h.endswith(' Hand') for h in nombres])[d('JOINTS_0')[:,0]]
    p,grupos=np.unique(d('POSITION'),axis=0,return_inverse=True)
    t=datos(o,b,m['indices']).reshape(-1,3)
    f=grupos[t]
    padre=np.arange(len(p))
    for _ in range(60):
        anterior=padre.copy()
        np.minimum.at(padre,f.ravel(),np.repeat(padre[f].min(1),3))
        padre=padre[padre]
        if np.array_equal(anterior,padre):break
    componente=padre[grupos]
    elegidos=np.isin(componente,np.unique(componente[mano]))
    assert np.abs(d('POSITION')[elegidos,0]).min()>.11
    return d('TEXCOORD_0')[t],elegidos[t[:,0]]

def piel_expuesta(o,b,foto):
    """Igualar el tono al de la cara y conservar los texeles de las prendas."""
    from PIL import Image,ImageDraw,ImageFilter
    nombre=o['scenes'][0]['extras']['id']
    uv,piel=brazos(o,b)
    mascara=Image.new('L',foto.size)
    dibujo=ImageDraw.Draw(mascara)
    triangulos=uv*foto.width
    for t in triangulos[piel]:dibujo.polygon(t.ravel().tolist(),255)
    mascara=mascara.filter(ImageFilter.MaxFilter(5))
    dibujo=ImageDraw.Draw(mascara)
    for t in triangulos[~piel]:dibujo.polygon(t.ravel().tolist(),0)
    pix=np.array(foto.convert('RGB'))
    q=np.asarray(mascara)>0
    parte=pix[q].astype(float)
    tono={'Policia_Mateo':[187,134,105],'Policia_Lucia':[202,157,129],'Policia_Ramon':[171,124,97]}[nombre]
    mediana=np.median(parte,axis=0)
    pix[q]=np.clip(parte+(tono-mediana)*np.clip(parte[:,0:1]/mediana[0]*1.45,0,1),0,255)
    return Image.fromarray(pix)

def brillo(g,b):
    """Más rugosidad en la córnea al sumar mirada y párpados."""
    from PIL import Image,ImageDraw,ImageFilter
    m=g['meshes'][0]['primitives'][1]
    d=lambda k:datos(g,b,m['attributes'][k])
    t=datos(g,b,m['indices']).reshape(-1,3)
    uv=d('TEXCOORD_0')
    h=g['skins'][0]['joints'].index(next(i for i,n in enumerate(g['nodes']) if n['name']=='Bip01 Head'))
    alto=np.linalg.inv(datos(g,b,g['skins'][0]['inverseBindMatrices'])[h].reshape(4,4).T)[1,3]
    x,y,z=d('POSITION').T
    ojo=(abs(x)<.061)&(y>alto+.043)&(y<alto+.126)&(z>.062)
    mascara=Image.new('L',(512,512))
    dibujo=ImageDraw.Draw(mascara)
    for q in uv[t[ojo[t].all(1)]]*512:dibujo.polygon(q.ravel().tolist(),255)
    return mascara.filter(ImageFilter.MaxFilter(3))
