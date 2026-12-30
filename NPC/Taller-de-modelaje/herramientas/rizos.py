"""Bucles de sección variable en el marco local de cada raíz."""
import sys
from melena import np,u_,esf,paso,pi

def rizado(r,centro,raiz,superficie,capa,hebras):
    def haz(P,ancho,nombre):
        # Desfase suave de las hebras de un rizo a lo largo de la hélice.
        n,m=P.shape[:2]
        t=np.linspace(0,1,m)[None,:,None]
        normal=u_(P-centro)
        lateral=u_(np.cross(np.gradient(P,axis=1),normal))
        capa(nombre,P,ancho,[1,2,3,4])
        fase=r.uniform(0,2*pi,(n,1,1))+t*5
        for k in (-1,1):
            desfase=(lateral*np.cos(fase)+normal*np.sin(fase))*k
            fino=P+desfase*np.sin(t*2.35)*r.uniform(.0012,.0038,(n,1,1))
            if k==1:capa(nombre,fino,ancho*.47,[3,4,5])
            else:hebras(fino)
        hebras(P+normal*r.uniform(.001,.004,(n,1,1))*np.sin(t*2.4),'ceja')
    # El flequillo describe una vuelta de radio decreciente hacia la frente.
    prueba='bucle' in sys.argv
    n=6 if prueba else 41
    az=np.linspace(-12,10,n)[:,None] if prueba else r.uniform(-49,49,(n,1))
    el=raiz(az)+r.uniform(0,12,(n,1))
    t=np.linspace(0,1,22)[None,:]
    raiz_frente=superficie(esf(az,el),az*0)
    # Bucle de caída. La punta rodea el eje hacia arriba, sin acabar en un pico.
    lado=r.choice([-1,1],(n,1))
    radio=r.uniform(.006,.010,(n,1))
    giro=paso(.19,1,t)*r.uniform(4.5,6.45,(n,1))
    caida=r.uniform(.013,.025,(n,1))-.010*paso(22,48,abs(az))
    lateral=lado*radio*np.sin(giro)+r.uniform(-.010,.010,(n,1))*t
    alto=-caida*paso(.03,.78,t)+radio*(np.cos(giro)-1)
    salida=(.022+.011*paso(30,49,el))*np.sin(t*2.35)+.004*t
    d=np.radians(az)
    P=raiz_frente+np.stack([lateral*np.cos(d)+salida*np.sin(d),lateral*np.sin(d)-salida*np.cos(d),alto],2)
    haz(P,.0033,'bucle frontal')
    if prueba:return
    # Remolino y rizo sobre la bóveda. Un eje radial y dos ejes tangentes
    # permiten variar la inclinación sin orientar los bucles hacia la cámara.
    for n,m,base in [(755,7,True),(251,16,False)]:
        az=r.uniform(-180,180,(n,1))
        lim=raiz(az)
        el=np.degrees(np.arcsin(r.uniform(np.sin(np.radians(lim)),1)))
        if base:el[:130]=lim[:130]+r.uniform(0,8,(130,1))
        else:el[:79]=r.uniform(38,89,(79,1))
        t=np.linspace(0,1,m)[None,:]
        alto=paso(0,52,el)
        normal=esf(az,el)
        polo=u_(np.array([.12,.35,1.]))
        avance=u_(normal*(normal@polo)[...,None]-polo+.72*np.cross(polo,normal))
        lado=np.cross(normal,avance)
        fase=r.uniform(0,2*pi,(n,1))
        giro=fase+r.choice([-1,1],(n,1))*t*r.uniform(3.1,5.2 if base else 7.1,(n,1))
        radio=(.003+.007*alto)*r.uniform(.67,1.23,(n,1))*paso(0,.35,t)
        if base:radio*=.61
        largo=(.036+.016*alto)*r.uniform(.66,1.27,(n,1))
        a=largo*t+radio*np.cos(giro)
        b=radio*np.sin(giro)
        dir=u_(normal+(a[...,None]*avance+b[...,None]*lado)/.09)
        angulo=np.degrees(np.arctan2(dir[...,0],-dir[...,1]))
        altura=np.maximum(np.degrees(np.arcsin(dir[...,2])),raiz(angulo)-2)
        altura[:,0]=el[:,0]
        aire=(.008+.010*alto if base else .010+.014*alto)*r.uniform(.65,1.16,(n,1))
        h=aire*np.sin(t*r.uniform(1.95,2.95,(n,1)))+radio*.25*np.sin(giro+.6)
        h*=1-.76*paso(-10,-41,altura)
        P=superficie(esf(angulo,altura),h)
        P[:,1:-1]=.20*P[:,:-2]+.6*P[:,1:-1]+.20*P[:,2:]
        if base:capa('ondas interiores',P,.015,[0,1,2])
        else:haz(P,.0046,'rizo')
    # Cerrar el remolino con arcos que parten de su propio centro.
    n=62;t=np.linspace(0,1,11)[None,:]
    az=np.linspace(0,360,n)[:,None]
    origen=u_(np.array([.04,.45,1.]))
    eje=u_(np.cross(origen,esf(az,az*0)))
    fase=r.uniform(0,2*pi,(n,1))
    curva=origen+eje*((t-.47)*1.07)[...,None]+np.cross(origen,eje)*(.11*np.sin(t*pi*1.6+fase))[...,None]
    P=superficie(curva,r.uniform(.011,.024,(n,1))*np.sin(t*2.7))
    capa('remolino',P,.009,[2,3,4])
    # Arcos cruzados sobre la nuca, más cortos en el borde y sin línea de corte.
    n=121;t=np.linspace(0,1,7)[None,:]
    az=r.uniform(117,243,(n,1))
    el=r.uniform(-18,26,(n,1))
    giro=t*r.choice([-1,1],(n,1))*r.uniform(8,24,(n,1))
    P=superficie(esf(az+giro,el-17*t+4*np.sin(5*t)-9*t*paso(19,-17,el)*paso(43,15,abs(az-180))),r.uniform(.005,.011,(n,1))*np.sin(t*2.7))
    capa('nuca',P,.011,[1,2,3])

def ondulado(r,centro,raiz,superficie,capa,hebras,sup):
    """Ondas de raíz corta y flequillo curvado sobre la frente."""
    from campana import plata
    def oscuras(p,material=None):
        hebras(p,'brillo')
    def cubierta(nombre,p,ancho,tipos):
        if nombre=='frontal':ancho=.004
        if nombre=='onda':
            t=np.linspace(0,1,p.shape[1])[None,:,None]
            alto=paso(.014,.064,p[:,0:1,2:3]-centro[2])
            p=p+u_(p-centro)*alto*np.sin(t*pi)*.006
        capa(nombre,p,ancho,tipos)
    plata(r,centro,raiz,superficie,cubierta,oscuras,sup)
    # Ondas en grupos de distinta longitud que se entrecruzan al volver sobre la frente.
    n=380
    t=np.linspace(0,1,14)[None,:]
    az=r.uniform(-55,55,(n,1))
    el=raiz(az)+r.uniform(1,26,(n,1))
    fase=az*.23+r.normal(0,.35,(n,1))
    giro=paso(59,25,abs(az))
    largo=r.uniform(12,30,(n,1))
    a=az+(9+12*np.cos(fase))*t+7*np.sin(t*5+fase)*np.sin(pi*t)
    e=el+(largo*np.sin(3.55*t)+3*np.sin(t*7+fase)*t)*(.35+.65*giro)
    aire=r.uniform(.010,.024,(n,1))*(.50+.55*giro)*np.sin(pi*t*.94)
    bajos=(np.arange(n)[:,None]%2==0)*giro
    e-=bajos*(11+4*np.sin(fase))*np.sin(t*2.35)**2
    a+=bajos*(23*t**2-4*np.sin(t*pi))
    aire+=bajos*.009*t**2
    p=superficie(esf(a,e),aire)
    p[:,:,0]+=.009*np.sin(t*pi)*np.sin(fase+t*3)
    p[:,:,2]+=.004*np.sin(2*pi*t)*giro
    p[:,1:-1]=.24*p[:,:-2]+.52*p[:,1:-1]+.24*p[:,2:]
    capa('flequillo',p[:260],.0035,[3,4,5,6])
    hebras(p[260:])
