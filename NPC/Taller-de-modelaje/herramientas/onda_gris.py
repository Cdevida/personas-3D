"""Onda corta con entradas y remolino. Los tonos de cada hebra viven en la textura."""
from rizo_suelto import atlas,banda,unir,unidad,esfera,paso,Image,np
from laminas_uip import cuero

def onda_gris(datos,ficha,cuarto=False):
    r=np.random.default_rng(2027)
    oz=float(datos['oz'])
    centro=np.array([0,ficha['craneo'],oz+.012])
    punto=cuero(datos,centro,'Anselmo')
    paleta=['242123','484342','767271','aca8a4','dedbd4']
    im=np.array(atlas(paleta,True))
    # Veladura discontinua de pelo corto en la base de las entradas y la nuca.
    im[:512,:,3]=np.where(np.arange(512)[:,None]<r.uniform(6,63,(1,2048)),0,255)
    # Trama de sien bajo las capas blancas. Intercalar grises, sin bloques negros.
    fondo=im[:512,:512,:3].astype(float)
    im[:512,:512,:3]=np.clip(fondo*.67+76,0,255)
    partes=[]
    def borde(a):
        e=np.interp(abs(a),[0,20,36,49,60,67,76,88,102,115,130,155,180],ficha['linea'])
        return e+1.6*np.sin(a*.19)+.82*np.sin(.53*a)+paso(110,170,abs(a))*(-11+2*np.cos(np.radians(6*a)))
    n=22 if cuarto else 88
    a=np.linspace(0,90,n+1) if cuarto else np.linspace(-180,180,n+1)
    t=np.linspace(0,1,16)[None,:]
    e=borde(a)[:,None]+(89.98-borde(a)[:,None])*t
    d=esfera(np.broadcast_to(a[:,None],e.shape),e)
    v=punto(d.reshape(-1,3)).reshape(d.shape)+d*.0035
    def junta(x):return np.stack([x[:-1],x[1:]],2)
    u=r.integers(1,4,size=(n,1,1))*np.ones((n,16,1))
    u[(abs(a[:-1,None])>51)&(abs(a[:-1,None])<115)&(e[:-1]<33)]=0
    uv=np.stack(np.broadcast_arrays((u+[.04,.96])/4,(.008+.98*t[:,:,None])/4),-1)
    partes.append(banda(junta(v),junta(d)/[.8,1,1.04],uv))
    for capa,cantidad,m in [(0,495,8),(1,328,8),(2,182,6)]:
        k=cantidad//4 if cuarto else cantidad
        a=r.uniform(0,90,k) if cuarto else (np.arange(k)*137.508)%360-180
        inicio=borde(a)
        e=inicio+(87-inicio)*r.random(k)**1.39
        if capa==1:
            j=95 if not cuarto else 24
            a[:j]=r.uniform(54,89,j)*(1 if cuarto else r.choice([-1,1],j))
            e[:j]=borde(a[:j])+r.uniform(-4,25,j)
        if capa==2:
            e=inicio+r.uniform(-4,7,k)
            j=k//3
            a[:j]=r.uniform(62,76,j)*(1 if cuarto else r.choice([-1,1],j))
            e[:j]=r.uniform(-23,9,j)
        t=np.linspace(0,1,m+1)[None,:,None]
        d=esfera(a,e)
        frente=paso(78,26,abs(a))*paso(14,46,e)
        sien=paso(37,66,abs(a))*paso(125,82,abs(a))*paso(58,22,e)
        nuca=paso(110,151,abs(a))*paso(32,-19,e)
        # Remolino y onda de Yeray con el flujo invertido en el flequillo.
        polo=unidad(np.array([-.18,.43,.89]))
        salida=d-polo
        remolino=paso(.78,.15,np.linalg.norm(salida,axis=1))
        flujo=np.stack([-.95*frente+.22*np.sign(a),np.ones(k),-.91+2.01*frente+.7*sien],1)
        flujo=flujo*(1-remolino[:,None])+remolino[:,None]*(salida+.99*np.cross(polo,salida))
        patilla=(abs(a)<79)&(e<3)
        flujo[patilla]=[0,.13,-1]
        flujo+=r.normal(0,.15,d.shape)
        avance=unidad(flujo-d*(flujo*d).sum(1,keepdims=True))
        lado=unidad(np.cross(d,avance))
        largo=r.uniform(.05,.07,k)*(1-.48*sien-.69*nuca)
        largo[patilla]=.026
        limite=np.maximum(.008,(e-borde(a)+3)*.00165)
        largo=np.minimum(largo,limite+.07*(1-paso(106,146,abs(a))))
        fase=(14*d[:,0]+9*d[:,1]+r.normal(0,.31,k))[:,None,None]
        onda=np.sin(fase+6*t)-np.sin(fase)
        guia=unidad(d[:,None]+avance[:,None]*t*largo[:,None,None]/.096+lado[:,None]*(.054*onda*t))
        aire=(.012+.006*frente-.005*sien-.009*nuca)*r.uniform(.69,1.21,k)*[.81,1.03,.57][capa]
        altura=aire[:,None,None]*np.sin(t*2.7)*(1+.18*onda)+.003*t+.003*sien[:,None,None]-.002*nuca[:,None,None]*t
        ancho=r.uniform(.011,.019,k)*[1,.74,.22][capa]*(1-.49*sien-.39*nuca)
        ancho*=1-.56*nuca
        ancho[patilla]*=2.1
        u=ancho[:,None,None]*(.19+.81*paso(0,.32,t))*(1-.68*paso(.68,1,t))
        eje=unidad(lado[:,None]-guia*(guia*lado[:,None]).sum(2,keepdims=True))
        normales=unidad(guia[:,:,None]+eje[:,:,None]*u[:,:,:,None]*np.array([-.5,.5])[None,None,:,None]/.096)
        v=punto(normales.reshape(-1,3)).reshape(normales.shape)+normales*altura[:,:,None]
        v[:,1:-1]=.17*v[:,:-2]+.66*v[:,1:-1]+.17*v[:,2:]
        v[:,0]-=.001*normales[:,0]
        gris=np.clip(1+np.floor(.14+.14*frente+1.53*sien+r.random(k)),1,3)
        gris[patilla]=3
        x=(r.integers(4,size=(k,1,1))+[.012,.988])/4
        y=(gris[:,None,None]+.005+.984*t)/4
        partes.append(banda(v,normales/[.85,1.05,1.04],np.stack(np.broadcast_arrays(x,y),-1)))
    v,n,uv,f=unir(partes)
    cuello=.47*paso(oz-.01,oz-.072,v[:,2])*paso(-.056,.022,v[:,1])
    return (v,n,uv,f,np.c_[1-cuello,cuello,cuello*0]),Image.fromarray(im)
