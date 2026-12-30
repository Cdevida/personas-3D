"""Guías de las dos agentes. Metros en el espacio del estudio HM08."""
import numpy as np
from melena import esf as esfera,u_ as unidad,paso
from uniforme import pon,piezas

def peina(r,f,centro,raiz,superficie,capa,hebras):
    trenza=f.corte_ab=='trenza'
    for nombre,n,m,ancho in [('base',590,9,.021),('capa',350,8,.014),('nacimiento',230,6,.003)]:
        t=np.linspace(0,1,m)[None,:]
        a=(np.arange(n)[:,None]*137.508+r.uniform(-4,4,(n,1)))%360-180
        b=raiz(a)
        e=b+r.uniform(-1,2,(n,1)) if nombre=='nacimiento' else np.degrees(np.arcsin(1-r.random((n,1))**.81*(1-np.sin(np.radians(b)))))
        d=esfera(a,e)
        if trenza:
            # Las raíces de sien, coronilla y nuca se incorporan a alturas diferentes.
            ang=np.clip(np.degrees(np.arctan2(d[...,2],-d[...,1]))%360,39,232)
            ang=np.where((e<0)&(abs(a)<90),84,ang)
            fin=esfera(np.zeros_like(a),np.minimum(229,ang+r.uniform(20,52,(n,1))))
            u=t*r.uniform(.84,1,(n,1))
            salida=(.004 if nombre=='base' else .007)*np.sin(u*2.7)+.001
            p=superficie(unidad(d*(1-u[...,None])+fin*u[...,None]),salida)
        else:
            alto=paso(21,51,e)*paso(162,75,abs(a))
            u=t*r.uniform(.75,1.15,(n,1))
            giro=r.normal(0,.45,(n,1))
            sentido=unidad(np.array([0,.1,-1])+(alto[...,None]*np.stack([-1+giro,.32+giro,1.62+giro],2)))
            guia=unidad(d+sentido*(u*(.20+.21*alto))[...,None])
            p=superficie(guia,(.003+alto*.009)*np.sin(2.4*u)+u*(.004+.013*alto)+.0004)
            p[:,:,0]+=alto*.004*np.sin(u*5)
        capa(nombre,p,ancho*r.uniform(.74,1.14,n),[0,1,2,3] if nombre=='base' else [3,4,5,6])
        if not trenza:plata(piezas[-1],nombre,a,e,t,r)
        if nombre!='base':
            h=p+r.normal(0,.0016,(n,1,3))*t[...,None]
            if trenza:
                hebras(h+d*(.004*np.sin(t*np.pi))[...,None])
            else:
                h+=d*(.005*np.sin(t*2.35))[...,None]
                gris=r.random(n)<(.13+.60*paso(34,8,e[:,0]))
                hebras(h[gris],'cana')
                hebras(h[~gris])
    if trenza:trenzado(centro,superficie,capa,hebras,r)
    else:sienes(r,raiz,superficie,hebras)

def trenzado(centro,superficie,capa,hebras,r):
    # Tres cabos de sección oval recorren un ocho desfasados un tercio de vuelta.
    t=np.linspace(0,1,97)
    ang=np.interp(t,[0,.82,1],[54,217,217])
    d=esfera(ang*0,ang)
    eje=superficie(d,.001+.004*paso(.26,.55,t))
    cola=paso(.77,.90,t)
    eje[:,1]+=cola*.012
    eje[:,2]-=np.maximum(0,t-.82)*.32
    N=unidad(np.cross([1,0,0],np.gradient(eje,axis=0)))
    radio=np.interp(t,[0,.14,.56,.77,.91,.94,1],[.001,.005,.008,.006,.003,.0035,.0001])
    for j in range(3):
        fase=2*np.pi*(3.28*t+j/3)
        p=eje+radio[:,None]*((1.36*np.sin(fase))[:,None]*[1,0,0]+(.69*np.sin(2*fase)+.6)[:,None]*N)
        tang=unidad(np.gradient(p,axis=0))
        B=unidad(np.cross(tang,N))
        H=np.cross(B,tang)
        v,caras,uv,norm=tubo(p,B,H,radio,8)
        pon('cabo',v,caras,'mechon_f',uv,hueso=5,nor=norm,col=np.tile([1.,1.,1.],(len(v),1)))
    # Soltar los extremos a partir de la ligadura, con largos independientes.
    u=np.linspace(0,1,6)[None,:,None]
    punta=eje[90]+r.normal(0,.0027,(98,1,3))+u*r.uniform(-1,1,(98,1,3))*[.009,.004,.004]
    punta[:,:,2]-=u[:,:,0]*r.uniform(.019,.032,(98,1))
    capa('punta',punta,.004,[2,3,4])
    hebras(punta)
    i=np.arange(86,91)
    v,caras,_,_=tubo(eje[i],np.tile([1,0,0],(5,1)),N[i],np.array([.008,.009,.008,.009,.008]),14)
    pon('goma',v,caras,'goma',hueso=5)

def tubo(p,B,H,radio,k):
    a=np.arange(k)*2*np.pi/k
    normal=B[:,None]*np.cos(a)[:,None]+H[:,None]*np.sin(a)[:,None]
    v=p[:,None]+normal*radio[:,None,None]
    i=np.arange(len(p)-1)[:,None]*k+np.arange(k)
    j=i+1-(i%k==k-1)*k
    caras=np.stack([i,i+k,j+k,j],2).reshape(-1,4)
    uv=np.empty((len(caras),4,2))
    uv[:,:,0]=.018+((i.ravel()%k)[:,None]+[0,0,1,1])*.085/k
    uv[:,:,1]=.90-.78*(caras//k)/(len(p)-1)
    return v.reshape(-1,3),caras,uv.reshape(-1,2),normal.reshape(-1,3)[caras.ravel()]

def bajo_casco(v,delta,oz):
    """Comprimir la corona dentro de la calota. Dejar libres patillas y nuca."""
    origen=np.array([0.,-.043,oz])
    q=v+delta-origen
    radio=np.linalg.norm(q/[.101,.118,.115],axis=1)
    peso=paso(-.019,.032,q[:,2])
    return delta-q*(peso*np.maximum(0,1-1/np.maximum(.01,radio)))[:,None]

def sienes(r,raiz,superficie,hebras):
    # Hebras plateadas en el lateral a partir del nacimiento real, con patilla por delante de la oreja.
    n=680
    a=r.uniform(53,175,(n,1))*r.choice([-1,1],(n,1))
    e=raiz(a)+r.uniform(0,29,(n,1))
    t=np.linspace(0,1,6)[None,:]
    patilla=paso(80,68,abs(a))*paso(20,7,e)
    az=a+np.sign(a)*t*(r.uniform(3,14,(n,1))*(1-patilla)-4*patilla)
    el=e-t*(r.uniform(2,8,(n,1))+8*patilla)
    p=superficie(esfera(az,el),.0004+r.uniform(.004,.011,(n,1))*np.sin(t*2.35))
    gris=r.random(n)<np.where(a[:,0]<0,.76,.58)
    hebras(p[gris],'cana')
    hebras(p[~gris])

def plata(z,nombre,a,e,t,r):
    """UV por densidad en el atlas de ondas de pelo_laminas. V se invierte al exportar."""
    n=len(a)
    k=['base','capa','nacimiento'].index(nombre)
    uv=np.empty((n,t.size,2,2))
    uv[...,0]=(r.integers(4,size=(n,1,1))+.5+r.choice([-1,1],(n,1,1))*[.49,-.49])/4
    uv[...,1]=1-(k*1.33+.025+1.29*t[...,None])/4
    z['uv']=uv.reshape(-1,2)[np.asarray(z['f']).ravel()]
    sien=paso(45,74,abs(a))*paso(49,12,e)
    cana=r.random((n,1))<.055+.42*sien
    base=(.047+.145*sien+.48*cana)*r.uniform(.58,1.24,(n,1))
    tono=base[:,:,None]*np.array([1.,.92,.91])*(.65+.35*t[...,None])
    z['col']=np.repeat(tono.reshape(-1,3),2,axis=0)
