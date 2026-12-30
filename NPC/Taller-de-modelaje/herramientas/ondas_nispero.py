"""Atlas de doce celdas del ensayo mixto. Raíces por rayo, normales elipsoidales."""
from melena import np,esf,paso,u_
from uniforme import pon

def lamina(r,p,centro,ancho,color,fila,radios=(.09,.11,.115)):
    n,m=p.shape[:2]
    t=np.linspace(0,1,m)[None,:]
    normal=u_((p-centro)/np.square(radios))
    lateral=u_(np.cross(np.gradient(p,axis=1),normal))
    for j in range(1,m):
        lateral[:,j]*=np.where((lateral[:,j]*lateral[:,j-1]).sum(1)<0,-1,1)[:,None]
    k=.5*np.broadcast_to(ancho,(n,1))*(.21+.79*paso(0,.27,t))*(1-.64*paso(.72,1,t))
    v=(p[:,:,None,:]+lateral[:,:,None,:]*k[:,:,None,None]*np.array([-1,1])[None,None,:,None]).reshape(-1,3)
    uv=np.empty((n,m,2,2))
    uv[...,0]=(r.integers(4,size=(n,1,1))+[.01,.99])/4
    uv[...,1]=((np.broadcast_to(fila,(n,1))+ .02+.96*t)/3)[:,:,None]
    j=2*(np.arange(n)[:,None]*m+np.arange(m-1))
    caras=np.stack([j,j+1,j+3,j+2],2).reshape(-1,4)
    c=np.broadcast_to(color,(n,m,3)).repeat(2,axis=1).reshape(-1,3)
    pon('laminas',v,caras,'mechon',uv.reshape(-1,2)[caras.ravel()],hueso=5,nor=normal.repeat(2,axis=1).reshape(-1,3)[caras.ravel()],col=c)

def plata(r,raiz,superficie,hebras,centro):
    for n,m,banda in [(1310,8,True),(1580,6,False)]:
        a=r.uniform(-180,180,(n,1))
        e=raiz(a)
        e+=(88-e)*r.random((n,1))**1.5
        a[:n//5]=r.choice([-1,1],(n//5,1))*r.uniform(55,78,(n//5,1))
        e[:n//5]=raiz(a[:n//5])+r.uniform(0,28,(n//5,1))
        t=np.linspace(0,1,m)[None,:]
        d=esf(a,e)
        frontal=paso(77,25,abs(a))*paso(14,48,e)
        lateral=paso(38,63,abs(a))*paso(122,82,abs(a))*paso(58,28,e)
        fase=r.uniform(0,6.28,a.shape)
        avance=t*r.uniform(.31,.63,a.shape)*(.74+.64*frontal)
        onda=np.sin(8*t+fase)*np.sin(2.9*t)
        destino=u_(np.stack([-.88*frontal+.24*np.sign(a),np.ones_like(a),-.91+2.06*frontal+.55*lateral],2))
        guia=d+destino*avance[...,None]+np.cross(destino,d)*(.044*onda)[...,None]
        # Espiral de coronilla con flujo hacia la nuca.
        polo=u_(np.array([.12,.69,.72]))
        v=d-polo
        k=paso(.80,.12,np.linalg.norm(v,axis=2))
        guia+=k[...,None]*(np.cross(polo,v)*2.2+v-destino)*avance[...,None]
        aire=(.002+.003*frontal+.0016*onda)*paso(0,.35,t)+(.004+.007*frontal)*np.sin(2.8*t)*r.uniform(.46,1.15,a.shape)
        if not banda:aire*=1.53
        p=superficie(guia,aire)
        for _ in range(2):p[:,1:-1]=.5*p[:,1:-1]+.25*(p[:,:-2]+p[:,2:])
        if banda:
            gris=(r.random(a.shape)<.22+.66*lateral)
            tono=(.122+.092*gris+.46*lateral)*r.uniform(.62,1.19,a.shape)
            lamina(r,p,centro,r.uniform(.005,.010,a.shape),tono[...,None]*[1,.965,.94],r.integers(0,3,a.shape))
        else:
            gris=(r.random(a.shape)<.46+.49*lateral).ravel()
            hebras(p[gris],'cana')
            hebras(p[~gris],'ceja')
    # Patillas de largo graduado. Los folículos quedan delante de la oreja.
    a=r.choice([-1,1],(595,1))*r.uniform(57,72,(595,1))
    e=r.uniform(-8,24,a.shape)
    t=np.linspace(0,1,5)[None,:]
    p=superficie(esf(a+np.sign(a)*(t*7+.9*np.sin(t*6+a)),e-t*r.uniform(6,16,a.shape)),.003*np.sin(2.7*t))
    hebras(p,'cana')
    # Guías finas desde la coronilla, repartidas en espiral para tapar los huecos.
    n=630
    t=np.linspace(0,1,7)[None,:]
    a=r.uniform(0,6.28,(n,1))+t*r.uniform(1,1.94,(n,1))+.08*np.sin(t*7+r.uniform(0,6,(n,1)))
    radio=r.uniform(.01,.44,(n,1))+r.uniform(.28,.51,(n,1))*t
    d=polo+radio[...,None]*(np.cos(a)[...,None]*[1,0,0]+np.sin(a)[...,None]*[0,.72,-.69])
    p=superficie(d,r.uniform(.005,.012,(n,1))*np.sin(2.93*t))
    hebras(p[:162],'cana')
    hebras(p[162:],'ceja')

def alto(r,raiz,superficie,hebras,centro):
    # Pelo tensado hacia la coronilla, con hebras finas en el perímetro.
    for n,m,tarjeta in [(390,7,True),(500,5,False)]:
        a=np.linspace(-180,180,n)[:,None]+r.normal(0,.39,(n,1))
        e=raiz(a)
        t=np.linspace(0,1,m)[None,:]
        az=a+2.6*np.sin(t*7+a)
        el=e+(84-e)*t
        if not tarjeta:
            el=e-3+t*r.uniform(4,20,e.shape)
            az=a+3*np.sin(t*5+a)
        p=superficie(esf(az,el),(.0038+.0012*np.sin(t*13+a))*paso(0,.29,t))
        if tarjeta:
            lamina(r,p,centro,.009,r.uniform(.023,.064,(n,1,1))*[1,.76,.78],r.integers(0,2,(n,1)))
        else:hebras(p,'ceja')
    # Cada grupo parte de un folículo de la zona alta. El arco sale del
    # recogido y se dobla sobre los lados. Las espirales conservan volumen.
    copa=centro+[0,.003,.098]
    for n,m,ancho in [(685,10,.026),(430,21,.0052),(210,24,0)]:
        a=r.uniform(-180,180,(n,1))
        ang=np.radians(a)
        e=r.uniform(60,87,a.shape)
        semilla=superficie(esf(a,e),np.zeros_like(e))
        t=np.linspace(0,1,m)[None,:]
        b=np.stack([np.sin(ang),-np.cos(ang),np.zeros_like(ang)],2)
        tangente=np.cross(b,[0,0,1])
        altura=r.uniform(-1.11,1.48,a.shape)
        normal=b*np.cos(altura)[...,None]+[0,0,1]*np.sin(altura)[...,None]
        escala=r.uniform(.76,1.,a.shape) if ancho>.01 else r.uniform(.92,1.04,a.shape)
        escala+=.053*np.sin(ang*5)+.028*np.cos(ang*9)
        destino=copa+normal*[.116,.106,.064]*escala[...,None]
        destino[:,:,2]-=paso(.45,-.86,altura)*(.018-.030*paso(63,22,abs(a)))
        s=paso(.12,.78,t)
        p=semilla+(copa-semilla)*paso(0,.21,t)[...,None]
        p+=(destino-copa)*s[...,None]
        p[:,:,2]+=.014*np.sin(np.pi*t)*paso(0,.24,t)
        p+=normal*(.017*(t-.77)*s)[...,None]
        fase=r.uniform(0,6.28,a.shape)+t*r.uniform(9,15,a.shape)*r.choice([-1,1],a.shape)
        radio=r.uniform(.006,.012,a.shape)*paso(.16,.47,t)
        p+=radio[...,None]*(np.cos(fase)[...,None]*tangente+np.sin(fase)[...,None]*np.cross(tangente,normal))
        if ancho:
            tono=r.uniform(.025,.092,(n,1,1))*[1,.75,.80]
            lamina(r,p,copa,ancho*r.uniform(.75,1.18,a.shape),tono,r.integers(0,3,a.shape),(.116,.106,.064))
        else:
            # Una vuelta y media en el exterior. Se reserva casi todo el
            # muestreo para la hélice, con el primer tramo sujeto al recogido.
            salida=destino+normal*r.uniform(.001,.010,a.shape)[...,None]
            curva=semilla+(salida-semilla)*paso(0,.27,t)[...,None]
            giro=fase[:,:1]+t*r.uniform(11,14,a.shape)
            radio=r.uniform(.004,.008,a.shape)*paso(.09,.31,t)
            curva+=(np.cos(giro)[...,None]*tangente+np.sin(giro)[...,None]*np.cross(tangente,normal))*radio[...,None]
            curva+=normal*((t-.65)*.012*paso(.11,.37,t))[...,None]
            curva[:,:,2]-=paso(.57,1,t)*r.uniform(.005,.017,a.shape)
            hebras(curva,'brillo')
    # Caracolillos unidos a la piel por delante de la oreja y en la nuca.
    for az,largo in [(-56,.077),(59,.098),(-146,.045),(153,.048),(-42,.027),(43,.032)]:
        a=r.normal(az,.63,(15,1))
        t=np.linspace(0,1,20)[None,:]
        e=raiz(a)+r.uniform(4,8,a.shape)
        d=esf(a,e)
        p=superficie(d,-.002*np.ones_like(e))
        fase=t*r.uniform(10.5,12,a.shape)+az+.28*np.sin(t*7+a)
        guia=p+esf(a,np.zeros_like(e))*((.017 if abs(az)<100 else .009)*paso(0,.29,t))[...,None]
        guia[:,:,0]+=np.sign(a)*.010*paso(.16,.67,t)+.005*np.sin(fase)*paso(0,.21,t)
        guia[:,:,1]+=.008*np.cos(fase)*paso(0,.24,t)
        guia[:,:,2]-=largo*t*r.uniform(.88,1.05,a.shape)
        hebras(guia,'ceja')
