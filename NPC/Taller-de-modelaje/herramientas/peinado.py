"""Guías en la superficie HM08 y capas del atlas de mechones de la muestra."""
from melena import *
from fichero import ficha
from uniforme import piezas,pon
def peina(x,oz):
    if ficha.peinado=="mandibula":return peina_vecinos(x,oz)
    r=np.random.default_rng(312)
    centro=np.array([0,ficha.craneo,oz+.012])
    S=Sup(x,[f for f in fs if W[f,5].sum()>1.1])
    def superficie(d,aire):
        d=u_(d)
        puntos=[]
        for a in d.reshape(-1,3):
            h=S.rayo(centro,a)[0]
            puntos.append(h if h is not None else centro+.084*a)
        v=np.reshape(puntos,d.shape)
        # Evitar que una guía sobre la sien salte al borde exterior del pabellón.
        oreja=paso(-.086,-.063,v[...,1])*paso(-.005,-.026,v[...,1])*paso(.044,.018,v[...,2]-oz)
        v[...,0]-=np.sign(v[...,0])*oreja*np.maximum(abs(v[...,0])-(.070 if ficha.barba else .069),0)
        return v+d*aire[...,None]
    def capa(nombre,P,ancho,tipo,origen=centro):
        n=len(P)
        if ficha.peinado in ("plata","ondulado") and nombre=="nacimiento":ancho=.0012
        if ficha.peinado=='pulido' and nombre=='nacimiento':ancho=.001
        punta=.10 if ficha.peinado=='rizado' else .48
        if getattr(ficha,"civil",False):
            punta=.075
            if nombre=="nacimiento":ancho=.0012
        if getattr(ficha,'recoger',None):
            punta=.075
            if nombre=='sien':ancho=.004
        if ficha.peinado=="degradado" and not hasattr(ficha,"ceja_foto"):
            from cabello_civil import recorte
            P,ancho=recorte(nombre,P,centro,ancho)
        if getattr(ficha,"patio",False) and nombre=="espiral":punta=.33
        if ficha.peinado=="afro" and nombre=="bucle":punta=.31 if P.shape[1]==9 else .72
        V,F,T,N=tiras(P,lambda p:origen,np.broadcast_to(ancho,(n,)),r,r.choice(tipo,n),[0,0,0],.19,1,1,punta)
        # Dos bordes por guía, curvatura en la normal. Reservar triángulos para hebras libres.
        m=P.shape[1];i=2*(np.arange(n)[:,None]*m+np.arange(m-1))
        caras=np.stack([i,i+1,i+3,i+2],2).reshape(-1,4)
        indices=np.arange(len(V)).reshape(-1,3)[:,[0,2]].ravel()
        uv=np.empty((len(V),2));uv[np.ravel(F)]=T
        normal=np.empty_like(V);normal[np.ravel(F)]=N
        tono=r.uniform(.55,1.11,(n,1,1))*[.86,1.0,1.26]
        if ficha.peinado in ('recogido','coleta','rizado'):tono*=[1.29,1.26,1.24]
        if ficha.peinado=='plata':tono*=[1.32,1.08,.82]
        if hasattr(ficha,'canas_barba') and ficha.peinado!='degradado':
            # Canicie localizada por raíz, conservando el castaño de la copa.
            sien=paso(.046,.070,abs(P[:,0,0]))*paso(.047,.014,P[:,0,2]-oz)
            gris=(np.arange(n)*.618034%1)<(.06+.55*sien)
            if getattr(ficha,'corte_uip',False):
                from cabello_uip import gris_local
                gris=gris_local(gris,P,ancho)
            if getattr(ficha,"oficio","")=="GEO":gris[:]=False
            tono[gris]*=[2.6,3.2,3.8]
        color=tiras.color[indices]*np.repeat(tono,2*m,axis=1).reshape(-1,3)
        pon(nombre,V[indices],caras,'mechon',uv[indices][caras.ravel()],hueso=5,nor=normal[indices][caras.ravel()],col=color)
    def hebras(P,material="brillo"):
        if ficha.peinado=="degradado" and not hasattr(ficha,"ceja_foto"):
            from cabello_civil import recorte
            P,_=recorte("hebras",P,centro,1)
        T=u_(np.gradient(P,axis=1));N=u_(P-centro);B=u_(np.cross(T,N))
        n,m=P.shape[:2];t=np.linspace(0,1,m)[None,:,None]
        a=r.uniform(.00030 if hasattr(ficha,"tamano_mano") else .00016,.00048 if hasattr(ficha,"tamano_mano") else .00033,(n,1,1))*(1-.96*t**2)*(.09+.91*paso(0,.29,t))
        if ficha.peinado in ("plata","degradado"):a*=.74
        v=np.stack([P-B*a*.5,P+B*a*.5],2).reshape(-1,3)
        i=2*(np.arange(n)[:,None]*m+np.arange(m-1))
        f=np.stack([i,i+1,i+3,i+2],2).reshape(-1,4)
        pon("hebras",v,f,material,hueso=5)
    def raiz(az):
        return np.interp(abs(az),[0,20,36,49,60,67,76,88,102,115,130,155,180],ficha.linea)+1.2*np.sin(az*.22)+r.normal(0,1.3,az.shape)
    if hasattr(ficha,"ceja_foto"):
        from cabello_barrio import peinar
        return peinar(x,oz,r,ficha,centro,raiz,superficie,capa,hebras,barba,S)
    if ficha.peinado=='recogido':
        # Los mechones de la sien rodean la oreja. Los centrales se abren a ambos lados de la raya.
        for nombre,n,m,aire,ancho,tipo in [('base',220,14,.004,.017,[0,1,2]),('capa',145,16,.007,.010,[2,3,4]),('finos',88,13,.011,.006,[5,6,7])]:
            az=np.linspace(-179,179,n)[:,None]+r.normal(0,1,(n,1))
            el=raiz(az)
            t=np.linspace(0,1,m)[None,:]
            lado=np.where(az<-15,-1,1)
            a=abs(az)
            ini=esf(az,el)
            fin=esf(lado*179,-25+r.normal(0,2,(n,1)))
            medio=esf(lado*92,np.interp(a,[0,35,60,85,110,140,180],[88,56,29,18,-6,-29,-29])+r.normal(0,4,(n,1)))
            medio[:,:,0]=np.where(a<36,np.sin(np.radians(az*1.02))+r.normal(0,.068,(n,1)),medio[:,:,0])
            T=t[...,None]
            d=(1-T)**2*ini+2*T*(1-T)*medio+T**2*fin
            altura=(aire+r.uniform(-.002,.002,(n,1)))*paso(0,.14,t)+.0015*np.sin(t*11+az)*np.sin(pi*t)
            P=superficie(d,altura)
            capa(nombre,P,ancho,tipo)
        n=116;t=np.linspace(0,1,13)[None,:]
        az=r.uniform(-21,-7,(n,1));el=raiz(az)+r.uniform(0,25,(n,1))
        a=az+(r.uniform(72,113,(n,1))-az)*t
        e=el*(1-t)+r.uniform(2,14,(n,1))*t-r.uniform(8,18,(n,1))*np.sin(t*pi)+1.4*np.sin(10*t+az)*np.sin(pi*t)
        capa('flequillo',superficie(esf(a,e),r.uniform(.007,.023,(n,1))*paso(0,.22,t)),r.uniform(.002,.009,n),[2,3,4,5,6])
        # El recogido parte de la nuca y gira sobre sí mismo en dos vueltas desiguales.
        n=72;t=np.linspace(0,1,21)[None,:];fase=r.uniform(0,2*pi,(n,1))
        raiz_nuca=superficie(esf(r.uniform(164,196,n),r.uniform(-32,-12,n)),np.zeros(n))
        # El núcleo cierra en la nuca. Tres grupos de vueltas pasan por encima.
        eje=np.array([0,.034,oz-.053])
        an=fase+t*5.1
        radio=r.uniform(.020,.036,(n,1))*np.sin(pi*t)**.62
        P=eje+np.stack([radio*np.cos(an),-.031*np.cos(t*pi)+.003*np.sin(an*2),radio*np.sin(an)],2)
        # Rodear el núcleo con una espiral irregular, con puntas escondidas hacia abajo.
        an=fase[:28]*.32+t*8.6
        radio=.035*r.uniform(.85,1.14,(28,1))*np.sin(pi*t)**.54
        profundidad=-.036*np.cos(t*pi)+.003*np.cos(an)
        P[:28]=eje+np.stack([radio*np.cos(an),profundidad,radio*np.sin(an)+.005*np.sin(2*an)],2)
        P[28:42,1:,2]+=.009*np.sin(2*pi*t[:,1:])
        P[:,0]=raiz_nuca
        capa('moño',P,.013,[0,1,2,3],eje)
        hebras(P+(P-eje)*.13*np.sin(pi*t[...,None]))
        # La raya no está centrada. Las guías salen de la bóveda y giran hacia la nuca.
        n=362;t=np.linspace(0,1,12)[None,:];T=t[...,None]
        lado=r.choice([-1,1],(n,1))
        inicio=r.uniform(41,104,(n,1))*pi/180
        d0=u_(np.stack([r.normal(-.19,.042,(n,1)),-np.cos(inicio),np.sin(inicio)],2))
        d1=esf(lado*r.uniform(73,119,(n,1)),r.uniform(21,62,(n,1)))
        d2=esf(lado*r.uniform(141,179,(n,1)),r.uniform(-22,12,(n,1)))
        d=d0*(1-T)**2+2*d1*T*(1-T)+d2*T**2
        aire=paso(0,.17,t)*r.uniform(.012,.017,(n,1))*(1-.63*t*t)+.0016*np.sin(pi*t)*np.sin(10*t+inicio*5)
        P=superficie(d,aire)
        capa("partido",P[:230],.0032,[4,5,6,7])
        hebras(P[230:])
    else:
        if getattr(ficha,"civil",False):
            from cabello_civil import peinar
            peinar(r,centro,raiz,superficie,capa,hebras,ficha)
        elif getattr(ficha,'corte_uip',False):
            from cabello_uip import corte
            if getattr(ficha,"oficio","")=="GEO":from cabello_geo import ondas as corte
            corte(r,centro,raiz,superficie,capa,hebras,S,ficha.barba)
        elif ficha.peinado=="ondulado":
            from rizos import ondulado
            ondulado(r,centro,raiz,superficie,capa,hebras,S)
        elif ficha.peinado=="rizado":
            from rizos import rizado
            rizado(r,centro,raiz,superficie,capa,hebras)
        elif ficha.peinado=="plata":
            from campana import plata
            plata(r,centro,raiz,superficie,capa,hebras,S)
        elif ficha.peinado=="pulido":
            from campana import pulido
            if getattr(ficha,"oficio","")=="GEO":from cabello_geo import recogido as pulido
            pulido(r,centro,raiz,superficie,capa,hebras)
        elif ficha.peinado=="coleta":
            from coleta import baja
            baja(r,centro,raiz,superficie,capa,hebras)
        else:
            corto(r,centro,raiz,superficie,capa,Sup(x,fs))
    if ficha.peinado=="recogido":
        n=101;t=np.linspace(0,1,16)[None,:]
        az=r.uniform(-25,22,(n,1));el=raiz(az)+r.uniform(0,29,(n,1))
        a=(el+(202-el)*t)*pi/180
        d=np.stack([np.sin(az*pi/180)*(1-t)+.07*np.sin(6*t+az),-np.cos(a),np.sin(a)],2)
        capa("raya",superficie(d,paso(0,.15,t)*r.uniform(.005,.012,(n,1))),.014,[2,3,4])
        n=130;t=np.linspace(0,1,8)[None,:];az=r.uniform(-175,175,(n,1));el=raiz(az)
        d=esf(az+t*np.sign(az)*r.uniform(9,43,(n,1)),el+t*r.uniform(4,26,(n,1)))
        P=superficie(d,r.uniform(.008,.022,(n,1))*np.sin(t*2.7))
        capa("sueltos",P,.0015,[5,6,7])
    if ficha.peinado=="recogido":
        n=220;t=np.linspace(0,1,12)[None,:];az=r.uniform(-28,-7,(n,1));el=raiz(az)+r.uniform(0,17,(n,1))
        a=az+(r.uniform(57,114,(n,1))-az)*t
        e=el*(1-t)+r.uniform(4,21,(n,1))*t-r.uniform(8,18,(n,1))*np.sin(t*pi)+1.4*np.sin(10*t+az)*np.sin(pi*t)
        hebras(superficie(esf(a,e),r.uniform(.012,.028,(n,1))*paso(0,.27,t)))
        n=210;t=np.linspace(0,1,9)[None,:];az=r.uniform(-179,179,(n,1));el=raiz(az)-r.uniform(0,5,(n,1))
        hebras(superficie(esf(az+np.sign(az)*t*r.uniform(9,45,(n,1)),el+t*r.uniform(3,27,(n,1))),r.uniform(.006,.019,(n,1))*np.sin(t*2.7)))
        # Pelillos finos curvados alrededor de la oreja y mechones que escapan del recogido.
        n=206;t=np.linspace(0,1,10)[None,:];az=r.choice([-1,1],(n,1))*r.uniform(50,144,(n,1))
        el=raiz(az)+r.uniform(0,13,(n,1))
        a=az+np.sign(az)*(r.uniform(10,48,(n,1))*t+5*np.sin(8*t+az)*t)
        e=el-r.uniform(6,30,(n,1))*t+4*np.sin(t*7+az)*t
        P=superficie(esf(a,e),r.uniform(.009,.021,(n,1))*np.sin(t*2.4))
        P[:,1:-1]=.25*P[:,:-2]+.5*P[:,1:-1]+.25*P[:,2:]
        hebras(P)
        # Mechas sueltas sobre la sien. Salen de la raíz, se separan y caen por gravedad.
        n=182;t=np.linspace(0,1,11)[None,:]
        az=r.choice([-1,1],(n,1))*r.uniform(50,76,(n,1));el=raiz(az)+r.uniform(5,15,(n,1))
        P=superficie(esf(az,el),np.zeros_like(az))
        onda=(np.sin(7*t+az)-np.sin(az))*.003
        dx=np.sign(az)*(r.uniform(.012,.024,(n,1))*np.sin(t*2.45)+onda)
        dy=r.uniform(-.012,.013,(n,1))*t+onda
        dz=-t*r.uniform(.054,.109,(n,1))
        hebras(P+np.stack([dx,dy,dz],2),"ceja")
        n=143;t=np.linspace(0,1,5)[None,:]
        az=r.choice([-1,1],(n,1))*r.uniform(66,110,(n,1))
        el=raiz(az)+r.uniform(6,18,(n,1))
        capa("sienes finas",superficie(esf(az+np.sign(az)*t*16,el-t*12),.009*np.sin(2.5*t)+0*az),.003,[3,4,5])
    if ficha.peinado=="corto":
        # Pelos que interrumpen la línea frontal y siguen el barrido de los rizos.
        n=76;t=np.linspace(0,1,7)[None,:]
        az=r.uniform(-42,26,(n,1));el=raiz(az)+r.uniform(0,9,(n,1))
        a=az+t*r.uniform(4,21,(n,1))+3*np.sin(6*t+az)*t
        e=el-r.uniform(8,18,(n,1))*t+2*np.sin(t*7)
        hebras(superficie(esf(a,e),r.uniform(.009,.021,(n,1))*np.sin(t*2.7)),"ceja")
    # Patillas con raíces en la sien, con menos densidad a la altura del trago.
    for n,ancho in [(220 if ficha.barba else 430,.0016),(180 if ficha.barba else 460,0)]:
        if ficha.peinado=="degradado":continue
        t=np.linspace(0,1,4)[None,:]
        az=r.choice([-1,1],(n,1))*r.uniform(63,103,(n,1))
        el=raiz(az)+r.uniform(-3,12,(n,1))
        a=az+np.sign(az)*t*r.uniform(1,10,(n,1))
        e=el-t*r.uniform(7,22,(n,1))*np.exp(-((abs(az)-76)/17)**2)
        P=superficie(esf(a,e),r.uniform(.001,.005,(n,1))*np.sin(t*2.7))
        if ancho:capa('patillas',P,ancho,[3,4,5])
        else:hebras(P,'cana' if ficha.peinado=='plata' else 'ceja')
    n=175;t=np.linspace(0,1,5)[None,:]
    az=r.uniform(-179,179,(n,1));el=raiz(az)-1
    if getattr(ficha,"oficio","")=="GEO" and not ficha.barba:
        from piel_geo import entrada
        el+=entrada(az)
    P=superficie(esf(az+np.sign(az)*t*9,el+t*r.uniform(8,19,(n,1))),.004*np.sin(pi*t*.8)+np.zeros_like(el))
    if ficha.peinado=="degradado":P=centro+(P-centro)*(1-.038*paso(55,81,abs(az))*t)[...,None]
    capa('nacimiento',P,.005,[4,5,6,7])
    if getattr(ficha,"militar",False) or getattr(ficha,"civil",False):
        C=cejas(x,r,oz+ficha.ceja_z,getattr(ficha,'pelos_ceja',215 if ficha.barba else 265),ficha.barba)[:,::2]
        V,F,T=cinta(C,lambda p:p+[0,.1,0],ficha.ancho_ceja,.00009,r)
    else:
        C=cejas(x,r,oz+ficha.ceja_z,155 if ficha.peinado=="rizado" else 100,ficha.barba or ficha.peinado=="rizado")[:,::2]
        V,F,T=cinta(C,lambda p:p+[0,.1,0],.00027 if ficha.peinado=="rizado" else .00035 if ficha.barba else .00032,.0001,r)
    pon('cejas',V,F,'ceja',T,hueso=5)
    if ficha.barba:barba(x,oz,r)
    total=sum(len(a)-2 for z in piezas for a in z['f'])
    print('triángulos de pelo',total)
    assert total<=60000
    return piezas

def corto(r,centro,raiz,superficie,capa,S):
    """Ondas cortas. El remolino dirige la caída hacia frente, sienes y nuca."""
    for nombre,n,m,ancho in [('base',855,6,.010),("ondas",702,8,.003),('punta',700,7,.0011),('remolino',234,6,.008)]:
        az=r.uniform(-180,180,(n,1))
        lim=raiz(az)
        el=np.degrees(np.arcsin(r.uniform(np.sin(lim*pi/180),1)))
        if nombre=='base':el[:190]=lim[:190]+r.uniform(0,6,(190,1))
        t=np.linspace(0,1,m)[None,:]
        alto=paso(0,60,el)
        sien=np.exp(-((abs(az)-67)/18)**2-((el-14)/20)**2)
        d=esf(az,el);remolino=u_(np.array([.14,.42,1.]))
        tangente=u_(d*(d@remolino)[...,None]-remolino+.58*np.cross(remolino,d))
        if nombre=="remolino":
            tangente=u_(np.cross(remolino,r.normal(size=d.shape)))
            d=u_(remolino-r.uniform(.06,.45,(n,1,1))*tangente)
            tangente=u_(tangente+.82*np.cross(remolino,tangente))
        largo=r.uniform(.31,.53,(n,1))*(1+.47*alto)
        fase=az*.09+el*.15
        giro=.061*(np.sin(7*t+fase)-np.sin(fase))*alto
        largo=largo*(1-.38*alto)
        v=u_(d+(largo*t)[...,None]*tangente+giro[...,None]*np.cross(d,tangente))
        a=np.degrees(np.arctan2(v[...,0],-v[...,1]))
        e0=np.degrees(np.arcsin(v[...,2]))
        e=np.maximum(e0,np.interp(abs(a),[0,20,36,49,60,67,76,88,102,115,130,155,180],ficha.linea)-r.uniform(0,4,(n,1))*t-1)
        e[:,0]=e0[:,0]
        e=e+np.maximum(0,e-e0)*.24*t+np.sin(5*t)*r.uniform(-2,2,(n,1))
        h=(.003+.004*alto)*r.uniform(.7,1.17,(n,1))*np.sin(t*2.52)
        if nombre!='base':h+=r.uniform(.002,.006,(n,1))*np.sin(t*2.2)
        if nombre=="remolino":h*=.81
        elif nombre!='base':
            h+=alto*(.004+.003*np.sin(t*8+fase))*np.sin(t*2.15)
            e+=paso(45,28,abs(a))*paso(57,36,el)*t**2*r.uniform(4,14,(n,1))
        nuca=paso(110,140,abs(a))*paso(-18,-40,e)
        h*=1-.91*nuca
        P=superficie(esf(a,e),h)
        P[:,1:-1]=.23*P[:,:-2]+.54*P[:,1:-1]+.23*P[:,2:]
        T=u_(np.gradient(P,axis=1));N=u_(P-centro);B=u_(np.cross(T,N))
        ancho_=ancho*r.uniform(.68,1.24,(n,1))*(1-.96*t**2)*(.09+.91*paso(0,.29,t))
        V=np.stack([P-B*ancho_[...,None]/2,P+B*ancho_[...,None]/2],2).reshape(-1,3)
        i=2*(np.arange(n)[:,None]*m+np.arange(m-1))
        F=np.stack([i,i+1,i+3,i+2],2).reshape(-1,4)
        tono=r.uniform(.69,1.16,(n,1))
        if nombre=="punta":tono*=1+sien*r.uniform(0,2.4,(n,1))
        cana=(r.random((n,1))<.035+.58*sien)&(nombre=='punta')
        color=tono*(1+cana*[1.8,2.8,3.8])
        k=r.integers(2 if nombre=='base' else 3,5 if nombre=='base' else 8,(n,1,1))
        uv=np.empty((n,m,2,2))
        uv[:,:,:,0]=(k+[.03,.97])/8;uv[:,:,:,1]=(1-t[...,None])*.985
        no=np.repeat(N.reshape(-1,3),2,axis=0)
        pon(nombre,V,F,"mechon",uv.reshape(-1,2)[F.ravel()],hueso=5,nor=no[F.ravel()],col=np.repeat(color,2*m,axis=0))

    # Canas finas que nacen en las sienes y se tumban hacia las patillas.
    # La capa exterior avanza hacia la frente. Cada rizo gira alrededor de su propia guía.
    n=236;t=np.linspace(0,1,11)[None,:]
    az=r.uniform(-53,46,(n,1));el=raiz(az)+r.uniform(0,38,(n,1))
    fase=az*.18+el*.12+r.normal(0,.35,(n,1))
    giro=t*r.uniform(4.7,6.6,(n,1))+fase
    a=az+t*r.uniform(6,19,(n,1))+5*(np.sin(giro)-np.sin(fase))
    e=el-t*r.uniform(9,22,(n,1))
    e=np.maximum(e,raiz(a[:,0:1])-r.uniform(1,10,(n,1))*t)
    h=paso(0,.42,t)*(.012+.006*np.cos(giro))+.003*np.sin(pi*t)
    P=superficie(esf(a,e),h)
    # Longitud de arco de 30 a 50 mm.
    longitud=np.linalg.norm(np.diff(P,axis=1),axis=2).sum(1)
    P=P[:,:1]+(P-P[:,:1])*(np.clip(longitud,.03,.05)/longitud)[:,None,None]
    capa('rizos',P,r.uniform(.0010,.0036,n),[3,4,5,6])
    # Nuca. Las guías altas pisan el degradado de pelo corto sobre la piel.
    # En la nuca proyectar directamente contra la piel en vez de lanzar rayos desde el cráneo.
    n=486;t=np.linspace(0,1,4)[None,:]
    lat=r.uniform(-.050,.050,(n,1))
    z=-.039-.036*r.random((n,1))**1.5+.009*(lat/.05)**2
    altura=paso(-.078,-.044,z)
    P=np.empty((n,4,3))
    P[:,:,0]=lat+t*r.normal(0,.002,(n,1))
    P[:,:,2]=centro[2]-.012+z-t*(.002+.010*altura)
    P[:,:,1]=.12
    for punto in P.reshape(-1,3):
        q=S.rayo(punto,[0,-1,0])[0]
        if q is not None:punto[1]=q[1]
        else:punto[1]=-.045
    P[...,1]+=.0004+(.001+.0025*altura)*np.sin(t*2.35)
    capa('degradado',P,.00028+.0022*altura[:,0],[4,5,6,7])
    n=180;t=np.linspace(0,1,5)[None,:]
    az=r.choice([-1,1],(n,1))*r.uniform(76,119,(n,1))
    el=raiz(az)+r.uniform(8,19,(n,1))
    d=esf(az+np.sign(az)*t*11,el-t*r.uniform(9,18,(n,1)))
    capa("sienes cortas",superficie(d,.011*np.sin(2.4*t)+0*az),.004,[3,4,5])
    n=286;t=np.linspace(0,1,5)[None,:]
    az=r.choice([-1,1],(n,1))*r.uniform(49,83,(n,1));el=raiz(az)+r.uniform(0,35,(n,1))
    a=az+np.sign(az)*r.uniform(6,23,(n,1))*t
    e=el-r.uniform(5,19,(n,1))*t
    P=superficie(esf(a,e),r.uniform(.007,.023,(n,1))*np.sin(t*2.35))
    T=u_(np.gradient(P,axis=1));B=u_(np.cross(T,P-centro))*r.uniform(.00006,.000105,(n,1,1))*(1-.93*t[...,None]**2)
    v=np.stack([P-B,P+B],2).reshape(-1,3)
    i=2*(np.arange(n)[:,None]*5+np.arange(4));f=np.stack([i,i+1,i+3,i+2],2).reshape(-1,4)
    pon("sienes",v,f,"cana",hueso=5)

def barba(x,oz,r):
    from vello import densidad
    # Conservar folículos, longitud, inclinación y color al cambiar el soporte mandibular.
    nueva=x
    if hasattr(ficha,'soporte_barba'):
        from fichero import SAL
        from cuerpo import OJOS
        x=np.load(SAL+ficha.soporte_barba).copy();x[:,2]+=oz-x[OJOS['l'],2].mean()
    # Se muestrea la superficie subdividida que se verá en el render.
    i,f=recorta(FC[(x[FC,2].min(1)>oz-.17)&(x[FC,2].max(1)<oz+.02)])
    caras=f
    v,f=subdivide(x[i],caras,2)
    a,b,c=v[tris(f)].transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    peso=np.linalg.norm(normal,axis=1)*densidad(a[:,0],a[:,1],a[:,2]-oz)*(np.sum(normal*(a-[0,-.055,oz]),1)>0)
    if ficha.peinado=="plata":
        # El borde del bigote empieza por debajo de las aletas, sin folículos en la nariz.
        ax,ay,az=abs(a[:,0]),a[:,1],a[:,2]-oz
        peso*=1-paso(.023,.013,ax)*paso(-.064,-.056,az)
        peso*=1-.69*paso(-.074,-.028,az)*paso(.035,.059,ax)
        peso*=1+1.6*paso(-.084,-.105,az)*paso(.045,.018,ax)
        peso+=np.linalg.norm(normal,axis=1)*paso(.035,.013,ax)*paso(-.057,-.062,az)*paso(-.071,-.065,az)*paso(-.139,-.161,ay)*paso(.2,.8,-u_(normal)[:,1])*2.4
    if ficha.peinado=="degradado":
        from piel_civil import foliculos
        peso=np.linalg.norm(normal,axis=1)*foliculos(a[:,0],a[:,1],a[:,2]-oz,paso)*(np.sum(normal*(a-[0,-.055,oz]),1)>0)
        if getattr(ficha,"espiral",False):
            from raices import menton
            peso*=1-.49*menton(a[:,0],a[:,1],a[:,2]-oz)
    if getattr(ficha,"oficio","")=="GEO":
        from cabello_geo import peso_barba
        peso=peso_barba(a,normal,oz)
    if getattr(ficha,"maduro",0):
        from pelo_nispero import perilla
        peso=perilla(a,normal,oz)
    k=r.choice(len(a),getattr(ficha,"foliculos_barba",18100) if getattr(ficha,"oficio","")=="GEO" else 7100 if getattr(ficha,"maduro",0) else 15800 if hasattr(ficha,"ceja_foto") else 19600 if ficha.peinado=="degradado" else 14500 if ficha.peinado=="plata" else 12000,p=peso/peso.sum())
    coordenadas=r.dirichlet([1,1,1],len(k))[...,None]
    P=(np.stack([a[k],b[k],c[k]],1)*coordenadas).sum(1)
    if nueva is not x:
        actual,_=subdivide(nueva[i],caras,2)
        desplazamiento=((actual-v)[tris(f)[k]]*coordenadas).sum(1)
    N=u_(normal[k]);T=u_(N*.49+[0,.23,-1.15]+r.normal(0,.14,P.shape))
    B=u_(np.cross(T,N))*.000118
    V=np.stack([P-B-N*.00008,P+B-N*.00008,P+T*r.uniform(.00144,.00234,(len(k),1))],1)
    cana=r.random(len(k))<.095
    if ficha.peinado in ("plata","degradado"):
        z=P[:,2]-oz
        bigote=paso(-.075,-.063,z)*paso(.035,.02,abs(P[:,0]))
        T=u_(T+N*.39+r.normal(0,.27,P.shape)+[0,.12,-.08]+np.stack([np.sign(P[:,0])*.65*bigote,-.23*bigote,.15*bigote],1))
        largo=r.uniform(.0032,.0071,(len(k),1))*(1-.22*bigote[:,None])
        if hasattr(ficha,"canas_barba"):
            largo*=1.08 if getattr(ficha,"maduro",0) else .48 if hasattr(ficha,"ceja_foto") else .88
            if ficha.peinado=="degradado":
                T=u_(T-.13*N+[0,.02,-.22])
                T=u_(T-.29*N*paso(-.053,-.017,z)[:,None])
                largo*=1.24-.58*paso(-.065,-.014,z)[:,None]
            # Despejar el borde del labio incluso al elevar la comisura.
            limite=-.061-.005*paso(.009,.028,abs(P[:,0]))
            if getattr(ficha,"maduro",0):limite-=.008
            if ficha.peinado=="degradado":limite-=.004
            if getattr(ficha,'corte_uip',False):limite-=.0038
            margen=paso(.037,.024,abs(P[:,0]))*paso(-.075,-.067,z)
            largo*=1-margen[:,None]*paso(limite+.004,limite,z)[:,None]*.94
        if getattr(ficha,'barba_veterano',False):largo*=1.62
        B=u_(np.cross(T,N))*r.uniform(.000105,.000196,(len(k),1))
        if hasattr(ficha,"ceja_foto"):B*=.74
        V=np.stack([P-B-N*.00008,P+B-N*.00008,P+T*largo],1)
        base,menton,labio=getattr(ficha,'canas_barba',(.41,.32,.30))
        cana=r.random(len(k))<(base+menton*paso(-.075,-.111,z)-labio*bigote)
    if getattr(ficha,"oficio","")=="GEO":
        from cabello_geo import barba_cerrada
        V=barba_cerrada(P,N,T,largo,oz,r)
    if nueva is not x:V+=desplazamiento[:,None,:]
    for m,nombre in [(cana,'cana'),(~cana,'ceja')]:
        v=V[m].reshape(-1,3)
        if not len(v):continue
        pon('barba',v,np.arange(len(v)).reshape(-1,3),nombre,hueso=5)

def peina_vecinos(x,oz):
    from fichero import SAL
    r=np.random.default_rng(312)
    with np.load(SAL+'caida.npz') as pelo:
        caras=pelo['caras']
        pon('caida',pelo['v'],caras,'mechon',pelo['uv'][caras.ravel()],hueso=5,nor=pelo['normal'][caras.ravel()],col=pelo['color'])
    guias=cejas(x,r,oz+ficha.ceja_z,ficha.pelos_ceja,ficha.barba)[:,::2]
    v,caras,uv=cinta(guias,lambda p:p+[0,.1,0],ficha.ancho_ceja,.00009,r)
    pon('cejas',v,caras,'ceja',uv,hueso=5)
    if ficha.barba:barba(x,oz,r)
    return piezas
