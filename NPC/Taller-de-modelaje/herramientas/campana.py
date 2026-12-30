"""Peinados de campaña. Coordenadas en el sistema nativo HM08."""
from melena import np,pi,paso,esf,u_

def pulido(r,centro,raiz,superficie,capa,hebras,central=False):
    # Las guías salen del nacimiento y se reúnen tras la oreja.
    for n,m,aire,ancho,tipos in [(230,16,.003,.017,[0,1,2]),(186,16,.011,.010,[2,3,4]),(131,16,.014,.0038,[4,5,6])]:
        az=r.uniform(-179,179,(n,1))
        t=np.linspace(0,1,m)[None,:];T=t[...,None]
        lado=np.where(az<(0 if central else 14),-1,1)
        ini=esf(az,raiz(az)+3)
        medio=esf(lado*93,np.interp(abs(az),[0,35,60,85,110,140,180],[89,60,31,20,1,-29,-29])+r.normal(0,2,(n,1)))
        medio[:,:,0]=np.where(abs(az)<36,np.sin(np.radians(az))+r.normal(0,.06,(n,1)),medio[:,:,0])
        fin=esf(lado*177,-28+r.normal(0,3,(n,1)))
        camino=(1-T)**2*ini+2*T*(1-T)*medio+T**2*fin
        P=superficie(camino,(aire+r.uniform(-.001,.001,(n,1)))*paso(0,.17,t)*(1+.29*np.sin(pi*t*2))+.0019*np.sin(t*9+az)*np.sin(pi*t))
        capa('recogido',P,ancho,tipos)
        hebras(P[:54]+u_(P[:54]-centro)*.001*T)
    # Raya corta desplazada hacia la izquierda de Pilar.
    n=232;t=np.linspace(0,1,16)[None,:];T=t[...,None]
    inicio=np.radians(r.uniform(44,119,(n,1)))
    lado=r.choice([-1,1],(n,1))
    d0=u_(np.stack([r.normal(0 if central else .232,.012,(n,1)),-np.cos(inicio),np.sin(inicio)],2))
    d1=esf(lado*r.uniform(68,118,(n,1)),r.uniform(32,66,(n,1)))
    d2=esf(lado*r.uniform(163,179,(n,1)),r.uniform(-31,-22,(n,1)))
    P=superficie(d0*(1-T)**2+2*d1*T*(1-T)+d2*T**2,paso(0,.18,t)*r.uniform(.013,.020,(n,1))*(1-.64*t*t))
    capa('partido',P[:144],.006,[2,3,4,5])
    hebras(P[144:]+u_(P[144:]-centro)*.001*np.sin(T*pi))
    # Hebras exteriores que recorren la sien hasta la goma del moño.
    n=160;t=np.linspace(0,1,9)[None,:];T=t[...,None]
    az=r.choice([-1,1],(n,1))*r.uniform(54,131,(n,1))
    ini=esf(az,raiz(az)+r.uniform(0,30,(n,1)))
    medio=esf(np.sign(az)*127,r.uniform(-7,40,(n,1)))
    fin=esf(np.sign(az)*177,r.uniform(-37,-24,(n,1)))
    d=ini*(1-T)**2+2*medio*T*(1-T)+fin*T**2
    P=superficie(d,r.uniform(.011,.019,(n,1))*np.sin(pi*t)**.68)
    capa('convergencia',P[:72],.004,[3,4,5])
    hebras(P[72:])
    # Recogido en espiral con las puntas metidas en el centro.
    n=174;t=np.linspace(0,1,24)[None,:]
    inicio=superficie(esf(r.uniform(158,202,n),r.uniform(-35,-16,n)),np.zeros(n))
    eje=np.array([0,.045,centro[2]-.055])
    fase=r.uniform(0,2*pi,(n,1))
    a=fase+4.3*t+.13*np.sin(7*t+fase)
    radio=np.sin(pi*t)**.68*r.uniform(.030,.039,(n,1))*(1+.085*np.sin(3*a+5*t))
    fondo=-.029*np.cos(t*pi)-.011*t**8+.002*np.sin(2*a)
    P=eje+np.stack([radio*np.cos(a),fondo,.91*radio*np.sin(a)],2)
    P[:,0]=inicio
    capa('moño',P[:115],.012,[1,2,3,4],eje)
    hebras(P[115:]+.003*u_(P[115:]-eje)*np.sin(pi*t[...,None]))
    n=388;t=np.linspace(0,1,7)[None,:]
    az=r.uniform(-180,180,(n,1));az[:240]=r.uniform(-79,79,(240,1));el=raiz(az)-r.uniform(1,6,(n,1))
    hebras(superficie(esf(az+np.where(az<(0 if central else 14),-1,1)*t*12,el+t*r.uniform(6,22,(n,1))),r.uniform(.006,.019,(n,1))*np.sin(t*2.7)))

    # Cabellos de transición en sienes y nuca. La raíz permanece en el cuero cabelludo.
    n=175;t=np.linspace(0,1,7)[None,:]
    az=r.choice([-1,1],(n,1))*r.uniform(50,173,(n,1))
    el=raiz(az)+r.uniform(0,9,(n,1))
    onda=.003*(np.sin(8*t+az)-np.sin(az))
    d=superficie(esf(az+np.sign(az)*t*9,el-t*r.uniform(4,17,(n,1))),.004*np.sin(t*pi))
    d[:,:,0]+=np.sign(az)*(.008*np.sin(2.6*t)+onda*t)
    d[:,:,1]+=t*r.uniform(-.005,.014,(n,1))
    hebras(d)

def bajo_casco(objetos,x,oz):
    """Recoge la copa sobre el cuero cabelludo y deja libres la nuca y las patillas."""
    from cuerpo import Sup,FC
    superficie=Sup(x,FC)
    for o in objetos:
        if o.type!='MESH' or o.active_material.name not in ('mechon','cana','brillo','ceja'):continue
        if o.name.startswith(('cejas','barba','moño')):continue
        v=np.array([p.co[:] for p in o.data.vertices])
        altura=v[:,2]-oz
        peso=paso(-.022,.008,altura-.25*np.maximum(-v[:,1]-.061,0))
        if not peso.any():continue
        d,h,n=superficie.dist(v)
        destino=v-(peso*np.maximum(0,d-.002))[:,None]*n
        o.shape_key_add(name='Libre')
        clave=o.shape_key_add(name='Casco')
        clave.data.foreach_set('co',destino.astype('f').ravel())

def plata(r,centro,raiz,superficie,capa,hebras,sup):
    # Dos capas con onda aplanada hacia la coronilla y remolino posterior.
    for n,m,ancho,aire in [(635,7,.014,.004),(540,8,.003,.008),(480,8,0,.011)]:
        t=np.linspace(0,1,m)[None,:]
        az=r.uniform(-180,180,(n,1))
        lim=raiz(az)
        el=np.degrees(np.arcsin(r.uniform(np.sin(np.radians(lim)),1)))
        el[:n//3]=lim[:n//3]+r.uniform(-1,6,(n//3,1))
        # Las tiras anchas empiezan detrás de las raíces finas.
        el+=paso(105,65,abs(az))*(10 if ancho>.005 else 7 if ancho else 2)
        d=esf(az,el)
        alto=paso(10,55,el)
        frontal=paso(100,23,abs(az))
        # Peine tangente al cráneo. Hacia atrás en las sienes y hacia abajo en la nuca.
        posterior=paso(.02,.84,d[:,:,1])
        flujo=np.stack([-.46*frontal+.08*np.cos(az*.09),1-.91*posterior,.35*frontal-.17-1.10*posterior],2)
        sentido=u_(flujo-(flujo*d).sum(2,keepdims=True)*d)
        largo=r.uniform(.41,.70,(n,1))*(.64+.39*alto+.34*frontal)
        fase=az*.13+el*.15
        giro=(.011+.012*alto)*(np.sin(6*t+fase)-np.sin(fase))
        D=d+(largo*t)[...,None]*sentido+giro[...,None]*np.cross(d,sentido)
        altura=(aire+r.uniform(-.002,.002,(n,1)))*(.47+.5*alto+.34*frontal)*np.sin(pi*t*.98)*(1-.48*posterior)
        # Acabar dentro del nacimiento en la nuca, sin puntas recortadas.
        azimut=np.degrees(np.arctan2(D[:,:,0],-D[:,:,1]))
        elevacion=np.degrees(np.arctan2(D[:,:,2],np.hypot(D[:,:,0],D[:,:,1])))
        limite=np.interp(abs(azimut),[0,90,110,130,155,180],[-80,-25,-12,-29,-38,-41])
        P=superficie(esf(azimut,np.maximum(elevacion,limite)),altura)
        # Ocultar la terminación de los mechones posteriores en el pelo corto.
        P-=u_(P-centro)*(.005*posterior*t**3)[...,None]
        if ancho:
            capa('onda',P,ancho,[1,2,3] if ancho>.005 else [3,4,5,6])
        else:
            hebras(P[:405],'cana')
            hebras(P[405:],'brillo')
    # Ondas frontales con arranque fino, dejando las entradas.
    n=410;t=np.linspace(0,1,10)[None,:]
    az=r.uniform(-68,68,(n,1));el=raiz(az)+r.uniform(-1,6,(n,1))
    el[:175]+=5
    # Entrada corta y tupé curvado al lado, con una sola dirección en toda la capa.
    giro=paso(49,20,abs(az))
    a=az-22*t*giro+np.sign(az)*(1-giro)*t*36
    e=el+t*r.uniform(44,68,(n,1))*(.51+.49*giro)
    P=superficie(esf(a,e),r.uniform(.008,.015,(n,1))*np.sin(t*pi*.98))
    P[:,:,0]-=giro*(.015*np.sin(t*pi)+.003*np.sin(2*t*pi))
    P[:,:,1]+=.008*np.sin(t*pi)
    P[:,:,2]+=.006*np.sin(t*pi*1.6)*giro
    capa('frontal',P[:175],.0032,[3,4,5,6])
    hebras(P[175:380],'cana')
    hebras(P[380:])
    # Desde la coronilla hasta el borde de la nuca. La modulación rompe los surcos paralelos.
    n=185;t=np.linspace(0,1,7)[None,:]
    az=np.linspace(105,255,n)[:,None]
    a=az+(13*np.cos(az*.063)+6*np.sin(7*t+az*.11))*np.sin(pi*t)
    e=(1-t)*r.uniform(48,76,(n,1))+t*(raiz(np.where(az>180,az-360,az))+r.uniform(-1,5,(n,1)))
    P=superficie(esf(a,e),r.uniform(.0015,.0035,(n,1))*np.sin(pi*t*.96))
    capa('nuca',P,.008,[2,3,4])
    # El rayo polar salta del temporal al pabellón. Interpolar desde la piel superior.
    for lado in (-1,1):
        n=163;t=np.linspace(0,1,6)[None,:]
        y=r.uniform(-.090,-.017,(n,1))
        z=r.uniform(.022,.048,(n,1))
        y[:46,0]=np.linspace(-.073,-.019,46)
        z[:46,0]=r.uniform(.039,.052,46)
        inicio=np.array([sup.rayo([lado*.16,b,centro[2]-.012+c],[-lado,0,0])[0] for b,c in zip(y[:,0],z[:,0])])
        y=y+t*r.uniform(.014,.031,(n,1))*paso(-.010,-.055,y)
        z=z*(1-t)+t*r.uniform(-.005,.004,(n,1))-.010*t*paso(-.065,-.081,y)
        a=inicio[:,0:1]*(1-t)+t*lado*(.076+.001*np.cos(y*112)-.007*paso(-.031,-.009,y))+.0045*lado*np.sin(t*pi)
        P=np.stack([a,y,z+centro[2]-.012],2)
        capa('sien',P[:105],.008,[2,3,4,5])
        hebras(P[105:]+np.array([lado*.0018,0,0])*np.sin(t[...,None]*pi),'cana')
    # Hebras cortas por delante de las tiras para difuminar el nacimiento.
    n=144;t=np.linspace(0,1,4)[None,:]
    az=r.uniform(-58,61,(n,1))
    el=raiz(az)-r.uniform(-1,2,(n,1))
    P=superficie(esf(az+np.where(abs(az)>30,np.sign(az)*11,-7)*t,el+13*t),.0035*np.sin(t*2.35))
    hebras(P[:100],'cana')
    hebras(P[100:])
