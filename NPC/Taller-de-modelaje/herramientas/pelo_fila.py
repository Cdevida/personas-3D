"""Direcciones de crecimiento de la segunda pareja de la UIP."""
from melena import np,esf,u_,paso

def peina_fila(r,f,centro,raiz,superficie,capa,hebras):
    if getattr(f,"coleta_fila",False):
        from coleta_fila import peina
        return peina(r,centro,raiz,superficie,capa,hebras)
    if getattr(f,'corte_fila',None):
        from capas_fila import peina
        return peina(r,f,centro,raiz,superficie,capa,hebras)
    if f.barba:
        if getattr(f,'barba_veterano',False):hebras=canas_locales(hebras,r,centro)
        return rapado(r,raiz,superficie,capa,hebras)
    # Dos mantos independientes. Cada raíz está a su lado de la raya.
    for lado in (-1,1):
        for n,ancho,aire in [(207,.012,.008),(154,.005,.013),(95,.00055,.015)]:
            t=np.linspace(0,1,16)[None,:]
            u=t[...,None]
            a=r.uniform(.45,1.35,(n,1))*lado
            elev=r.uniform(39,112,(n,1))
            salida=esf(a,elev)
            salida[:,:,0]=lado*r.uniform(.004,.012,(n,1))
            altura=np.interp(elev,[39,78,112],[18,43,59])+r.normal(0,4,(n,1))
            medio=esf(lado*(58+elev*.56),altura)
            fin=esf(lado*r.uniform(173,180,(n,1)),r.uniform(-32,-22,(n,1)))
            d=(1-u)**2*salida+2*u*(1-u)*medio+u*u*fin
            p=superficie(d,aire*np.sin(t*np.pi)**.72)
            p[:,-1]=centro+[0,.115,-.058]
            if ancho<.001:hebras(p)
            else:capa('partido',p,ancho,[1,2,3,4])
        # Tiras desde la línea de nacimiento y pelillos de transición.
        a=lado*r.uniform(2,178,(240,1))
        t=np.linspace(0,1,16)[None,:]
        e=raiz(a)
        ang=a+(lado*177-a)*t**1.18
        elev=e*(1-t)-29*t+(54-.24*abs(a))*np.sin(t*np.pi)
        p=superficie(esf(ang,elev),r.uniform(.005,.011,a.shape)*np.sin(np.pi*t))
        p[:,-1]=centro+[0,.115,-.058]
        capa('recogido',p,.009,[1,2,3])
        a=lado*r.uniform(.8,92,(245,1))
        t=np.linspace(0,1,6)[None,:]
        e=raiz(a)-r.uniform(0,3,a.shape)
        hebras(superficie(esf(a+lado*t*r.uniform(4,17,a.shape),e+t*r.uniform(4,16,a.shape)),.002*np.sin(np.pi*t)))
    # Espiral de la nuca con la última vuelta recogida.
    t=np.linspace(0,1,24)[None,:]
    a=r.uniform(0,np.pi*2,(148,1))+5*t
    eje=centro+[0,.112,-.058]
    radio=np.sin(np.pi*t)**.66*r.uniform(.029,.039,(148,1))
    p=eje+np.stack([radio*np.cos(a),-.029*np.cos(t*np.pi)+.003*np.sin(a*3)-.015*t**8,.93*radio*np.sin(a)],2)
    p[:,0]=superficie(esf(r.uniform(164,196,148),r.uniform(-35,-18,148)),np.zeros(148))
    capa('moño',p[:106],.010,[1,2,3,4],eje)
    hebras(p[106:])

def rapado(r,raiz,superficie,capa,hebras):
    polo=u_(np.array([.14,.42,1.]))
    for cantidad,ancho in [(1360,.0021),(1660,.00078),(2570,0)]:
        a=r.uniform(-180,180,(cantidad,1))
        e=np.degrees(np.arcsin(r.uniform(np.sin(np.radians(raiz(a))),1)))
        t=np.linspace(0,1,4)[None,:]
        d=esf(a,e)
        tangente=u_(d*(d@polo)[...,None]-polo+.58*np.cross(polo,d))
        curva=u_(d+(r.uniform(.055,.126,(cantidad,1))*t)[...,None]*tangente)
        az=np.degrees(np.arctan2(curva[:,:,0],-curva[:,:,1]))
        el=np.maximum(np.degrees(np.arcsin(curva[:,:,2])),raiz(az)-1.5)
        p=superficie(esf(az,el),r.uniform(.002,.0048,(cantidad,1))*np.sin(t*2.1))
        if ancho:capa('onda',p,ancho,[1,2,3,4])
        else:hebras(p,'brillo')

def canas_locales(hebras,r,centro):
    """Seleccionar hebras enteras por la altura y la distancia a la sien."""
    def distribuye(p,material):
        x,y,h=(p[:,0]-centro).T
        sien=paso(.044,.067,abs(x))*paso(.067,.019,h)*paso(.066,.024,y)
        gris=r.random(len(p))<.08+.68*sien
        hebras(p[~gris],material)
        hebras(p[gris],'cana')
    return distribuye

def canas_juego(piezas,oz):
    """El pigmento de los mechones encanece en las patillas, con variación entre raíces."""
    for z in piezas:
        if z['n']!='pelo_onda' or z.get('col') is None:continue
        x,y,h=z['v'].T
        sien=paso(.041,.068,abs(x))*paso(.076,.021,h-oz)*paso(.045,-.032,y)
        z['col']=z['col']+sien[:,None]*[.24,.25,.27]
