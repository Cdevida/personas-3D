"""Recogido y barba de calle sobre las guías con raíz de la persona."""
import numpy as np
from cuerpo import paso

def copa(P,E,k):
    originales=[z for z in P if z['n']=='pelo_laminas' and len(z['v'])>6000]
    guias=np.vstack([z['v'].reshape(-1,m,2,3).mean(2)[:,[0,-1]] for z,m in zip(originales,[10,21])])
    # Capa interior original con las puntas ensanchadas, conservando el folículo.
    interior=originales[0]
    v=interior['v'].reshape(-1,10,2,3)
    v[...,0]*=1+.13*paso(.18,.67,np.linspace(0,1,10))[None,:,None]
    v[...,2]+=.01*paso(.12,.72,np.linspace(0,1,10))[None,:,None]
    P[:]=[z for z in P if not (z['n']=='pelo_hebras' and len(z['v']) in (600,10080))]
    r=np.random.default_rng(815)
    centro=np.array([0,-.052,E['oz']+.11])
    radios=np.array([.132,.113,.075])
    def unidad(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
    # Del ensayo de Aminata conservar los tirabuzones. Sus láminas exteriores
    # aclaraban la copa completa en Estudio, por lo que se recuperan las de Maribel.
    n=[285,142,0][k]
    if not n:return
    raiz,fin=guias[r.permutation(len(guias))[:n]].transpose(1,0,2)
    d=unidad((fin-centro)/[.116,.106,.064])
    fase=r.uniform(0,6.28,(n,1))
    eje=unidad(np.cross(d,r.normal(size=d.shape)))
    lado=np.cross(eje,d)
    punta=centro+d*radios*1.07*r.uniform(.93,1.067,(n,1))
    punta[:,2]-=.011*paso(.02,-.8,d[:,2])
    m=8
    t=np.linspace(0,1,m)[None,:,None]
    giro=fase[:,None]+t*r.uniform(6.2,7.8,(n,1,1))
    guia=punta[:,None]+d[:,None]*.012*(t-.94)+(eje[:,None]*np.cos(giro)+lado[:,None]*np.sin(giro))*r.uniform(.003,.005,(n,1,1))
    ancho=r.uniform(.00029,.00044,(n,1,1))*(1-.94*paso(.69,1,t))
    guia[:,0]=raiz
    normal=unidad((guia-centro)/radios**2)
    dirancho=unidad(np.cross(np.gradient(guia,axis=1),normal))
    v=(guia[:,:,None]+(ancho*dirancho)[:,:,None]*np.array([-1,1])[None,None,:,None]).reshape(-1,3)
    j=2*(np.arange(n)[:,None]*m+np.arange(m-1))
    f=np.stack([j,j+1,j+3,j+2],2).reshape(-1,4)
    tono=(np.array([.029,.016,.014])+np.array([.053,.032,.029])*paso(.22,1,t))*r.uniform(.62,1.26,(n,1,1))*1.83
    P.append(dict(n='pelo_rizo',mat='bucle',v=v,f=f,uv=None,
        w=np.eye(54)[[5]*len(v)],col=tono.reshape(-1,3).repeat(2,0),nor=normal.reshape(-1,3).repeat(2,0)[f.ravel()],D=None,NV=None,hueso=5,ref=None,liso=True))

def canas(P):
    for z in P:
        v=z['v']
        if z['n']=='pelo_laminas':
            k=paso(-.037,.018,v[:,1])
            z['col']*=1-.31*k[:,None]
        if z['n']=='barba':
            g=v.reshape(-1,3,3)
            raiz=g[:,:2].mean(1)
            g[:,:2]=raiz[:,None]+1.19*(g[:,:2]-raiz[:,None])
            g[:,2]=raiz+1.28*(g[:,2]-raiz)
            g[:,:,1]-=.0008
            if z['mat']=='cana':z['mat']='plata'

def remata(P,E,modo):
    if modo=='cuerpo':return
    from patio_falda import reparto
    for z in P:
        v=z['v']
        if z['n'] in ('pantalon','costado') and v[:,2].min()<.6:
            v[:,1]+=.011*paso(-.015,.112,v[:,1])*paso(.788,.50,v[:,2])
            z['w']=reparto(v,E['q'])
        if z['n'] in ('escote','boca'):
            # Retirar únicamente el margen de piel tapado por la costura del hombro.
            v[:,2]-=.021*paso(.066,.096,abs(v[:,0]))*paso(1.34,1.425,v[:,2])*paso(1.536,1.478,v[:,2])
        if z['n']=='escote':
            v[:,1]+=.024*paso(1.314,1.218,v[:,2])
