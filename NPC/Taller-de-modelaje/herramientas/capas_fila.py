"""Guías cortas desde el cuero cabelludo para la fila UIP."""
from melena import np,esf,paso
from uniforme import piezas

def peina(r,f,centro,raiz,superficie,capa,hebras):
    if f.corte_fila=='rizos':
        return rizado(r,centro,raiz,superficie,capa,hebras)
    # La raya empieza a la izquierda de la persona. Las capas de nuca se abren al final.
    for n,m,ancho,aire,tipo in [(517,13,.012,.013,'base'),(353,14,.006,.022,'onda'),(206,13,.00067,.023,'finos')]:
        t=np.linspace(0,1,m)[None,:]
        a=r.uniform(12,180,(n,1))*r.choice([-1,1],(n,1))
        e=raiz(a)
        inicio=e+(87-e)*r.uniform(.04,1,(n,1))
        u=a+np.sign(a)*t*(32+8*np.sin(3*t))*paso(180,123,abs(a))
        fin=np.interp(abs(a),[12,37,60,78,98,118,144,180],[25,10,4,0,-18,-34,-43,-48])
        h=inicio+(fin-inicio)*t+r.normal(0,4,(n,1))*t+5*np.sin(t*3)
        vuelo=aire*np.sin(t*2.7)*r.uniform(.61,1.26,(n,1))+.012*t**5
        u+=7*np.sin(t*7+a*.08)*t
        h+=4*np.cos(5*t+a*.12)*t
        p=superficie(esf(u,h),vuelo)
        p[:,:,2]-=t**3*(.006+r.uniform(.001,.015,(n,1)))
        capa(tipo,p,ancho,[0,1,2,3])
        if tipo=='onda':hebras(p[::3]+(p[::3]-centro)*.025*t[...,None])
    # Flequillo de trayectorias diagonales; las puntas largas rebasan la sien derecha.
    for n,ancho,aire in [(263,.009,.016),(173,.0035,.022),(99,.00063,.023)]:
        t=np.linspace(0,1,16)[None,:]
        fase=r.uniform(0,1,(n,1))
        a=21+r.normal(0,5,(n,1))
        e=36+fase*43+r.normal(0,3,(n,1))
        u=a-(68+fase*43+r.normal(0,8,(n,1)))*t
        h=e*(1-t)+(fase*16-10+r.normal(0,4,(n,1)))*t+6*np.sin(t*3.8)
        p=superficie(esf(u,h),aire*r.uniform(.74,1.22,(n,1))*np.sin(t*2.68))
        p[:,:,2]-=.009*t**3
        capa('partido',p,ancho,[1,2,3,4])
        piezas[-1]['col'].reshape(n,-1,3)[::7] *= 1.24
        if ancho<.001:hebras(p)


def rizado(r,centro,raiz,superficie,capa,hebras):
    """Espirales de Yunes extendidas al contorno completo, también en las patillas."""
    from melena import u_
    for n,m,ancho,nombre in [(644,14,.009,'base'),(434,15,.0048,'rizos'),(205,13,.00071,'espiral')]:
        a=r.uniform(-180,180,(n,1))
        piso=raiz(a)
        e=np.degrees(np.arcsin(r.uniform(np.sin(np.radians(piso)),1)))
        e[:n//5]=piso[:n//5]+r.uniform(0,8,(n//5,1))
        t=np.linspace(0,1,m)[None,:]
        d=esf(a,e)
        p=superficie(d,np.zeros_like(e))
        delante=paso(62,23,abs(a))*paso(66,38,e)
        eje=u_(d+[0,-.18,.16]-delante[...,None]*[0,0,1.03])
        b=u_(np.cross(eje,[0,0,1]))
        c=np.cross(eje,b)
        giro=r.uniform(0,6.28,(n,1))+t*r.uniform(7.9,10.9,(n,1))*r.choice([-1,1],(n,1))
        radio=r.uniform(.006,.010,(n,1))*paso(0,.27,t)*(1-.26*t)
        largo=r.uniform(.014,.022,(n,1))*(.72+.28*paso(16,54,e)+.19*delante)
        curva=p+eje*(t*largo)[...,None]+(np.cos(giro)[...,None]*b+np.sin(giro)[...,None]*c)*radio[...,None]
        curva+=d*(.004*np.sin(2.9*t))[...,None]
        curva[:,:,2]-=t**2*(.004+.005*delante)
        capa(nombre,curva,ancho*r.uniform(.76,1.18,n),[1,2,3,4])
        if nombre=='rizos':hebras(curva[::2]+d[::2]*.0017*t[...,None])
    # Cerrar la nuca con raíces intercaladas, alternando la dirección del rizo en la coronilla.
    n=630
    t=np.linspace(0,1,10)[None,:]
    a=r.uniform(65,180,(n,1))*r.choice([-1,1],(n,1))
    e=r.uniform(0,1,(n,1))
    e=raiz(a)+7+(80-raiz(a))*e
    fase=r.uniform(0,6.28,(n,1))
    u=a+np.sin(6.5*t+fase)*7*t
    p=superficie(esf(u,e-t*10+5*np.cos(6.5*t+fase)),np.sin(t*2.7)*r.uniform(.005,.014,(n,1)))
    capa('base',p,.010,[0,1,2])
