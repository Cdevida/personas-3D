"""Coleta baja ondulada de Covadonga. Coordenadas de HM08 en metros."""
from melena import np,esf,paso
from uniforme import pon,piezas

def peina(r,centro,raiz,superficie,capa,hebras):
    oz=centro[2]-.012
    pi=np.pi
    # Desde cada nacimiento hacia la nuca, evitando una raya central.
    for n,ancho,aire in [(558,.012,.007),(300,.004,.009),(315,0,.013)]:
        a=r.uniform(-179,179,(n,1))
        t=np.linspace(0,1,18)[None,:]
        lado=np.sign(a)
        inicio=esf(a,raiz(a))
        medio=esf(lado*91,np.interp(abs(a),[0,40,75,105,155,180],[89,51,30,20,-7,-24])+r.normal(0,4,a.shape))
        fin=esf(lado*177,-34+r.normal(0,3,a.shape))
        u=t[...,None]
        d=inicio*(1-u)**2+2*u*(1-u)*medio+u*u*fin
        onda=np.sin(t*pi)*(.0016*np.sin(17*t+.08*a)+r.uniform(.7,1.15,a.shape)*aire)
        p=superficie(d,onda)
        p[:,-1]=[0,.045,oz-.045]+r.normal(0,.004,(n,3))
        if ancho:capa('recogido',p,ancho,[1,2,3,4])
        else:hebras(p)
    t=np.linspace(0,1,9)[None,:]
    a=r.choice([-1,1],(139,1))*r.uniform(32,90,(139,1))
    e=raiz(a)
    hebras(superficie(esf(a+np.sign(a)*t*12,e+8*t),.011*np.sin(t*pi)+.003*np.sin(9*t+a)*t))
    a,b=np.meshgrid(np.arange(24)*pi/12,np.arange(8)*pi/4,indexing='ij')
    radio=.014+.004*np.cos(b)
    v=np.stack([radio*np.cos(a),.047+.006*np.sin(b),oz-.046+radio*np.sin(a)],2)
    caras=[(8*i+j,8*((i+1)%24)+j,8*((i+1)%24)+(j+1)%8,8*i+(j+1)%8) for i in range(24) for j in range(8)]
    pon('goma',v.reshape(-1,3),caras,'goma',hueso=5)
    n=256
    t=np.linspace(0,1,19)[None,:]
    fase=r.uniform(0,2*pi,(n,1))
    s=paso(.12,.83,t)
    radio=np.sqrt(r.random((n,1)))*(.009+.024*s)
    largo=r.uniform(.114,.162,(n,1))
    x=radio*np.cos(fase)+s*.007*np.sin(18*t+fase)
    y=.047+.025*paso(.08,.44,t)+.010*s+.64*radio*np.sin(fase)*s+.006*s*np.cos(18*t+fase)
    z=oz-.046+.009*np.sin(fase)*(1-s)-largo*np.maximum(0,(t-.10)/.90)**1.35
    p=np.stack([x,y,z],2)
    p[:,0]=superficie(esf(r.uniform(157,203,n),r.uniform(-36,-21,n)),np.zeros(n))
    capa('cola',p,.010,[1,2,3,4],np.array([0,.086,oz-.12]))
    piezas[-1]['col']*=[1.14,1.03,.86]

def sujeta(z,oz):
    from cabello_barrio import pesos_melena
    v=z['v']
    d=oz-v[:,2]
    # Las puntas se abren sobre la espalda y heredan el giro de la columna.
    # Conservar dentro del faldón la sección alta incluso en la flexión del tronco.
    salida=paso(.166,.205,d)
    v[:,1]=v[:,1]*(1-paso(.056,.118,d)) + (.090+.037*salida+.38*(v[:,1]-.082))*paso(.056,.118,d)
    v[:,2]-=.018*paso(.116,.195,d)
    w=pesos_melena(v,oz)
    k=paso(.153,.207,d)
    w[:,5]=1-.99*k
    w[:,4]=.37*k
    w[:,3]=.62*k
    z['w']=w

def holgura(piezas,oz):
    """El faldón cubre el nudo y se abre sobre el canesú, sin partir la costura central."""
    for z in piezas:
        v=z['v']
        x,y,h=v.T
        if z['n']=='casco' and z['mat'] in ('nylon','borde'):
            k=paso(.025,.088,y)*paso(.032,.15,oz-h)
            y+=.029*k
            h+=.026*k
        if z['n']=='cuello':
            k=paso(.026,.078,y)*paso(.084,.035,abs(x))
            y-=.017*k
            h-=.007*k
