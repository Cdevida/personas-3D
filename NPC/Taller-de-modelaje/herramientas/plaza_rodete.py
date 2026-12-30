"""Recogido por guías sobre HM08, con cuatro haces plegados bajo la goma."""
import numpy as np
from melena import esf,u_,Sup,FC,W,paso
from fichero import ficha,SAL
from uniforme import piezas,pon

def monta(x,oz):
    import peinado
    r=np.random.default_rng(814)
    c=np.array([0,ficha.craneo,oz+.012])
    cuero=Sup(x,FC[W[FC,5].sum(1)>1.1])
    eje=u_(np.array([0.,1.,.195]))
    nudo=c+eje*.123
    def toca(d):
        h=np.array([cuero.rayo(c,v)[0] for v in d.reshape(-1,3)]).reshape(d.shape)
        # Excluir el canto del pabellón en las guías que pasan por detrás.
        h[...,0]=np.clip(h[...,0],-.077,.077)
        return h
    def inicio(az):
        return np.interp(abs(az),[0,20,36,49,60,67,76,88,102,115,130,155,180],ficha.linea)+1.1*np.sin(az*.21)+.29*np.sin(.43*az)
    def camino(az,el,m,aire):
        t=np.linspace(0,1,m)[None,:,None]
        d=esf(az,el)
        theta=np.arccos(d@eje)[:,None,None]
        b=u_(d-(d@eje)[:,None]*eje)[:,None]
        ang=theta*(1-t)+.115*t
        radial=b*np.cos(.15*t)+np.cross(eje,b)*np.sin(.15*t)
        hacia=eje*np.cos(ang)+radial*np.sin(ang)
        v=toca(hacia)
        v+=hacia*(aire[:,None,None]*np.sin(np.pi*t)**.75+.001)
        v+=paso(.69,1,t)*(nudo+.014*radial-v)
        v[:,1:-1]=.19*v[:,:-2]+.62*v[:,1:-1]+.19*v[:,2:]
        return v,hacia
    def panel(nombre,v,norm,uv,mat):
        filas,cols=v.shape[:2]
        i=np.arange(filas*cols).reshape(filas,cols)[:-1,:-1].reshape(-1,1)
        f=i+[0,1,1+cols,cols]
        emite(nombre,v,f,norm,uv,mat)
    def emite(nombre,v,f,norm,uv,mat):
        v=v.reshape(-1,3)
        normales=u_(norm.reshape(-1,3))
        mal=(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,3]]-v[f[:,0]])*normales[f[:,0]]).sum(1)<0
        f[mal]=f[mal,::-1]
        pon(nombre,v,f,mat,uv.reshape(-1,2)[f.ravel()],hueso=5,nor=normales[f.ravel()])
    def cintas(nombre,p,norm,ancho):
        n,m=p.shape[:2]
        t=np.linspace(0,1,m)[None,:,None]
        b=u_(np.cross(norm,np.gradient(p,axis=1)))
        for j in range(1,m):
            b[(b[:,j]*b[:,j-1]).sum(1)<0,j]*=-1
        amplitud=ancho[:,None,None]*(.025+.975*paso(0,.24,t))*(1-.94*paso(.64,1,t))
        v=p[:,:,None]+b[:,:,None]*amplitud[:,:,None]*np.array([-.5,.5])[None,None,:,None]
        uv=np.empty((n,m,2,2))
        uv[...,0]=(r.integers(6,size=(n,1,1))+[.01,.97])/6
        uv[...,1]=.994-.302*t
        i=np.arange(n*m*2).reshape(n,m,2)[:,:-1,0].reshape(-1,1)
        emite(nombre,v,i+[0,1,3,2],np.repeat(norm[:,:,None],2,2),uv,'mechon')
    # La capa de raíces sigue la forma del cráneo y converge en la goma.
    az=np.linspace(-180,180,105)
    v,n=camino(az,inicio(az)+3,17,np.full(len(az),.0038))
    uv=np.zeros(v.shape[:2]+(2,))
    uv[...,0]=(az[:,None]+180)/360*3
    uv[...,1]=np.linspace(.974,.769,17)
    # Hundir la primera fila de la base en la raíz y suavizar los salientes laterales.
    v[:,0]-=.003*n[:,0]
    panel('raices' ,v,n,uv,'fondo_peinado')
    az=np.linspace(-180,180,211,endpoint=False)+r.normal(0,.56,211)
    e=inicio(az)+r.uniform(-1.1,7,len(az))
    aire=r.uniform(.006,.015,len(az))*(1-.52*paso(45,76,abs(az))*paso(145,104,abs(az)))
    p,n=camino(az,e,17,aire)
    t=np.linspace(0,1,17)[None,:,None]
    p[:,:,0]+=.009*np.sin(5.8*t[:,:,0]+az[:,None]*.08)*np.sin(np.pi*t[:,:,0])
    p[:,1:-1]=.20*p[:,:-2]+.60*p[:,1:-1]+.20*p[:,2:]
    p+=n*(np.sin(11*t+az[:,None,None]*.19)*.0026*np.sin(np.pi*t))
    p[:,0]-=.002*n[:,0]
    for _ in range(2):
        p[:,1:-1]=.19*p[:,:-2]+.62*p[:,1:-1]+.19*p[:,2:]
    cintas('ondas' ,p,n,r.uniform(.022,.034,len(az)))
    # Cuatro bucles nacen en los haces convergentes, giran y vuelven al nudo.
    t=np.linspace(0,1,22)[None,:]
    for j in range(4):
        a=j*np.pi/2+(4.5+.34*j)*t+.28*np.sin(t*7+j)
        radio=(.011+.014*np.sin(t*np.pi))*(1+.16*np.sin(6*t+j))
        if j==2:radio-=.027*np.sin(np.pi*t)**4
        curva=nudo+np.stack([radio*np.cos(a),(.031+.006*j)*np.sin(np.pi*t)**.86,radio*np.sin(a)],2)
        normal=u_(curva-nudo-[0,.019,0])
        b=u_(np.cross(normal,np.gradient(curva,axis=1)))
        ang=np.linspace(0,2*np.pi,9)[None,:,None]
        lateral=np.cos(ang)*b[0,:,None]+np.sin(ang)*normal[0,:,None]
        malla=curva[0,:,None]+lateral*.013
        uv=np.zeros(malla.shape[:2]+(2,))
        uv[...,0]=np.linspace(0,1,9)
        uv[...,1]=np.linspace(.972,.762,22)[:,None]
        panel('vuelta_'+str(j),malla,lateral,uv,'fondo_peinado')
        fase=r.uniform(0,6.28,(10,1,1))+.56*np.sin(t[...,None]*5)
        h=np.cos(fase)*b+np.sin(fase)*normal
        cintas('hebras_'+str(j),curva+h*.014,h,r.uniform(.012,.02,10))
    # Goma negra fina en la base.
    a,b=np.meshgrid(np.linspace(0,2*np.pi,29),np.linspace(0,2*np.pi,7))
    normal=np.stack([np.cos(a)*np.cos(b),np.sin(b),np.sin(a)*np.cos(b)],2)
    v=nudo+.020*np.stack([np.cos(a),a*0,np.sin(a)],2)+normal*.003
    panel('goma',v,normal,np.zeros(a.shape+(2,)),'goma')
    # Pelos cortos en las entradas y ondas más largas detrás de las orejas.
    az=r.uniform(-180,180,148)
    az[:98]=r.uniform(-57,57,98)
    el=inicio(az)+r.uniform(-2.9,1.4,len(az))
    t=np.linspace(0,1,9)[None,:]
    d=esf(az,el)
    base=toca(d)
    lado=abs(az)>64
    avance=u_(eje-d*(d@eje)[:,None])
    avance[lado]=u_((avance[lado]+[0,.13,-.29]))
    largo=r.uniform(.013,.029,len(az))*(1+.04*lado)
    p=base[:,None]+avance[:,None]*largo[:,None,None]*t[...,None]
    p+=d[:,None]*(np.sin(t*4.2)*(.002+.006*lado[:,None])+.004*t)[...,None]
    p+=np.cross(d,avance)[:,None]*(.0035*np.sin(r.uniform(4,8,(len(az),1))*t)*lado[:,None])[...,None]
    cintas('sueltos',p,np.repeat(d[:,None],9,1),r.uniform(.00033,.00061,len(az)))
    # Ondas junto a las orejas. La guía rodea la sien y regresa al nacimiento.
    az=r.choice([-1,1],14)*r.uniform(68,104,14)
    d=esf(az,inicio(az)+r.uniform(0,6,14))
    base=toca(d)
    u=np.linspace(0,1,15)[None,:]
    a=r.uniform(3.9,5.6,(14,1))*u
    v=base[:,None]+np.stack([np.sign(az[:,None])*.008*np.sin(a*.67),.018*(1-np.cos(a)),.012*np.sin(a)-.017*u],2)
    cintas('patillas',v,np.repeat(d[:,None],15,1),r.uniform(.00045,.00085,14))
    total=sum(2*len(z['f']) for z in piezas if z['n']!='cejas')
    print('Triángulos del recogido',total)
    assert total<=18000
    # Usar el reparto de folículos y la longitud corta de Alan, sin canas.
    nombre=ficha.peinado
    ficha.peinado='degradado'
    try:peinado.barba(x,oz,r)
    finally:ficha.peinado=nombre
    for z in piezas:
        if z['n']!='barba':continue
        v=z['v'].reshape(-1,3,3)
        raiz=v[:,:2].mean(1)
        a=abs(raiz[:,0])
        altura=raiz[:,2]-oz
        labio=(a<.033)&(altura>-.069)
        zona=paso(.036,.012,a)*paso(-.111,-.085,altura)*paso(-.071,-.081,altura)
        conservar=r.random(len(v))<np.where(labio,1.,.94-.67*zona)
        v[:,:2]=raiz[:,None]+1.23*(v[:,:2]-raiz[:,None])
        v[:,2]=raiz+(v[:,2]-raiz)*np.where(labio,1.46,1.12)[:,None]
        z['v']=v[conservar].reshape(-1,3)
        z['f']=np.arange(len(z['v'])).reshape(-1,3)
