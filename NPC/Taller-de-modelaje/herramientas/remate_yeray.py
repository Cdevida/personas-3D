"""Remate aislado sobre los binarios con rostro aprobado. Medidas en milímetros en reposo."""
import sys,struct,json,runpy
from pathlib import Path
from io import BytesIO
from PIL import Image,ImageFilter,ImageDraw
import numpy as np
argumentos=sys.argv[1:]
sys.argv=sys.argv[:1]
from comprueba import lee,dat,mat
R=Path('Registro/remate-yeray')
P=Path('Personajes/Yeray')
def paso(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def u(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
def carga(n):
    global g,b,piezas,matrices,ruta,cambios,nivel
    nivel=n
    ruta=next((R/'antes/modelo').glob('*_'+n+'.glb'))
    g,b=lee(ruta)
    cambios={}
    piezas={g['materials'][p['material']]['name']:p for p in g['meshes'][0]['primitives']}
    nodos=g['nodes']
    loc=[[o.get('rotation',[0,0,0,1]),o.get('translation',[0,0,0])] for o in nodos]
    a=next(o for o in g['animations'] if o['name']=='reposo')
    for c in a['channels']:
        d=c['target']
        if d['path'] in ('rotation','translation'):
            loc[d['node']][int(d['path']=='translation')]=dat(g,b,a['samplers'][c['sampler']]['output'])[0]
    padre={h:i for i,o in enumerate(nodos) for h in o.get('children',[])}
    def mundo(i):
        m=mat(*loc[i])
        return mundo(padre[i])@m if i in padre else m
    s=g['skins'][0]
    matrices=np.array([mundo(i) for i in s['joints']])@dat(g,b,s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
def atributo(n,k):return dat(g,b,piezas[n]['attributes'][k])
def caras(n):return dat(g,b,piezas[n]['indices']).reshape(-1,3)
def liga(n):
    return (matrices[atributo(n,'JOINTS_0')]*atributo(n,'WEIGHTS_0')[:,:,None,None]).sum(1)
def pos(n):
    m=liga(n)
    return ((m[:,:3,:3]@atributo(n,'POSITION')[:,:,None])[:,:,0]+m[:,:3,3])*1000
def grupos(n):
    f=caras(n)
    padre=list(range(len(pos(n))))
    def raiz(i):
        while i!=padre[i]:i=padre[i]
        return i
    for a,c,d in f:
        padre[raiz(c)]=raiz(a)
        padre[raiz(d)]=raiz(a)
    from collections import defaultdict
    bloques=defaultdict(list)
    for i in range(len(padre)):bloques[raiz(i)].append(i)
    return list(bloques.values())
def bloque(i):
    v=g['bufferViews'][i]
    a=v.get('byteOffset',0)
    return b[a:a+v['byteLength']]
def imagen(i):return Image.open(BytesIO(bloque(g['images'][i]['bufferView']))).convert('RGB')
def cambia(i,v):
    a=g['accessors'][i]
    ref=dat(g,b,i)
    v=np.asarray(v,dtype=ref.dtype).reshape(-1,ref.shape[1])
    a['count']=len(v)
    if 'min' in a:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
    cambios[a['bufferView']]=v.tobytes()
def nuevo(d,tipo,destino=None):
    v=np.ascontiguousarray(d)
    if v.dtype not in ('uint8','uint16'):v=v.astype('<f4')
    i=len(g['bufferViews'])
    g['bufferViews'].append(dict(buffer=0,byteLength=v.nbytes))
    if destino:g['bufferViews'][i]['target']=destino
    cambios[i]=v.tobytes()
    a=dict(bufferView=i,componentType={'uint8':5121,'uint16':5123,'float32':5126}[v.dtype.name],type=tipo,count=len(v))
    if tipo=='VEC3':a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
    g['accessors'].append(a)
    return len(g['accessors'])-1
def anade(n,nombre,v,f,normal,j,w,color,metal,rugosidad,gestos=None):
    m=(matrices[j]*w[:,:,None,None]).sum(1)
    a=np.linalg.inv(m[:,:3,:3])
    locales=(a@(v*.001-m[:,:3,3])[:,:,None])[:,:,0]
    normales=u((a@normal[:,:,None])[:,:,0])
    atr=dict(POSITION=nuevo(locales,'VEC3',34962),NORMAL=nuevo(normales,'VEC3',34962),
             WEIGHTS_0=nuevo(w,'VEC4',34962),JOINTS_0=nuevo(j.astype('u1'),'VEC4',34962),
             COLOR_0=nuevo(color,'VEC3',34962))
    ceros=nuevo(np.zeros_like(v),'VEC3',34962)
    targets=[dict(POSITION=ceros) for _ in range(17)]
    for i,d in (gestos or {}).items():
        if abs(d).max()>1e-6:targets[i]['POSITION']=nuevo(d,'VEC3',34962)
    g['materials'].append(dict(name=nombre,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=metal,roughnessFactor=rugosidad)))
    g['meshes'][0]['primitives'].append(dict(attributes=atr,indices=nuevo(np.asarray(f,'u2').ravel(),'SCALAR',34963),
        material=len(g['materials'])-1,extras=dict(piezas[n]['extras']),targets=targets))
def guarda():
    datos=bytearray()
    for i,a in enumerate(g['bufferViews']):
        d=cambios[i] if i in cambios else bloque(i)
        a.update(byteOffset=len(datos),byteLength=len(d))
        datos.extend(d)
        datos.extend(bytes(-len(datos)%4))
    g['buffers'][0]['byteLength']=len(datos)
    cab=json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    cab+=b' '*(-len(cab)%4)
    with (P/'datos'/('remate-'+nivel+'.glb')).open('wb') as archivo:
        archivo.write(struct.pack('<4sIII4s',b'glTF',2,28+len(cab)+len(datos),len(cab),b'JSON'))
        archivo.write(cab)
        archivo.write(struct.pack('<I4s',len(datos),b'BIN\0'))
        archivo.write(datos)
def orejas():
    n='cabeza'
    v=pos(n)
    x,y,z=v.T
    # El hélix de 04 queda más atrás y el lóbulo desciende hacia la mandíbula.
    a=abs(x)
    k=paso(63,73,a)*paso(18,30,z)*paso(71,55,z)*paso(1603,1617,y)*paso(1689,1673,y)
    s=paso(1613,1678,y)
    delta=np.c_[np.sign(x)*(-1.5+1.6*paso(1634,1615,y)), -7.5+3*s, -9-7*s+.08*(z-42)]*k[:,None]
    f=caras(n)
    # Relajar el contorno del pabellón y mantener sin cambios la inserción en la mejilla.
    v=v+delta
    for _ in range(5):
        q=np.zeros_like(v)
        np.add.at(q,f.ravel(),v[np.roll(f,1,1).ravel()])
        v+=(q/np.maximum(np.bincount(f.ravel(),minlength=len(v)),1)[:,None]-v)*k[:,None]*(.11+.35*paso(1655,1675,y))[:,None]
    # La concha se abre hacia el trago. El surco sigue por dentro la curva
    # del hélix y deja delante un pliegue bifurcado de cartílago.
    _,alto,fondo=v.T
    t=alto-1644
    q=fondo-31+.20*t
    r=np.hypot(q/13,t/21)
    arco=paso(9,-1,q-.42*t)*paso(-21,-10,t)
    surco=np.exp(-((r-.78)/.18)**2)*arco
    pliegue=np.exp(-((q+5.4-.014*t*t)/2.8)**2-(t/12)**4)
    rama=np.exp(-((t-5+.45*q)/2.4)**2-((q-1)/7)**2)
    trago=np.exp(-((q-10)/3.2)**2-((t+6)/4.2)**2)
    concha=np.exp(-((q-4)/4.4)**2-((t+6)/5.8)**2)
    v[:,0]+=np.sign(x)*k*(2.5*pliegue+2.2*rama+3.6*trago-4.1*concha-3.1*surco)
    m=liga(n)[:,:3,:3]
    o=atributo(n,'POSITION').copy()
    o+=np.linalg.solve(m,(v-pos(n))[:,:,None])[:,:,0]*.001
    cambia(piezas[n]['attributes']['POSITION'],o)
    nor=atributo(n,'NORMAL').copy()
    t=o[f]
    c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    suma=np.zeros_like(o)
    for i in range(3):np.add.at(suma,f[:,i],c)
    d=(k>0)&(np.linalg.norm(suma,axis=1)>1e-12)
    nor[d]=u(suma[d])
    cambia(piezas[n]['attributes']['NORMAL'],nor)
def curva(a):
    return np.interp(a,[9,15,28,40,49,58],[11.3,13.2,15,15.2,13.7,8.5])
def ancho(a):
    return np.interp(a,[8,14,25,38,47,54,59],[.3,4.2,4.6,4.1,3.3,2,.15])
def piel():
    base=np.array(runpy.run_path(str(P/"ficha.py"))["piel_remate"])
    brazos=np.load(P/'datos/brazo.npy',mmap_mode='r')[::-1]
    mapa=np.load(P/'datos/cara-nueva.npy',mmap_mode='r')[::-1]
    # La frontera común se identifica por las coordenadas del modelo, a ambos
    # lados de la costura UV. Se prolonga la base al margen de filtrado.
    borde=[]
    for n in ('cabeza','cuerpo'):
        borde.append({tuple(q.round(2)) for q in pos(n) if 1520<q[1]<1610})
    comun=borde[0]&borde[1]
    azar=np.random.default_rng(744)
    for i in (0,2):
        im=imagen(i)
        c=np.array(im)
        n='cuerpo' if i else 'cabeza'
        toca=np.array([tuple(q.round(2)) in comun for q in pos(n)])
        uv=atributo(n,'TEXCOORD_0')*im.size
        margen=Image.new('L',im.size)
        lapiz=ImageDraw.Draw(margen)
        radio=max(2,round(im.width*.006))
        for tr in caras(n):
            for a,h in zip(tr,np.roll(tr,1)):
                if toca[a] and toca[h]:lapiz.line([tuple(uv[a]),tuple(uv[h])],255,radio*2)
        borde_uv=np.asarray(margen.filter(ImageFilter.GaussianBlur(radio*.55)))/255
        difusa=np.asarray(im.filter(ImageFilter.GaussianBlur(max(2,im.width*.003))))
        for j in range(0,im.height,80):
            m=slice(j,j+80)
            rgb=c[m].astype('f')
            filas=(np.arange(j,min(j+80,im.height))+.5)/im.height
            cols=(np.arange(im.width)+.5)/im.width
            if i==0:
                x,y,z=np.nan_to_num(mapa[(filas*len(mapa)).astype(int)[:,None],(cols*mapa.shape[1]).astype(int)]).transpose(2,0,1)*1000
                a=abs(x)
                cara=paso(-58,-99,y)*paso(62,34,z)*paso(-137,-113,z)
                # Retirar la base anterior conservando pecas, poros, rubor y afeitado.
                rgb+=(base-[168,132,111])*cara[...,None]
                rubor=np.exp(-((a-39)/27)**2-((z+31)/23)**2)*cara
                rgb+=rubor[...,None]*[9,11,12]-rubor[...,None]*paso(-32,-56,z)[...,None]*[0,2,10]
                lateral=paso(-106,-71,y)*paso(25,-4,z)*paso(-144,-110,z)
                # En ambas orillas de la costura, retirar la pigmentación del mapa
                # antiguo y conservar la misma base y el grano de alta frecuencia.
                cuello=paso(-58,-86,z)*paso(-129,-91,y)
                rgb+=(base-difusa[m]-(base-[168,132,111])*cara[...,None])*cuello[...,None]
                rgb+=lateral[...,None]*[-2,1,3]*(1-cuello[...,None])
                ceja=paso(7,15,a)*paso(61,50,a)*paso(-100,-125,y)
                ceja*=np.exp(-((z-curva(a)+.65*np.sign(x))/(ancho(a)+.7))**2)
                rgb+=(np.array([56,33,23])-rgb)*ceja[...,None]*.59
            else:
                # Tronco, cuello y extremidades tienen islas UV y bases de partida distintas.
                a=abs(cols[None,:]-.379)
                cuello=paso(.195,.145,a)*paso(.25,.135,filas[:,None])
                cuerpo=paso(.19,.13,a)*paso(.86,.74,filas[:,None])
                antiguo=np.array([160,117,94])+cuerpo[...,None]*[7,9,10]
                rgb+=base-antiguo
                # Conservar parte del bronceado original de la piel descubierta
                # desde la manga hasta los dedos, sin cortes en las muñecas.
                largo=brazos[(filas*len(brazos)).astype(int)[:,None],(cols*brazos.shape[1]).astype(int),2]
                expuesto=paso(.51,.28,np.nan_to_num(largo,nan=1.))
                rgb+=expuesto[...,None]*[0,-2,-7]
                # La sombra de afeitado se desvanece desde la mandíbula hacia
                # la garganta. Sigue el contorno del cuello hasta la patilla.
                afeitado=paso(.166,.074,filas[:,None])*paso(.115,.058,a)
                nuca=base+azar.normal(0,2,(*rgb.shape[:2],1))+afeitado[...,None]*[-7,-3,1]
                rgb+=(nuca-rgb)*cuello[...,None]
            rgb+=(base-rgb)*borde_uv[m,...,None]
            c[m]=np.clip(rgb,0,255)
        salida=BytesIO()
        Image.fromarray(c).save(salida,'JPEG',quality=97,subsampling=0)
        cambios[g['images'][i]['bufferView']]=salida.getvalue()
def cejas():
    # Quitar únicamente las hebras frontales del material compartido con la patilla.
    n='ceja'
    v=pos(n)
    f=caras(n)
    centros=v[f].mean(1)
    k=(centros[:,2]>119)&(centros[:,1]<1701)&(centros[:,1]>1676)
    cambia(piezas[n]['indices'],f[~k])
    rng=np.random.default_rng(746)
    cantidad={'cine':840,'LOD1':205,'LOD2':64}.get(nivel,510)
    s=np.repeat([-1,1],cantidad)[:,None]
    a=rng.uniform(9,53,(len(s),1))
    t=np.array([0,.53,1.])[None,:]
    largo=rng.uniform(3.3,7.7,a.shape)
    x=a+t*largo
    h=curva(x)+rng.normal(0,.35,a.shape)+ancho(x)*rng.uniform(-1,1,a.shape)*(1-.19*t)
    h+=t*(rng.normal(.15,.55,a.shape)+2.4*paso(24,10,a))+.42*np.sin(np.pi*t)
    grosor=rng.uniform(.049,.091,a.shape)*np.array([.78,1,.08])*(1-.46*paso(43,60,x))
    y=1676.754+h-.65*s
    xy=np.stack([np.repeat((x*s)[:,:,None],2,2),y[:,:,None]+grosor[:,:,None]*[-1,1]],3).reshape(-1,2)
    v=pos('cabeza')
    tri=caras('cabeza')
    p=v[tri]
    tri=tri[(p[:,:,1].max(1)>1676)&(p[:,:,1].min(1)<1704)&(p[:,:,2].mean(1)>95)]
    salida=np.zeros((len(xy),3))
    cual=np.zeros(len(xy),int)
    z=np.zeros(len(xy))
    for j,(A,B,C) in enumerate(v[tri]):
        M=np.array([B[:2]-A[:2],C[:2]-A[:2]])
        if abs(np.linalg.det(M))<1e-5:continue
        d=(xy-A[:2])@np.linalg.inv(M)
        w=np.c_[1-d.sum(1),d]
        fondo=w@np.array([A[2],B[2],C[2]])
        m=(w.min(1)>-1e-5)&(fondo>z)
        salida[m]=w[m]
        cual[m]=j
        z[m]=fondo[m]
    assert z.min()>90,z.min()
    def interp(datos):return (datos[tri[cual]]*salida[:,:,None]).sum(1)
    z+=np.tile([.22,.22,.46,.46,.32,.32],len(s))
    v=np.c_[xy,z]
    normal=u(interp(atributo('cabeza','NORMAL'))@matrices[5,:3,:3].T)
    f=(np.arange(len(s))[:,None,None]*6+np.array([[0,2,1],[1,2,3],[2,4,3],[3,4,5]])).reshape(-1,3)
    f[:cantidad*4]=f[:cantidad*4,::-1]
    j=np.tile([5,0,0,0],(len(v),1))
    w=np.tile([1.,0,0,0],(len(v),1))
    gestos={i:interp(dat(g,b,m['POSITION'])) for i,m in enumerate(piezas['cabeza']['targets'])}
    c=rng.uniform(.66,1.43,(len(s),1))*[.042,.018,.009]
    anade(n,'Castaño',v,f,normal,j,w,np.repeat(c,6,0),0,.87,gestos)
def soporte():
    lista=[]
    for n in ('punto','canalé','cuerpo'):
        if n not in piezas:continue
        t=pos(n)[caras(n)]
        k=(t[:,:,1].max(1)>1470)&(t[:,:,1].min(1)<1600)&(abs(t[:,:,0]).min(1)<108)
        lista.extend(t[k])
    a,b,c=np.array(lista).transpose(1,0,2)
    ab=b-a
    ac=c-a
    def rayo(p,d):
        h=np.cross(d,ac)
        det=(ab*h).sum(1)
        inversa=1/np.where(abs(det)<1e-9,1e12,det)
        s=p-a
        u=(s*h).sum(1)*inversa
        q=np.cross(s,ab)
        v=(q@d)*inversa
        dist=(ac*q).sum(1)*inversa
        ok=(u>=0)&(v>=0)&(u+v<=1)&(dist<19)&(dist>-26)
        return dist[ok].max() if ok.any() else np.nan
    return rayo
def cadena():
    n='oro'
    grupos_oro=grupos(n)
    assert len(grupos_oro)==65
    eslabones=grupos_oro[2:62]
    f=caras(n)
    quita=np.isin(f[:,0],np.concatenate(eslabones))
    cambia(piezas[n]['indices'],f[~quita])
    rayo=soporte()
    def suaviza(p):return .5*p+.25*(np.roll(p,1,0)+np.roll(p,-1,0))
    def remuestrea(p,N):
        q=np.vstack([p,p[0]])
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        return np.array([np.interp(np.arange(N)*s[-1]/N,s,e) for e in q.T]).T
    t=np.arange(180)*np.pi/90
    radial=np.c_[np.sin(t),0*t,np.cos(t)]
    altura=1550-38*np.cos(t)-5*np.cos(t)**2
    origen=np.c_[0*t,altura,0*t+32]
    p=origen+radial*(71-8*paso(0,-1,np.cos(t)))[:,None]
    d=u(radial+np.c_[0*t,1.65-1.32*np.cos(t),0*t])
    dist=np.array([rayo(o,a) for o,a in zip(p,d)])
    assert np.isfinite(dist).all(),np.where(~np.isfinite(dist))
    p+=d*dist[:,None]
    for _ in range(6):p=suaviza(p)
    N,M,L={'LOD2':(50,7,4),'LOD1':(64,9,5),'cine':(72,20,8)}.get(nivel,(72,14,6))
    p=remuestrea(p,N)
    anterior=pos(n)
    centros=np.array([anterior[i].mean(0) for i in eslabones])
    e=u(np.roll(p,-1,0)-np.roll(p,1,0))
    radial=u((p-[0,0,32])*[1,0,1])
    d=u(radial+np.array([0,1,0])*(1.65-1.32*radial[:,2:]))
    b=u(np.cross(d,e))
    d=u(np.cross(e,b))
    # Curva de apoyo y holgura según la sección del eslabón.
    distancia=np.array([rayo(o,a) for o,a in zip(p,d)])
    distancia=np.nan_to_num(distancia)
    p+=d*(np.maximum(suaviza(distancia),distancia-.48)+2.18)[:,None]
    if nivel=='LOD2':
        # En el nivel lejano desaparece el canalé. Conservar la caída continua
        # del nivel cercano antes de acercar cada canto a la superficie reducida.
        r0=R/'curva.npy'
        p=np.load(r0)
    p=remuestrea(p,N)
    if nivel=='LOD0':np.save(R/'curva.npy',p)
    if nivel=="LOD2":
        radial=u((p-[0,0,32])*[1,0,1])
        d=u(radial+np.array([0,1,0])*(1.65-1.32*radial[:,2:]))
    e=u(np.roll(p,-1,0)-np.roll(p,1,0))
    b=u(np.cross(d,e))
    d=u(np.cross(e,b))
    paso_medio=np.mean(np.linalg.norm(np.roll(p,-1,0)-p,axis=1))
    t=np.arange(M)*2*np.pi/M
    l=np.arange(L)*2*np.pi/L
    # Dos caras planas y cantos redondeados como en la cadena de la 03.
    canto=np.sign(np.cos(l))*np.abs(np.cos(l))**.61
    plano=np.sign(np.sin(l))*np.abs(np.sin(l))**.58
    v=[];normal=[];col=[];pesos=[];huesos=[];caras_nuevas=[]
    for i,centro in enumerate(p):
        # La torsión de media vuelta intercala las dos ramas de la cadena barbada.
        largo=paso_medio*.89
        a=largo*np.cos(t)
        h=2.96*np.sin(t)+.32*a
        prof=1.02*np.sin(2*t)
        linea=centro+a[:,None]*e[i]+h[:,None]*b[i]+prof[:,None]*d[i]
        tangente=u(np.roll(linea,-1,0)-np.roll(linea,1,0))
        lado=u(np.cross(tangente,d[i]))
        cara=u(np.cross(lado,tangente))
        puntos=linea[:,None]+lado[:,None]*1.41*canto[None,:,None]+cara[:,None]*.83*plano[None,:,None]
        v.extend(puntos.reshape(-1,3))
        normal.extend(u(lado[:,None]*np.cos(l)[None,:,None]+cara[:,None]*2.3*np.sin(l)[None,:,None]).reshape(-1,3))
        brillo=(.23+.72*paso(-.95,.58,np.sin(l)))*(.31+.69*paso(-1.28,.68,prof[:,None]))
        brillo*=1-.49*paso(-.2,-1,np.cos(l))
        col.extend(brillo.reshape(-1,1)*[.53,.52,.515])
        j=eslabones[np.argmin(np.linalg.norm(centros-centro,axis=1))][0]
        huesos.extend([atributo(n,'JOINTS_0')[j]]*(M*L))
        pesos.extend([atributo(n,'WEIGHTS_0')[j]]*(M*L))
        for a in range(M):
            for c in range(L):
                q=[i*M*L+((a+x)%M)*L+(c+y)%L for x,y in [(0,0),(1,0),(1,1),(0,1)]]
                caras_nuevas.extend([[q[0],q[1],q[2]],[q[0],q[2],q[3]]])
    # Medir el apoyo en los dos cantos además del centro. Una tangente suave
    # evita que un salto del canalé levante un solo eslabón.
    vv=np.array(v).reshape(N,M*L,3)
    correccion=[]
    for i,anillo in enumerate(vv):
        muestras=[rayo(q,d[i]) for q in anillo]
        correccion.append(np.nanmax(muestras))
    delta=np.clip(correccion,-5 if nivel=="LOD2" else -3,19)
    for _ in range(7 if nivel=="LOD2" else 3):delta=np.maximum(delta,suaviza(delta)-.18)
    vv+=d[:,None,:]*(delta+.16)[:,None,None]
    print('Apoyo en mm, percentiles',np.percentile(delta+.16-correccion,[0,50,95,100]))
    anade(n,'Plata',vv.reshape(-1,3),caras_nuevas,np.array(normal),np.array(huesos),np.array(pesos),np.array(col),.86,.31)
    print(nivel,N,'eslabones, paso medio',round(paso_medio,2))
if __name__=='__main__':
    for n in argumentos:
        carga(n)
        if 'oro' in piezas:cadena()
        cejas()
        orejas()
        piel()
        guarda()
