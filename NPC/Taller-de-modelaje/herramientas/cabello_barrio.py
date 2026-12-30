"""Guías en la superficie HM08. Los ángulos de cada ficha se leen desde el frontal."""
from melena import np,esf,paso,u_,Sup,FC,recorta,subdivide
from uniforme import piezas,pon
from raices import arco

def cejas(x,oz,r,f):
    i,c=recorta(FC[(x[FC,2].min(1)>oz-.04)&(x[FC,2].max(1)<oz+.086)])
    s=Sup(*subdivide(x[i],c,2))
    t=np.linspace(0,1,4)[None,:]
    for signo in [-1,1]:
        a,b=f.ceja_foto[0][0]*.001,f.ceja_foto[-1][0]*.001
        n=268 if f.peinado=="ondas" else 360
        inicio=r.uniform(a,b-.003,(n,1))
        lateral=signo*(inicio+t*r.uniform(.003,.007,(n,1)))
        h,w=arco(f,lateral)
        w+=.00072
        h+=r.normal(0,.00036,(n,1))
        z=oz+h+w*(r.uniform(-1,1,(n,1))*(1-.51*t)+.18*np.sin(t*np.pi))+t*r.normal(.0005,.00081,(n,1))
        puntos=[]
        for u,v in zip(lateral.ravel(),z.ravel()):
            p,normal=s.rayo(np.array([u,-.35,v]),np.array([0.,1.,0.]))[:2]
            puntos.append(p+np.array(normal)*.00031)
        p=np.array(puntos).reshape(n,4,3)
        p[:,:,1]-=.00054*np.sin(t*2.9)
        ancho=(1-.95*t**2)*r.uniform(.000058,.000125,(n,1))
        v=np.stack([p,p],2)
        v[:,:,0,2]-=ancho
        v[:,:,1,2]+=ancho
        j=np.arange(n)[:,None]*8+np.arange(3)*2
        if getattr(f,"segunda",False) and f.barba:
            cana=r.random(n)<.18
            for k,material in [(cana,"cana"),(~cana,"ceja")]:
                base=np.arange(k.sum())[:,None]*8+np.arange(3)*2
                pon("cejas",v[k].reshape(-1,3),np.stack([base,base+1,base+3,base+2],2).reshape(-1,4),material,hueso=5)
            continue
        pon('cejas',v.reshape(-1,3),np.stack([j,j+1,j+3,j+2],2).reshape(-1,4),'ceja',hueso=5)

def rizos(r,centro,raiz,superficie,capa,hebras):
    # Eje hacia fuera, luego hacia la frente. Dos vectores ortogonales describen cada vuelta.
    for n,m,ancho in [(365,15,.0071),(327,16,.0036)]:
        a=r.uniform(-180,180,(n,1))
        piso=np.interp(abs(a),[0,30,57,90,135,180],[32,32,30,25,12,4])
        e=np.degrees(np.arcsin(r.uniform(np.sin(np.radians(piso)),1)))
        e[:n//6]=piso[:n//6]+r.uniform(-1,7,(n//6,1))
        t=np.linspace(0,1,m)[None,:]
        d=esf(a,e)
        p=superficie(d,np.zeros_like(e))
        delante=paso(62,23,abs(a))*paso(66,38,e)
        eje=u_(d+[0,-.34,.16]-delante[...,None]*[0,0,1.26])
        b=u_(np.cross(eje,[0,0,1]))
        c=np.cross(eje,b)
        fase=r.uniform(0,6.28,(n,1))
        giro=fase+t*r.uniform(7.9,10.9,(n,1))*r.choice([-1,1],(n,1))
        radio=r.uniform(.007,.0125,(n,1))*(.50+.50*paso(8,41,e))*paso(0,.29,t)*(1-.26*t)
        largo=r.uniform(.012,.022,(n,1))*(.27+.73*paso(16,54,e)+.28*paso(102,145,abs(a))+.24*delante)
        curva=p+eje*(t*largo)[...,None]+(np.cos(giro)[...,None]*b+np.sin(giro)[...,None]*c)*radio[...,None]
        curva+=d*(.005*np.sin(2.9*t))[...,None]
        curva[:,:,2]-=t**2*(.005+.007*delante)
        curva[:,:,2]-=t**2*delante*(.007*np.exp(-((p[:,:,0]+.021)/.007)**2)+.009*np.exp(-((p[:,:,0]-.035)/.006)**2))
        curva[:,:,2]-=t**1.4*delante*.010*np.exp(-((curva[:,:,0]-.033)/.005)**2)
        if ancho<.004:
            capa('espiral',curva,ancho*r.uniform(.65,1.15,n),[3,4,5,6])
            indices=r.choice(n,258)
            h=curva[indices].copy()
            h+=(b[indices]*r.normal(0,.00087,(258,1,1))+c[indices]*r.normal(0,.002,(258,1,1)))*np.sin(2.2*t)[...,None]
            h+=d[indices]*r.uniform(0,.003,(258,1,1))*t[...,None]
            hebras(h,'brillo')
        else:capa('rizos',curva,ancho*r.uniform(.64,1.2,n),[3,4,5,6])
    # Cerramos los claros con guías cortas pegadas a la curvatura de la nuca.
    n=382
    a=r.uniform(41,180,(n,1))*r.choice([-1,1],(n,1))
    e=r.uniform(32,70,(n,1))-paso(96,148,abs(a))*21
    t=np.linspace(0,1,9)[None,:]
    fase=r.uniform(0,6.28,(n,1))
    u=a+(np.sin(6.5*t+fase)-np.sin(fase))*r.uniform(3,6,(n,1))
    puntos=superficie(esf(u,e-t*8+5*(np.cos(6.5*t+fase)-np.cos(fase))),np.sin(t*2.7)*r.uniform(.004,.013,(n,1)))
    capa('sien',puntos,.0053,[0,1,2,3])
    degradado(r,centro,raiz,superficie)

def degradado(r,centro,raiz,superficie):
    # Pelos inclinados sobre la nuca, cada vez más cortos al acercarse a piel limpia.
    n=3470
    a=r.uniform(51,180,(n,1))*r.choice([-1,1],(n,1))
    e=raiz(a)+r.uniform(0,4,(n,1))
    k=r.random((n,1))
    e+=k*(25-e)
    p=superficie(esf(a,e),np.zeros_like(e))
    q=superficie(esf(a+np.sign(a)*k*1.1,e-.32-.8*k),.00065+.001*k)
    d=u_(np.cross(q-p,p-centro))*(.000065+.00009*k)[...,None]
    v=np.stack([p-d,p+d,q],1).reshape(-1,3)
    pon('degradado',v,np.arange(len(v)).reshape(-1,3),'ceja',hueso=5)

def peinar(x,oz,r,f,centro,raiz,superficie,capa,hebras,barba,sup):
    if getattr(f,"corte_ab",None):
        from pelo_ab import peina
        peina(r,f,centro,raiz,superficie,capa,hebras)
    elif getattr(f,"segunda",False):
        import ondas_nispero
        (ondas_nispero.plata if f.barba else ondas_nispero.alto)(r,raiz,superficie,hebras,centro)
    elif getattr(f,"maduro",0):
        from pelo_nispero import canoso
        canoso(r,raiz,superficie,capa,hebras)
    elif getattr(f,"patio",False):
        from pelo_nispero import recogido
        recogido(r,raiz,superficie,capa,hebras,centro)
    elif f.peinado=="afro":
        from rizos_barrio import afro
        afro(r,raiz,superficie,capa,hebras,centro)
    elif f.peinado=="platino":
        from rizos_barrio import platino
        platino(r,superficie,capa,hebras)
        degradado(r,centro,raiz,superficie)
    elif getattr(f,"espiral",False):
        rizos(r,centro,raiz,superficie,capa,hebras)
    elif f.peinado=='ondas':
        ondas(x,oz,r,centro,raiz,superficie,capa)
        raya(r,superficie,capa,hebras)
    else:
        otros_cortes(r,f,centro,raiz,superficie,capa,hebras,sup)
    n=290
    a=r.uniform(-64,64,(n,1)) if getattr(f,"espiral",False) else r.uniform(-177,177,(n,1))
    e=raiz(a)-r.uniform(0,3,(n,1))
    t=np.linspace(0,1,4)[None,:]
    p=superficie(esf(a+np.sign(a)*t*5,e+t*r.uniform(2,7,(n,1))),.0015*np.sin(t*2.9))
    hebras(p,'ceja')
    cejas(x,oz,r,f)
    if f.barba:barba(x,oz,r)
    total=sum(len(a)-2 for z in piezas for a in z['f'])
    print('triángulos de pelo',total)
    assert total<=(80000 if f.peinado=='ondas' else 60000)
    return piezas

def pesos_melena(v,oz):
    """La raíz sigue la cabeza. Cuello y columna reciben las puntas al apoyar en la espalda."""
    d=oz-v[:,2]
    w=np.zeros((len(v),54))
    w[:,5]=1-paso(.036,.170,d)
    w[:,4]=(1-w[:,5])*(1-paso(.072,.178,d))*.61
    w[:,3]=1-w[:,4]-w[:,5]
    return w

def ondas(x,oz,r,centro,raiz,superficie,capa):
    # La altura se mide desde las pupilas. Envolvente posterior real, incluidos los trapecios.
    alturas=np.arange(-.50,-.075,.005)
    espalda=x[(abs(x[:,0])<.141)&(x[:,2]<oz-.04)]
    dorso=np.array([espalda[abs(espalda[:,2]-oz-h)<.021,1].max(initial=.01) for h in alturas])
    dorso=np.convolve(np.pad(dorso,4,mode='edge'),np.ones(9)/9,'valid')
    for n,m,ancho,aire,tipo in [(244,43,.0066,.006,[0,1,2]),(355,42,.0037,.011,[2,3,4]),(275,41,.00073,.015,[1,2,3])]:
        # Abanico desde la raya hasta la nuca, crece a ambos lados con desfase.
        signo=r.choice([-1,1],(n,1))
        origen=r.uniform(0,1,(n,1))
        fondo=paso(.03,.96,origen)
        t=np.linspace(0,1,12)[None,:]
        angulo=35+origen*113
        lado=signo*r.uniform(.001,.016,(n,1))+np.sin(angulo*1.1)*.006
        # Pequeña variación de dirección entre mechones contiguos.
        variacion=r.normal(0,.22,(n,1))
        d0=esf(lado*18,angulo)
        d0[:,:,0]=lado
        sien=r.random((n,1))<.19
        a=signo*r.uniform(2,70,(n,1))
        d0=np.where(sien[...,None],esf(a,raiz(a)+r.uniform(0,5,(n,1))),d0)
        fondo=np.where(sien,abs(a)*.003,fondo)
        fase=1.35*np.sin(fondo*15)+signo*.75+variacion+r.normal(0,.16,(n,1))
        d0=np.where(((origen>.85)&(~sien))[...,None],esf(signo*177,angulo-90),d0)
        # Una parte de los mechones de las sienes cae por delante de las orejas.
        frontal=(origen<.167)&(~sien)
        d1=esf(signo*(113+64*fondo),r.uniform(-11,-1,(n,1)))
        d2=esf(signo*(65+105*fondo),np.where(sien,22+origen*55,44+fondo*5))
        d1=np.where(frontal[...,None],esf(signo*57,-13+3*np.sin(fase)),d1)
        d2=np.where(frontal[...,None],esf(signo*52,35+0*signo),d2)
        guia=d0
        guia=guia*((1-t)**2)[...,None]+d2*(2*t*(1-t))[...,None]+d1*(t*t)[...,None]
        guia[:,:,0]+=signo*.066*np.sin(7*t+fase)*np.sin(np.pi*t)
        alzado=aire*r.uniform(.65,1.35,(n,1))*(1+.19*np.sin(10*t+fase))
        cabeza=superficie(guia,alzado*paso(0,.51,t)+.002*paso(0,.14,t))
        # Ondas en grupos con amplitud creciente. Las puntas exteriores acaban antes.
        s=np.linspace(0,1,m-11)[None,1:]
        fin=.411-.048*(1-fondo)**2-.032*np.sin(fase)**2-r.uniform(0,.052,(n,1))
        fin=np.where(frontal,.203+r.uniform(0,.026,(n,1)),fin+.038)
        z0=cabeza[:,-1:,2]-oz
        z=z0-(fin+z0)*s
        a=fase+s*(19+1.6*np.sin(fase*.37))+s*s*3
        onda=(.007+.003*s)*np.sin(a)
        lateral=signo*(.126*(1-fondo)**.97+r.normal(0,.009,(n,1)))*(1-.08*s)
        # Cubrir el centro del dorso sin formar una raya larga vertical.
        lateral+=r.normal(0,.009,(n,1))*paso(.72,.97,fondo)
        lateral=np.where(frontal,signo*(.106+.011*np.cos(fase)),lateral)
        xx=cabeza[:,-1:,0]+(lateral+onda-cabeza[:,-1:,0])*paso(-.034,.456,s)
        yy=np.interp(z,alturas,dorso)+.012+aire*1.11+.010*np.cos(a*.88)
        yy+=.004*fondo-.022*(1-fondo)**3
        yy=cabeza[:,-1:,1]+(yy-cabeza[:,-1:,1])*paso(-.003,.39,s)
        yy=np.maximum(yy,np.interp(z,alturas,dorso)+.018*paso(-.088,-.165,z)-.13*paso(-.168,-.064,z))
        # El dorso ya incluye el relieve del omóplato. Apoyar la capa interior sin invadir el ribete.
        yy+=.002*paso(-.10,-.18,z)
        frontal_y=np.interp(-z,[.02,.094,.145,.20,.29,.40],[-.099,-.081,-.079,-.096,-.181,-.191])
        yy=np.where(frontal,cabeza[:,-1:,1]+(frontal_y-aire+.003*np.cos(a)-cabeza[:,-1:,1])*paso(0,.31,s),yy)
        p=np.concatenate([cabeza,np.stack([xx,yy,z+oz],2)],1)
        p[:,1:-1]=.64*p[:,1:-1]+.18*(p[:,:-2]+p[:,2:])
        capa('ondas',p,ancho*r.uniform(.74,1.09,n),tipo)
        pieza=piezas[-1]

        pieza['w']=pesos_melena(pieza['v'],oz)
        pieza['ref']='pelo'
        # Intensidad lineal sobre el atlas miel. La aclaración comienza a alturas diferentes.
        inicio=r.uniform(-.049,.008,(n,1))
        mezcla=paso(inicio,inicio+r.uniform(.222,.295,(n,1)),oz-p[:,:,2])
        luz=r.uniform(.77,1.14,(n,1))
        tono=.022+mezcla*luz
        pieza['col']=np.repeat((tono[...,None]*[1,1.07,1.08]+[.001,.002,.006]).reshape(-1,3),2,0)

def otros_cortes(r,f,centro,raiz,superficie,capa,hebras,sup):
    """Conservar el recorrido de cada corte y separar los haces hacia las puntas."""
    def capas(nombre,p,ancho,tipo,*args,**opciones):
        n,m=p.shape[:2]
        t=np.linspace(0,1,m)[None,:]
        fase=r.uniform(0,6.28,(n,1))
        lado=u_(np.cross(np.gradient(p,axis=1),p-centro))
        p=p+lado*(.0017*np.sin(t*7+fase)*t)[...,None]
        p[:,:,2]-=t**2*r.uniform(.001,.004,(n,1))
        orden=r.random(n)
        medidas=np.broadcast_to(ancho,(n,))*np.where(orden<.56,1,np.where(orden<.85,.56,.22))
        medidas[orden>=.85]=r.uniform(.00032,.00078,(orden>=.85).sum())
        capa(nombre,p,medidas,tipo,*args,**opciones)
    if getattr(f,'fila_uip',False):
        from pelo_fila import peina_fila
        peina_fila(r,f,centro,raiz,superficie,capas,hebras)
    elif getattr(f,'corte_uip',False):
        from cabello_uip import corte
        if f.oficio=='GEO':from cabello_geo import ondas as corte
        corte(r,centro,raiz,superficie,capas,hebras,sup,f.barba)
    elif f.peinado=='pulido':
        from cabello_geo import recogido
        recogido(r,centro,raiz,superficie,capas,hebras)
    elif getattr(f,'civil',False):
        from cabello_civil import peinar
        peinar(r,centro,raiz,superficie,capas,hebras,f)
    else:
        raise ValueError('Faltan las guías del corte')

def raya(r,superficie,capa,hebras):
    """Mechas cortas que se abren junto a la raya y rompen el borde de las sienes."""
    t=np.linspace(0,1,7)[None,:]
    n=121
    lado=r.choice([-1,1],(n,1))
    e=r.uniform(35,108,(n,1))
    d=esf(lado*(.6+t*44),e-8*t*t)
    d[:,:,0]=lado*(.008+t*.62)+.006*np.sin(e*1.1)
    p=superficie(d,r.uniform(.003,.007,(n,1))*paso(0,.44,t)*(1-.16*t))
    capa('raya',p,.0029,[3,4,5])
    piezas[-1]['col']*=.047
    n=80
    t=np.linspace(0,1,6)[None,:]
    a=r.uniform(31,68,(n,1))*r.choice([-1,1],(n,1))
    h=np.interp(abs(a),[31,36,49,60,68],[34,33,25,16,7])+r.uniform(-1,4,(n,1))
    p=superficie(esf(a+np.sign(a)*t*23,h+4*np.sin(t*3)-6*t),.005*np.sin(t*2.7))
    hebras(p,'ceja')
