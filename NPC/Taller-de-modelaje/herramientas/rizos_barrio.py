"""Bucles y ondas desde folículos distribuidos sobre el cuero cabelludo de HM08."""
from melena import np,esf,paso,u_

def afro(r,raiz,superficie,capa,hebras,centro):
    # La espiral de la punta se desarrolla en el plano tangente de la copa.
    for n,m,ancho,tipo in [(770,9,.0086,[0,1,2]),(1110,17,.00255,[2,3,4,5])]:
        a=r.uniform(-180,180,(n,1))
        borde=raiz(a)+2.5*np.sin(.43*a)+1.4*np.sin(.81*a)
        e=np.degrees(np.arcsin(r.uniform(np.sin(np.radians(borde)),1)))
        e[:n//6]=borde[:n//6]+r.uniform(0,8,(n//6,1))
        frente=paso(66,19,abs(a))*paso(69,37,e)
        nuca=paso(96,143,abs(a))
        sien=paso(51,85,abs(a))*paso(147,112,abs(a))*paso(43,0,e)
        d=esf(a,e)
        p=superficie(d,np.zeros_like(e))
        t=np.linspace(0,1,m)[None,:]
        # Redistribuir las puntas alrededor de la oreja dejando la raíz sobre su folículo.
        a1=a+r.normal(0,5,(n,1))
        e1=e-17*sien-10*nuca*paso(45,-25,e)-7*frente
        d1=esf(a1,e1)
        b=u_(np.cross(d1,[.1,0,1]))
        c=np.cross(d1,b)
        fase=r.uniform(0,6.28,(n,1))
        giro=fase+t*r.uniform(11,14,(n,1))*r.choice([-1,1],(n,1))
        radio=r.uniform(.0034,.0055,(n,1))*paso(0,.27,t)
        avance=paso(0,.50,t)
        k=r.uniform(.935,1.045,(n,1))-.105*(m==9)
        destino=centro+d1*[.119,.132,.128]*k[...,None]
        destino[:,:,1]+=.011
        destino[:,:,2]-=.009*sien+.005*frente
        curva=p+(destino-p)*avance[...,None]+(np.cos(giro)[...,None]*b+np.sin(giro)[...,None]*c)*radio[...,None]
        curva+=d1*(.004*np.sin(giro*1.1)*t)[...,None]
        curva+=b*(r.uniform(-.020,.020,(n,1))*t)[...,None]
        if m==9:
            ang=a1+np.sign(a)*(t-.42)*28+2*np.sin(giro)*t
            alto=e1+3*np.cos(giro)*t+7*(.55-t)
            objetivo=centro+[0,.011,0]+esf(ang,alto)*[.113,.121,.117]
            curva=p+(objetivo-p)*paso(0,.34,t)[...,None]+d1*(.004*np.sin(giro)*t)[...,None]
        capa('bucle',curva,ancho*r.uniform(.69,1.19,n),tipo)
        if m==17:
            i=r.choice(n,175,replace=False)
            hebras(curva[i]+d[i]*t[...,None]*r.uniform(.001,.006,(len(i),1,1)),'brillo')

def platino(r,superficie,capa,hebras):
    # La onda cae hacia su derecha. En la coronilla los mechones cambian de dirección.
    for n,m,ancho,aire,tipo in [(654,13,.009,.014,[0,1,2]),(965,16,.0036,.026,[2,3,4,5])]:
        a=r.uniform(-180,180,(n,1))
        piso=np.interp(abs(a),[0,28,55,89,145,180],[36,36,32,28,16,13])
        e=np.degrees(np.arcsin(r.uniform(np.sin(np.radians(piso)),1)))
        t=np.linspace(0,1,m)[None,:]
        d=esf(a,e)
        nuca=paso(105,154,abs(a))*paso(69,24,e)
        frente=paso(78,30,abs(a))*paso(73,36,e)
        lado=paso(47,76,abs(a))*paso(146,111,abs(a))*paso(70,32,e)
        fase=12*d[:,:,0]+17*d[:,:,1]+r.normal(0,.27,(n,1))
        largo=r.uniform(.76,1.12,(n,1))*(1-.41*lado-.24*nuca)
        avance=largo*t
        onda=np.sin(fase+avance*7)-np.sin(fase)
        u=np.broadcast_to(d,(n,m,3)).copy()
        u[:,:,0]+=-.45*avance+.152*onda+.21*nuca*t+.24*frente*t
        u[:,:,1]+=(-.62+.93*nuca+.83*lado)*avance
        u[:,:,2]-=avance**2*(.28*frente+.90*nuca+.21*lado)
        k=aire*r.uniform(.69,1.21,(n,1))*(1-.35*lado-.61*nuca)
        altura=k*np.sin(2.82*t)*(1+.38*onda)+.003*t
        p=superficie(u_(u),altura)
        capa('tupé',p,ancho*r.uniform(.67,1.1,n)*(1+.65*nuca[:,0]),tipo)
        if m==16:
            i=r.choice(n,175,replace=False)
            hebras(p[i]+d[i]*np.sin(t*2.7)[...,None]*.002,'brillo')
