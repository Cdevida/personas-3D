"""Recogido liso. Cada trayectoria se inicia en la superficie HM08."""
from melena import esf,u_,paso,pi,np
from uniforme import pon

def baja(r,centro,raiz,superficie,capa,hebras):
    oz=centro[2]-.012
    # De la sien a la nuca pasando por encima del hélix.
    for n,m,aire,ancho,tipos in [(258,15,.004,.018,[0,1,2]),(178,15,.008,.009,[2,3,4]),(120,15,.011,.003,[4,5,6])]:
        az=r.uniform(-179,179,(n,1))
        t=np.linspace(0,1,m)[None,:];T=t[...,None]
        lado=np.where(az<16,-1,1)
        ini=esf(az,raiz(az))
        medio=esf(lado*93,np.interp(abs(az),[0,35,60,85,110,140,180],[87,56,31,20,1,-29,-29])+r.normal(0,3,(n,1)))
        medio[:,:,0]=np.where(abs(az)<36,np.sin(np.radians(az))+r.normal(0,.1,(n,1)),medio[:,:,0])
        fin=esf(lado*177,-30+r.normal(0,3,(n,1)))
        camino=(1-T)**2*ini+2*T*(1-T)*medio+T**2*fin
        P=superficie(camino,(aire+r.uniform(-.002,.002,(n,1)))*paso(0,.12,t)+.001*np.sin(t*9+az)*np.sin(pi*t))
        capa('recogido',P,ancho,tipos)
        hebras(P[:48]+u_(P[:48]-centro)*.001*T)
        hebras(P[48:63]+u_(P[48:63]-centro)*.001*T,'cana')
    # La raya se abre hacia la izquierda de la persona.
    n=295;t=np.linspace(0,1,14)[None,:];T=t[...,None]
    inicio=np.radians(r.uniform(39,119,(n,1)))
    lado=r.choice([-1,1],(n,1))
    d0=u_(np.stack([r.normal(.245,.014,(n,1)),-np.cos(inicio),np.sin(inicio)],2))
    d1=esf(lado*r.uniform(68,118,(n,1)),r.uniform(26,65,(n,1)))
    d2=esf(lado*r.uniform(155,179,(n,1)),r.uniform(-27,-9,(n,1)))
    P=superficie(d0*(1-T)**2+2*d1*T*(1-T)+d2*T**2,paso(0,.18,t)*r.uniform(.009,.015,(n,1))*(1-.64*t*t))
    capa('partido',P[:176],.006,[2,3,4,5])
    P+=u_(P-centro)*.002*np.sin(T*pi)
    hebras(P[176:260]);hebras(P[260:],'cana')
    n=268;az=r.uniform(12,23,(n,1));el=raiz(az)+r.uniform(0,22,(n,1))
    a=az-(r.uniform(96,127,(n,1))+az)*t
    e=el*(1-t)+r.uniform(8,20,(n,1))*t-r.uniform(7,16,(n,1))*np.sin(t*pi)+np.sin(10*t+az)*np.sin(pi*t)
    P=superficie(esf(a,e),r.uniform(.009,.016,(n,1))*paso(0,.22,t)*(1-.9*t**4))
    capa('flequillo',P[:120],r.uniform(.003,.010,120),[2,3,4,5])
    P+=u_(P-centro)*r.uniform(.001,.004,(n,1,1))*np.sin(T*pi)
    hebras(P[120:235]);hebras(P[235:],'cana')
    # Transición por encima de la frente, con algunos cabellos de plata.
    n=121;az=r.uniform(-42,37,(n,1));el=raiz(az)+r.uniform(1,14,(n,1))
    fase=np.radians(el+(194-el)*t)
    camino=np.stack([np.sin(np.radians(az))*(1-t)-.08*np.sin(t*pi),-np.cos(fase),np.sin(fase)],2)
    P=superficie(camino,paso(0,.18,t)*r.uniform(.003,.007,(n,1)))
    capa('coronilla',P[:65],.009,[2,3,4]);hebras(P[95:],'cana')
    # Vello de transición en la raya y las entradas.
    t=np.linspace(0,1,6)[None,:]
    az=r.uniform(-64,73,(138,1))
    e=raiz(az)-r.uniform(0,4,(138,1))
    P=superficie(esf(az+np.where(az<16,-1,1)*t*9,e+8*t),.0025*np.sin(t*pi)+.002*t)
    hebras(P[:128]);hebras(P[128:],'cana')
    # La goma abraza la sección oblicua donde los mechones cambian de dirección.
    n=308;t=np.linspace(0,1,14)[None,:]
    raiz_nuca=superficie(esf(r.uniform(149,211,n),r.uniform(-38,-13,n)),np.zeros(n))
    fase=r.uniform(0,2*pi,(n,1));radio=np.sqrt(r.random((n,1)))
    perfil=np.interp(t,[0,.15,.25,.52,.79,1],[.01,.010,.012,.022,.024,.010])*radio
    longitud=r.uniform(.073,.101,(n,1))
    s=paso(.14,1,t)
    dx=np.cos(fase)*perfil+.002*np.sin(9*t+fase)*s
    dy=.030+.024*s+.028*np.sin((t-.15)*3.35)+perfil*np.sin(fase)*s
    dz=-.041-longitud*((t-.15)/.85)**2+.009*np.sin(fase)*radio*(1-s)
    P=np.stack([dx,dy,dz+oz],2);P[:,0]=raiz_nuca
    capa('coleta',P[:196],.008,[0,1,2,3,4],np.array([0,.053,oz-.08]))
    hebras(P[196:300]);hebras(P[300:],'cana')
    a,b=np.meshgrid(np.arange(32)*2*pi/32,np.arange(8)*2*pi/8,indexing='ij')
    for y in [.027,.033]:
        radio=.013+.0036*np.cos(b)
        v=np.stack([radio*np.cos(a),y+.004*np.sin(b),oz-.041+radio*np.sin(a)],2)
        f=[(i*8+j,((i+1)%32)*8+j,((i+1)%32)*8+(j+1)%8,i*8+(j+1)%8) for i in range(32) for j in range(8)]
        pon('goma',v.reshape(-1,3),f,'goma',hueso=5)
    n=132;t=np.linspace(0,1,9)[None,:]
    az=r.choice([-1,1],(n,1))*r.uniform(39,125,(n,1))
    el=raiz(az)+r.uniform(-2,8,(n,1))
    P=superficie(esf(az,el),np.zeros_like(az))
    hebras(P+np.stack([np.sign(az)*(.013*np.sin(t*2.7)+.004*np.sin(8*t+az)*t),r.uniform(-.005,.046,(n,1))*t,-t*r.uniform(.012,.050,(n,1))],2),'ceja')
