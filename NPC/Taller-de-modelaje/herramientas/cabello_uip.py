"""Corte corto con remolino, nuca cruzada y puntas hacia delante."""
from melena import np, u_, esf, paso, pi

def corte(r, centro, raiz, superficie, capa, hebras, sup, veterano):
    polo=u_(np.array([.15,.42,1.]))
    for n,m,ancho,h in [(1120,5,.013,.004),(790,6,.0038,.006),(554,5,0,.008)]:
        t=np.linspace(0,1,m)[None,:]
        az=r.uniform(-180,180,(n,1))
        lim=raiz(az)
        el=np.degrees(np.arcsin(r.uniform(np.sin(np.radians(lim)),1)))
        # En las entradas el cabello nace más corto y fino.
        el[:165]=lim[:165]+r.uniform(0,6,(165,1))
        d=esf(az,el)
        alto=paso(10,55,el)
        frente=paso(69,28,abs(az))
        if ancho:
            d[:85]=u_(polo+r.normal(0,.134,(85,1,3)))
        tangente=u_(d*(d@polo)[...,None]-polo+.45*np.cross(polo,d))
        largo=r.uniform(.30,.5,(n,1))*(1+.35*alto)
        fase=az*.15+el*.11
        giro=(.019+.026*alto)*(np.sin(t*5+fase)-np.sin(fase))
        D=u_(d+(largo*t)[...,None]*tangente+giro[...,None]*np.cross(d,tangente))
        a=np.degrees(np.arctan2(D[:,:,0],-D[:,:,1]))
        e=np.degrees(np.arcsin(D[:,:,2]))
        borde=raiz(a[:,0:1])* (1-t)+raiz(a[:,-1:])*t
        e=np.maximum(e,borde-r.uniform(0,3,(n,1))*t)
        if veterano:
            e+=frente*(6 if ancho else 1.5)+paso(135,167,abs(az))*paso(-20,-47,e)*3
        aire=h*r.uniform(.65,1.27,(n,1))*(.68+alto*(.56 if veterano else 1.15))
        P=superficie(esf(a,e),aire*np.sin(t*2.78))
        if ancho:capa('onda',P,ancho,[1,2,3] if ancho>.005 else [3,4,5,6])
        else:
            hebras(P[:287],'cana' if veterano else 'brillo')
            hebras(P[287:])
    # Capas cortas a contrapelo en la nuca para romper la continuidad de las rayas.
    n=585;t=np.linspace(0,1,5)[None,:]
    az=r.uniform(110,250,(n,1))
    el=r.uniform(-22,70,(n,1))
    e=np.maximum(el-t*r.uniform(15,35,(n,1)),raiz(np.where(az>180,az-360,az)))
    a=az+t*r.uniform(4,12,(n,1))*r.choice([-1,1],(n,1))
    P=superficie(esf(a,e),r.uniform(.0019,.0038,(n,1))*np.sin(t*2.88))
    capa('nuca',P,.005,[1,2,3])
    # Laterales desde la piel, evitando el pabellón.
    for lado in (-1,1):
        n=150;t=np.linspace(0,1,5)[None,:]
        y=r.uniform(-.090,-.017,(n,1))
        z=r.uniform(.022,.048,(n,1))
        ini=np.array([sup.rayo([lado*.16,b,centro[2]-.012+c],[-lado,0,0])[0] for b,c in zip(y[:,0],z[:,0])])
        y=y+t*r.uniform(.014,.031,(n,1))*paso(-.010,-.055,y)
        z=z*(1-t)+t*r.uniform(-.005,.004,(n,1))-.010*t*paso(-.065,-.081,y)
        a=ini[:,0:1]*(1-t)+t*lado*(.076+.001*np.cos(y*112)-.007*paso(-.031,-.009,y))+.0045*lado*np.sin(t*pi)
        P=np.stack([a,y,z+centro[2]-.012],2)
        capa('sien',P[:105],.004,[2,3,4,5])
        hebras(P[105:]+np.array([lado*.0018,0,0])*np.sin(t[...,None]*pi),'cana' if veterano else 'brillo')
    # Pequeñas ondas que caen desde la copa. Una fase común por mechón.
    n,m=(493,8) if veterano else (705,10)
    t=np.linspace(0,1,m)[None,:]
    az=r.uniform(-29 if veterano else -53,33 if veterano else 53,(n,1))
    lim=raiz(az)
    el=lim+r.uniform(4,28,(n,1))
    giro=paso(51,22,abs(az))
    fase=az*.19+r.normal(0,.25,(n,1))
    a=az-(13 if veterano else 5)*t*giro+6*(np.sin(5*t+fase)-np.sin(fase))*giro
    e=el*(1-t)+t*(lim-giro*r.uniform(2,18 if veterano else 14,(n,1)))
    e+=2.2*np.sin(t*5+fase)*np.sin(pi*t)
    aire=r.uniform(.006,.010 if veterano else .022,(n,1))*(.65+.35*giro)
    P=superficie(esf(a,e),aire*np.sin(t*2.63))
    P[:,:,2]+=.002*np.sin(2*pi*t+fase)*np.sin(pi*t)
    P[:,1:-1]=.23*P[:,:-2]+.54*P[:,1:-1]+.23*P[:,2:]
    k=223 if veterano else 516
    capa('frontal',P[:k],.0011 if veterano else .0033,[3,4,5,6])
    hebras(P[k:k+95],'cana' if veterano else 'brillo')
    hebras(P[k+95:])

def gris_local(gris,P,ancho):
    """Reservar los reflejos plateados para las hebras finas y las sienes."""
    return gris & (np.asarray(ancho)<.0045) & (P[:,0,1]<-.021)
