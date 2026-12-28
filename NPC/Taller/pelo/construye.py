"""Peines de otro proyecto propio adaptados a las cabezas de la fábrica, en reposo."""
import sys
from pathlib import Path
aqui=Path(__file__).resolve().parent
sys.path[:0]=[str(aqui),str(aqui.parent/'fabrica')]
from lectura import lee,datos
from pelo import *
import peinados as cortes
import melenas as largas

def sistema(g,b):
    piel,cuerpo=g['meshes'][0]['primitives'][:2]
    d=lambda i:datos(g,b,i)
    p=d(piel['attributes']['POSITION'])
    ojo=d(cuerpo['attributes']['POSITION'])
    cierre=d(piel['targets'][0]['POSITION'])[:,1]
    y=p[cierre<.7*cierre.min(),1].mean()-.007
    frente=ojo[np.abs(ojo[:,1]-y)<.012,2].max()
    centro=np.array([0,y,frente])
    ancho=np.percentile(np.abs(p[(p[:,1]>y+.022)&(p[:,1]<y+.052),0]),98)
    escala=np.array([ancho/.074,(frente-p[:,2].min())/.185,(p[:,1].max()-y)/.106])
    def local(q):return (q-centro)[:,[0,2,1]]*[1,-1,1]/escala
    def mundo(q):return (q*escala*[1,-1,1])[:,[0,2,1]]+centro
    def normal(q):return norma((q/escala*[1,-1,1])[:,[0,2,1]])
    P=local(p)
    N=norma(d(piel['attributes']['NORMAL'])[:,[0,2,1]]*[1,-1,1]*escala)
    T=d(piel['indices']).reshape(-1,3)
    B=local(ojo)
    F=d(cuerpo['indices']).reshape(-1,3)
    F=F[(B[F,2].max(1)<-.112)&(B[F,2].min(1)>-.29)]
    ch=Choque(np.vstack([P,B]),np.vstack([T,F+len(P)]).tolist())
    print('Centro, escala',centro,escala)
    return P,T,N,ch,mundo,normal,local

def cuero(P,mujer):
    x,y,z=P.T*1000
    ore=paso(72,81,np.abs(x))*paso(63,80,y)*paso(123,113,y)*paso(27,10,z)
    return cortes.cuero_hombre(P,None,ore,mujer)

def mechon(d,i,m,k,factor,tono):
    """Tubo elíptico con dorso aplanado. Los dos extremos se cierran en un vértice."""
    p=d['c'][i]
    # Conservar más secciones allí donde se dobla la guía.
    giros=norma(np.diff(p,axis=0))
    curva=np.r_[0,np.linalg.norm(np.diff(giros,axis=0),axis=1),0]
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    peso=dist/max(.001,dist[-1])+np.cumsum(curva)*.13
    u=np.interp(np.linspace(0,peso[-1],m),peso,np.arange(len(p)))
    def toma(clave):
        a=d[clave][i]
        return np.interp(u,np.arange(len(p)),a) if a.ndim==1 else np.stack([np.interp(u,np.arange(len(p)),v) for v in a.T],1)
    if 'redondea' in d:
        # Reservar el último anillo para cerrar en unos milímetros.
        u[-2]=len(p)-1-.36
    G=toma('c')
    L=norma(toma('l'))
    F=norma(toma('f'))
    A,H=toma('a')*factor,toma('h')*factor
    if 'redondea' in d:
        A[-2],H[-2]=A[-3]*.63,H[-3]*.62
    a=np.arange(k)*2*np.pi/k
    x,y=np.cos(a),np.sin(a)
    M=np.arange(1,m-1).repeat(k)
    j=np.tile(np.arange(k),m-2)
    M=np.r_[0,M,m-1]
    j=np.r_[0,j,0]
    A[[0,-1]]=0
    H[[0,-1]]=0
    V=G[M]+L[M]*(A[M]*x[j])[:,None]+F[M]*(H[M]*np.maximum(y[j],.45*y[j]))[:,None]
    N=norma(L[M]*(H[M]*x[j])[:,None]+F[M]*(A[M]*y[j])[:,None])
    N[0],N[-1]=F[0],F[-1]
    z=d['z'][i]
    v=(.57+.62*np.minimum(1,np.interp(u,np.arange(len(p)),dist)[M]/.055))*(.77+.46*z)
    # La misma veta va y vuelve por la cara interior, sin costura.
    uv=np.c_[z+x[j]*A.max()/.135,z+M/m]
    C=v[:,None]*tono
    # l = tangente × frente, por lo que la sección gira en sentido horario.
    h=np.arange(k)
    t=(h+1)%k
    filas=np.arange(m-3)[:,None]*k+1
    r,s=(filas+h).ravel(),(filas+t).ravel()
    f=len(V)-1
    T=np.vstack([np.c_[0*h,h+1,t+1],np.c_[r,r+k,s],np.c_[s,r+k,s+k],np.c_[t+f-k,h+f-k,h*0+f]])
    return V,N,uv,C,T

def guarda(ruta,nivel,Z,sistema_,tono,limite):
    P,T,N,ch,mundo,normal,local=sistema_
    g,b=lee(ruta/f'lod{nivel}.glb')
    piel=g['meshes'][0]['primitives'][0]
    p=local(datos(g,b,piel['attributes']['POSITION']))
    n=datos(g,b,piel['attributes']['NORMAL'])
    t=datos(g,b,piel['indices']).reshape(-1,3)
    quien=ruta.name.split('_')[-1]
    w=cuero(p,quien in ('Carmen','Lucia'))
    if quien=='Carmen':
        w*=1-paso(.053,.038,abs(p[:,0]))*paso(.059,.035,p[:,1])*paso(.074,.060,p[:,2])
    if quien=='Ramon':
        w*=1-paso(.070,.049,abs(p[:,0]))*paso(.046,.025,p[:,1])*paso(.069,.051,p[:,2])
        if nivel:
            # Los triángulos largos de lejos no deben proyectar una cuña en la frente.
            w*=1-paso(.054,.038,abs(p[:,0]))*paso(.060,.028,p[:,1])*paso(.088,.064,p[:,2])
    if quien=='Mateo':w*=paso(.084,.062,p[:,2])
    t=t[w[t].max(1)>.02]
    indices,t=np.unique(t.ravel(),return_inverse=True)
    t=t.reshape(-1,3)
    a=w[indices]
    casco=dict(p=mundo(p[indices])+n[indices]*.00065,n=n[indices],t=t,c=np.c_[np.ones((len(a),1))*tono*.60,a**2])
    piezas=[]
    total=len(t)
    azar=np.random.default_rng(413)
    listas=[]
    for capa,(d,_) in enumerate(Z):
        lista=azar.permutation(len(d['c']))
        if quien=='Carmen':
            # Distribución uniforme a ambos lados hasta en la versión lejana.
            lista=np.arange(len(lista))
            if nivel:lista=lista[np.argsort((lista*.61803399)%1)]
        if quien=='Lucia' and capa<2:
            lista=np.r_[np.arange(0,32,2),np.arange(1,32,2),lista[lista>=32]] if nivel==0 else np.r_[np.arange(0,32,3),lista[lista>=32]]
        if quien=='Ramon':
            if capa==0:
                inicio=len(lista)-56
                lista=np.r_[np.arange(24),np.arange(inicio,len(lista)),lista[(lista>=24)&(lista<inicio)]]
                if nivel:lista=np.r_[np.arange(0,24,2),np.arange(inicio,len(lista),5),np.arange(inicio+1,len(lista),5),lista[80:]]
            else:
                lista=np.r_[np.arange(0,24,2),np.arange(1,24,2),lista[lista>=24]]
                if nivel==2:lista=np.r_[np.arange(1,24,4),lista[24:]]
        if quien=='Lucia' and capa==2:
            lista=np.r_[0,1,2,lista[lista>=3]]
        if quien=='Mateo':
            lista=lista[d['c'][lista,0,2]<.061]
        listas.append(lista)
    # Turnos de las capas de base, medias y finas.
    turnos={'Carmen':[0,1,0,2,1,3,0,1,2,0],'Lucia':[2,0,3,1,0,1,0,3,2,1,0,1,0],
            'Ramon':[0,1,0,2,0,1,0,2,0,1],'Mateo':[0,1,2]}[quien]
    for vuelta in range(900):
        c=turnos[vuelta%len(turnos)]
        if not len(listas[c]):continue
        i=listas[c][0]
        listas[c]=listas[c][1:]
        d=Z[c][0]
        largo=np.linalg.norm(np.diff(d['c'][i],axis=0),axis=1).sum()
        m=max(5,min([14,10,7][nivel],int(5+largo*[26,16,8][nivel])))
        if quien=='Carmen':d['redondea']=True
        if quien in ('Mateo','Ramon'):
            m=[6,4,3][nivel]+int(largo>.067)
            if largo>.14:m=[11,8,6][nivel]
        if quien=='Lucia' and c==3:m=[14,10,7][nivel]
        k=8 if c<2 and nivel==0 else 6
        if total+2*k*(m-2)>limite:break
        color=tono
        if quien=='Ramon':
            x,y,z=d['c'][i,0]
            sien=paso(.045,.071,abs(x))*paso(.058,.012,z)
            color=tono+(.002+.27*sien)*np.ones(3)*azar.uniform(.1,1.2)
            if azar.random()<.11:color=color+azar.uniform(.04,.16)
        partes=mechon(d,i,m,k,[1.15,1.56,2.1][nivel],color)
        piezas.append(partes)
        total+=len(partes[-1])
    v,n,uv,c,t=zip(*piezas)
    puntas=np.cumsum([0]+[len(q) for q in v])
    pelo=dict(p=mundo(np.vstack(v)),n=normal(np.vstack(n)),uv=np.vstack(uv),c=np.vstack(c),t=np.vstack([f+j for f,j in zip(t,puntas)]))
    if quien=='Mateo':
        for malla in (pelo,casco):
            v=local(malla['p'])
            arriba=paso(.025,.065,v[:,2])*paso(.043,.085,v[:,1])
            v[:,0]*=1-.075*arriba
            malla['p']=mundo(v)
    if quien=='Ramon':
        v=local(pelo['p'])
        gris=paso(.067,.016,v[:,2])*paso(.044,.069,abs(v[:,0]))*paso(.142,.075,v[:,1])
        pelo['c']+=gris[:,None]*[.23,.245,.26]
        v=local(casco['p'])
        gris=paso(.072,.025,v[:,2])*paso(.041,.060,abs(v[:,0]))*paso(.142,.075,v[:,1])
        casco['c'][:,:3]+=gris[:,None]*[.092,.095,.102]
    if quien=='Lucia':
        v=local(pelo['p'])
        # Afinar el borde que cubre la patilla.
        v[:,0]*=1-.035*paso(.034,.012,v[:,2])*paso(.085,.04,v[:,1])
        pelo['p']=mundo(v)
    print(ruta.name,nivel,len(t),'mechones',total,'triángulos',len(casco['t']),'en el casquete')
    for nombre,malla in [('Pelo',pelo),('Nacimiento',casco)]:
        altura=local(malla['p'])[:,2]
        caida=paso(-.065,-.185,altura)
        malla['pesos']=np.c_[1-caida,caida*(1-caida),caida**2,0*caida]
        np.savez(ruta/f'{nombre}{nivel}.npz',**malla)

def crea(ruta):
    sis=sistema(*lee(ruta/'lod0.glb'))
    P,T,N,ch,*_=sis
    quien=ruta.name.split('_')[-1]
    w=cuero(P,quien in ('Carmen','Lucia'))
    np.savez(ruta/"raices.npz",peso=w,p=P,t=T,n=N)
    from caida import media
    if quien=='Carmen':
        Z=media(P,T,N,ch,w,np.random.default_rng(5),cortes.separados)
        tono=[.064,.025,.014]
    elif quien=='Lucia':
        r=np.random.default_rng(8)
        Z,_=largas.recogido(P,T,None,N,ch,w,'mono',r,cortes.separados)
        raices=ch.cerca(np.array([[-.05,.012,.064],[.052,.014,.061],[-.057,.022,.054]]))[0]
        peine=largas.Peine(ch,dict(raya=.016,vol=.003))
        lineas,_,_=peine.cae(raices,[-.080,-.056,-.045],.002)
        G=largas.suaviza(largas.reparte(lineas,14))
        G=largas.ondula(G,(.004,.095,.8),r,ch,np.zeros(3))
        extras=largas.lazo(G,ch,.0045,.0018,r,punta=2.)
        from caida import raya
        for c in range(3):
            Z[c]=(largas.junta([raya(ch,r,c),Z[c][0]]),14)
        # Los tres sueltos se conservan antes de las guías de la raya.
        Z[2]=(largas.junta([extras,Z[2][0]]),14)
        tono=[.126,.064,.034]
    else:
        k=cortes.CORTES['atras' if quien=='Ramon' else 'degradado'].copy()
        if quien=='Mateo':
            k.update(desde=0,lados=.014,capas=cortes.CORTES['atras']['capas'])
        k.update(lados=.031 if quien=='Mateo' else .043,alza=.055,pega=.006,
                 capas=[(.014,.019,.0045),(.011,.013,.0034),(.010,.006,.0025)])
        r=np.random.default_rng(7)
        Z=cortes.mechones(P,T,None,N,ch,w,k,r)
        if quien=='Ramon':
            from caida import frente
            for c,(_,an,gr) in enumerate(k['capas']):
                R=frente(ch,r,c)
                H,nn=ch.cerca(R)
                G=cortes.guias(ch,H,nn,k,r,11,.00075*c)
                d=largas.lazo(G,ch,an,gr,r,punta=3.,raiz=.34)
                Z[c]=(largas.junta([d,Z[c][0]]),11)
        for d,_ in Z:
            p=d['c']
            # La sección interior se pega al cráneo en patillas y nuca.
            h,nn=ch.cerca(p.reshape(-1,3))
            paso_=np.linspace(0,1,p.shape[1])
            bajo=paso(.067,.029,p[:,0,2])
            a=(.00032+.00092*paso_)[None,:]*bajo[:,None]
            p[:]=largas.suaviza(p*(1-bajo[:,None,None])+(h.reshape(p.shape)*bajo[:,None,None]+nn.reshape(p.shape)*a[:,:,None]),1)
            d['h']*=1-.74*bajo[:,None]
            d['a']*=1+.22*bajo[:,None]
        from caida import nuca
        for c,(d,_) in enumerate(Z):
            guia=nuca(ch,r,c,quien=='Mateo')
            alto=d['c'][:,0,2]>.049
            if quien=='Ramon':alto[:24]=False
            else:alto[:]=False
            d={k:v[alto] for k,v in d.items()}
            if quien=='Ramon':
                from caida import coronilla
                # Las guías cortas dan espesor por debajo del barrido largo.
                d={k:v[:12] for k,v in d.items()}
                h,nn=ch.cerca(d['c'].reshape(-1,3))
                d['c']=(h+nn*.002).reshape(d['c'].shape)
                d=largas.junta([coronilla(ch,r,c),d])
            Z[c]=(largas.junta([d,guia]),11)
        tono=[.048,.035,.026] if quien=='Ramon' else [.040,.020,.013]
    g,_=lee(ruta/'lod0.glb')
    fijos=sum(g['accessors'][m['indices']]['count']//3 for m in g['meshes'][0]['primitives'])
    maximo=21700 if quien=='Carmen' else 64000-fijos
    for nivel,limite in enumerate([maximo,6200,2400]):
        guarda(ruta,nivel,Z,sis,np.array(tono),limite)

for carpeta in sys.argv[sys.argv.index('--')+1:]:crea(Path(carpeta))

# En el entorno sin audio PulseAudio bloquea el cierre de Blender.
# Solo para estos lotes, tras terminar de escribir todos los archivos.
if bpy.app.background:
    import os
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)
