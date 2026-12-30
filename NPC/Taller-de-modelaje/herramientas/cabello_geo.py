"""Dirección y caída desde las raíces sobre la superficie de cada cabeza."""
from melena import np,paso,u_

def recogido(r,centro,raiz,superficie,capa,hebras):
    from campana import pulido
    def curva(d,aire):
        # Raya a la derecha y arco lateral menos tirante, sin desplazar la raíz.
        d=d.copy()
        d[...,0]*=-1
        t=np.linspace(0,1,d.shape[1])[None,:] if d.ndim==3 else 0
        onda=np.sin(t*9+4*d[...,0])
        d[...,0]+=.084*onda*np.sin(t*np.pi)
        d[...,0]+=.21*np.tanh(14*(d[...,0]+.13))*np.sin(t*np.pi)*paso(-.1,-.65,d[...,1])
        return superficie(d,aire*(1+.13*paso(-.25,.4,d[...,2])+.044*onda))
    def cinta(nombre,P,ancho,tipos,*eje):
        if nombre=='moño':
            P[:,1:,1]+=.004
            P[:,1:,2]+=.004
        if nombre in ("partido","recogido"):
            P[:,1:-1]=.19*P[:,:-2]+.62*P[:,1:-1]+.19*P[:,2:]
        if nombre=="moño":
            P[:,:,0]*=1.09
            P[:,:,1]+=.003*np.sin(np.arange(len(P))[:,None]*2.4)*np.sin(np.linspace(0,np.pi,P.shape[1]))
        capa(nombre,P,ancho,tipos,*eje)
    from piel_geo import entrada
    pulido(r,centro,lambda az:raiz(az)+entrada(-az),curva,cinta,hebras)
    # Guías interiores para que la raya y la coronilla conserven densidad al reducir.
    from melena import esf
    az=np.linspace(-178,178,246)[:,None]
    t=np.linspace(0,1,13)[None,:]
    el=raiz(az)+entrada(az)
    ang=az+(np.sign(az)*177-az)*t**1.25
    elev=el*(1-t)-29*t+(57-.23*abs(az))*np.sin(t*np.pi)
    p=superficie(esf(ang,elev),.005*np.sin(t*np.pi))
    capa('base',p,.018,[0,1])
    transicion(r,raiz,superficie,hebras,entrada)

def arco(K,l,barba):
    K[:,0]=[.010,.018,.028,.039,.049,.056]
    if barba:
        K[:,1]=[.019,.021,.022,.022,.020,.014]
    else:
        K[:,1]=[.015,.019,.023,.025,.024,.016]
        if l<0:K[:,1]+=.0008

def ondas(r,centro,raiz,superficie,capa,hebras,sup,veterano):
    from cabello_uip import corte
    def curva(d,aire):
        t=np.linspace(0,1,d.shape[1])[None,:]
        frente=paso(-.31,-.68,d[:,:,1])*paso(.31,.6,d[:,:,2])
        fase=d[:,:1,0]*14+d[:,:1,2]*4
        onda=np.sin(6*t+fase)-np.sin(fase)
        d=d.copy()
        d[:,:,0]+=(.158*onda-.08*t)*frente
        d[:,:,2]-=frente*(.034*t**2+.025*onda)
        P=superficie(u_(d),aire*(1.18+.16*frente+.34*np.sin(9*t+fase)))
        if P.shape[1]==8:
            P=flequillo(P,centro,sup)
        return P
    def capa_corta(nombre,P,ancho,tipo):
        if nombre=="nuca":P=P[:330];ancho=.0026
        if nombre=="frontal":ancho=.00194
        if nombre=="onda":
            ancho=min(ancho,.0055)
            P=P[:int(.87*len(P))]
            P[:,1:-1]=.19*P[:,:-2]+.62*P[:,1:-1]+.19*P[:,2:]
        capa(nombre,P,ancho,tipo)
    def finas(P,material='brillo'):
        hebras(P,'brillo')
    corte(r,centro,raiz,curva,capa_corta,finas,sup,True)
    ondas_coronilla(r,superficie,capa,hebras)
    # La capa exterior rompe la silueta lisa en la frente, las entradas y la nuca.
    from melena import esf
    n=264
    t=np.linspace(0,1,7)[None,:]
    az=r.uniform(-64,64,(n,1))
    fase=.28*az+r.normal(0,.27,(n,1))
    giro=az+(.5-np.sign(az))*(12*t+6*np.sin(6*t+fase)*np.sin(t*np.pi))
    inicio=raiz(az)+r.uniform(6,28,(n,1))
    ang=inicio+t*(raiz(az)+r.uniform(-3,4,(n,1))-inicio)
    vuelo=r.uniform(.008,.016,(n,1))*np.sin(t*np.pi)*(.89+.19*np.sin(fase+t*7))
    P=superficie(esf(giro,ang),vuelo)
    capa('onda',P[:174],.0026,[3,4,5])
    hebras(P[174:])
    az=r.uniform(-178,178,(92,1))
    el=raiz(az)+r.uniform(1,7,(92,1))
    t=np.linspace(0,1,5)[None,:]
    hebras(superficie(esf(az+np.sign(az)*t*6,el-t*r.uniform(4,11,(92,1))),.0015*np.sin(2.9*t)))
    # Transición de la sien a la patilla con hebras finas a longitudes distintas.
    for signo in (-1,1):
        t=np.linspace(0,1,4)[None,:]
        x=signo*r.uniform(.055,.067,(38,1))
        z=r.uniform(.020,.065,(38,1))
        d=u_(np.stack([x,-.019-.14*z,z],2))
        d=np.repeat(d,4,axis=1)
        d[:,:,2]-=r.uniform(.035,.18,(38,1))*t
        d[:,:,0]+=signo*.065*t
        hebras(superficie(u_(d),.003*np.sin(2.6*t)),"ceja")

def peso_barba(a,normal,oz):
    from piel_geo import foliculos
    zona=foliculos(a[:,0],a[:,1],a[:,2]-oz,paso)
    zona*=1+1.55*paso(.03,.015,abs(a[:,0]))*paso(-.072,-.089,a[:,2]-oz)
    fuera=np.sum(normal*(a-[0,-.055,oz]),1)>0
    return np.linalg.norm(normal,axis=1)*zona*fuera

def barba_cerrada(P,N,T,largo,oz,r):
    a=abs(P[:,0])
    z=P[:,2]-oz
    menton=paso(-.078,-.103,z)*paso(.053,.023,a)
    largo*=.83+.18*menton[:,None]
    bigote=paso(-.073,-.063,z)*paso(.037,.022,a)
    largo*=1+.5*bigote[:,None]
    T=u_(T-.19*N+[0,0,-.17]-bigote[:,None]*[0,-.05,.34])
    T=u_(T+N*np.maximum(.36-(T*N).sum(1),0)[:,None])
    B=u_(np.cross(T,N))*r.uniform(.000125,.000205,(len(P),1))
    return np.stack([P-B-N*.00006,P+B-N*.00006,P+T*largo],1)

def flequillo(P,centro,sup):
    """Ondas de la coronilla hacia la frente. Las puntas caen a la derecha."""
    r=np.random.default_rng(160468)
    n,m=P.shape[:2]
    t=np.linspace(0,1,m)[None,:]
    u=r.uniform(-.046,.041,(n,1))
    fase=94*u+r.normal(0,.29,(n,1))
    z0=centro[2]-.012
    fin=np.interp(u,[-.046,-.034,-.020,-.010,0,.01,.02,.034,.041],
                  [.077,.071,.071,.072,.077,.082,.084,.090,.09])
    fin+=r.uniform(-.003,.002,(n,1))-.002*paso(.013,-.024,u)
    x=u+(.009+.007*np.cos(fase))*(1-t)+.011*np.sin(7*t+fase)*np.sin(np.pi*t)+.0045*t**2*np.sin(fase*2)
    z=fin+(1-t)**1.8*(.098-fin)+.004*np.sin(6*t+fase)*np.sin(np.pi*t)
    # La raíz está sobre la bóveda y el tramo final sobre la frente.
    for i in range(n):
        for j in range(m):
            d=u_(np.array([x[i,j],-.016-.070*t[0,j],z[i,j]-.012]))
            raiz=sup.rayo(centro,d)[0]
            if raiz is None:continue
            if j>=m-4:
                frente=sup.rayo([x[i,j],-.34,z0+z[i,j]],[0,1,0])[0]
                if frente is not None:raiz=raiz+(frente-raiz)*min(1,(j-m+5)*.51)
            P[i,j]=raiz
    vuelo=(.009+.005*np.cos(fase+8*t))*np.sin(np.pi*t)**.75+.0016*t
    P+=u_(P-centro)*vuelo[:,:,None]
    return P

def transicion(r,raiz,superficie,hebras,entrada):
    """Nacimiento en dos direcciones, con la caída de pelo_fila y raya descentrada."""
    from melena import esf
    for lado in (-1,1):
        a=lado*r.uniform(.8,84,(118,1))
        t=np.linspace(0,1,6)[None,:]
        e=raiz(a)+entrada(a)-r.uniform(0,3.8,a.shape)
        ang=a+lado*t*r.uniform(4,17,a.shape)
        p=superficie(esf(ang,e+t*r.uniform(4,16,a.shape)),.002*np.sin(np.pi*t))
        hebras(p,'ceja')

def ondas_coronilla(r,superficie,capa,hebras):
    """Ondas paralelas que se abren en espiral desde el remolino posterior."""
    n=680
    t=np.linspace(0,1,7)[None,:]
    x=r.uniform(-.68,.64,(n,1))
    y=r.uniform(-.54,.72,(n,1))
    fase=11*x+6*y
    giro=4.8*t+fase
    lateral=(np.sin(giro)-np.sin(fase))*.074
    u=x+t*(.21*y-.13)+lateral
    v=y+t*(.22*x-.37)+.038*np.sin(5*t)*np.sin(fase)
    d=np.stack([u,v,1-.42*(u*u+v*v)],2)
    vuelo=r.uniform(.008,.015,(n,1))*np.sin(t*2.95)*(.93+.19*np.sin(giro))
    p=superficie(d,vuelo)
    capa('onda',p[:420],.0017,[3,4,5,6])
    hebras(p[420:])
