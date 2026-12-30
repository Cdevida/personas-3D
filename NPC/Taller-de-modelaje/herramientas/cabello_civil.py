"""Guías de pelo civil. Coordenadas de Blender, con la altura relativa a los ojos."""
from melena import esf,pi,np,paso,u_
import sys

def peinar(r,centro,raiz,superficie,capa,hebras,ficha):
    if ficha.barba:
        return degradado(r,centro,raiz,superficie,capa,hebras)
    # La goma recoge la base sobre la coronilla. Cada grupo vuelve por debajo del anterior.
    n=173
    t=np.linspace(0,1,23)[None,:]
    grupo=np.arange(n)[:,None]%7
    a=grupo*.898+r.normal(0,.15,(n,1))
    # Bucles verticales plegados, con varias inclinaciones y un grupo que abraza la base.
    base=centro+[.006,.052,.086]
    v=t*r.uniform(5.1,6.65,(n,1))
    alto=np.array([.035,.040,.034,.037,.034,.041,.025])[grupo]+r.normal(0,.0027,(n,1))
    radio=np.array([.037,.031,.040,.032,.029,.035,.050])[grupo]+r.normal(0,.004,(n,1))
    giro=a+r.uniform(-.45,1.2,(n,1))*t
    ancho=1.28*radio*np.sin(v)
    fondo=.016*np.sin(2*v+a)+.012*np.sin(3*a)*(1-np.cos(v))
    z=alto*(1-np.cos(v))
    p=base+np.stack([ancho*np.cos(giro)-fondo*np.sin(giro)+.162*z,ancho*np.sin(giro)+fondo*np.cos(giro),z],2)
    vuelta=grupo[:,0]==6
    p[vuelta]=base+np.stack([radio*np.cos(v)*np.sin(pi*t),radio*np.sin(v)*np.sin(pi*t),.021+.019*np.sin(v+.5)],2)[vuelta]
    p[:,0]=superficie(esf(r.uniform(151,187,n),r.uniform(50,65,n)),np.zeros(n))
    # Dos lazadas exteriores con extremos desiguales escapan lateralmente del recogido.
    for j,lado in enumerate((-1,1)):
        i=slice(28*j,28*(j+1))
        f=t*r.uniform(4.6,6.1,(28,1))
        amplitud=r.uniform(.043,.061,(28,1))
        p[i,:,0]+=(1-np.cos(f))*.5*(.58*lado*amplitud-.003)*np.sin(pi*t)
        p[i,:,1]+=.009*np.sin(f+.3)*np.sin(pi*t)
        p[i,:,2]+=.006*np.sin(1.7*f)*np.sin(pi*t)
    capa('lazos',p,r.uniform(.003,.008,n),[0,1,2,3,4],base+[.01,0,.027])
    hebras(p[:72]+(p[:72]-base)*.084*np.sin(t*pi)[...,None])
    if 'nudo' in sys.argv:return
    recogido(r,centro,raiz,superficie,capa,hebras)

def recogido(r,centro,raiz,superficie,capa,hebras):
    # De todo el perímetro hacia un único punto alto, en arcos sobre la cabeza.
    for n,aire,ancho,nombre in [(354,.010,.0062,'recogido'),(148,.018,.0018,'ondas')]:
        az=np.linspace(-180,180,n)[:,None]+r.normal(0,.84,(n,1))
        el=raiz(az)+2.4*np.sin(az*.31)+r.normal(0,1.55,az.shape)
        t=np.linspace(0,1,15)[None,:]
        d=esf(az,el)
        fin=u_(np.array([.055,.56,.84])+r.normal(0,.068,(n,1,3)))
        fase=az*.18
        guia=(1-t[...,None])*d+t[...,None]*fin
        guia[:,:,0]+=.115*np.sin(pi*t)*np.sin(8*t+fase)+.048*np.sin(15*t)*np.cos(az*.12)
        altura=(aire+r.uniform(-.003,.003,(n,1))+.005*np.sin(fase+11*t))*paso(0,.16,t)
        p=superficie(guia,altura)
        p[:,1:-1]=.22*p[:,:-2]+.56*p[:,1:-1]+.22*p[:,2:]
        capa(nombre,p,ancho,[0,1,2] if n>200 else [3,4,5])
    # El pelo nuevo se levanta desde la frente, gira y vuelve hacia la goma.
    n=295
    t=np.linspace(0,1,8)[None,:]
    az=r.uniform(-67,67,(n,1))
    el=raiz(az)-r.uniform(0,4,(n,1))+1.9*np.sin(az*.32)
    a=az+np.sign(az)*r.uniform(3,14,(n,1))*t+4*np.sin(t*pi)
    e=el+t*r.uniform(9,26,(n,1))-np.sin(t*5)*1.8
    p=superficie(esf(a,e),np.sin(t*2.7)*r.uniform(.005,.015,(n,1)))
    capa('vellon',p,r.uniform(.00033,.001,n),[3,4,5])
    # Rizos abiertos a ambos lados de la cara y mechones más breves en la nuca.
    n=250
    az=r.choice([-1,1],(n,1))*r.choice([52,67,125,155],(n,1),p=[.31,.27,.15,.27])+r.normal(0,2.1,(n,1))
    el=raiz(az)+r.uniform(0,7,(n,1))
    p=superficie(esf(az,el),np.zeros_like(az))
    t=np.linspace(0,1,19)[None,:]
    largo=np.interp(abs(az),[44,54,67,107,130,165],[.193,.176,.129,.069,.061,.041])*r.uniform(.89,1.08,(n,1))
    lado_fase=np.where(az>0,.6,-.36)
    curva=t*r.uniform(10.2,11.6,(n,1))+np.where(abs(az)>90,1.,.55+lado_fase)+r.normal(0,.38,(n,1))
    onda=.014*(np.sin(curva)-np.sin(curva[:,:1]))
    lado=np.sign(az)
    dx=lado*(.024*np.sin(3.1*t)+onda+.006*t)
    dy=np.where(abs(az)<90,-.012,.014)*t+.009*(np.cos(curva)-np.cos(curva[:,:1]))
    guias=p+np.stack([dx,dy,-largo*t+.008*np.sin(5*t)],2)
    guias[:,1:-1]=.25*guias[:,:-2]+.5*guias[:,1:-1]+.25*guias[:,2:]
    capa('mechas',guias[:100],r.uniform(.00032,.00073,100),[3,4,5])
    hebras(guias[100:],'ceja')
    n=205
    t=np.linspace(0,1,10)[None,:]
    az=r.uniform(-179,179,(n,1))
    el=raiz(az)+r.uniform(-3,24,(n,1))
    a=az+t*r.uniform(-24,28,(n,1))
    e=el+t*r.uniform(-9,33,(n,1))+np.sin(t*7)*2
    hebras(superficie(esf(a,e),r.uniform(.006,.026,(n,1))*np.sin(2.35*t)),'ceja')
    # Pelos cortos con el origen en la primera fila de folículos.
    n=106
    az=r.uniform(-55,55,(n,1))
    el=raiz(az)+r.uniform(-1,4,(n,1))
    t=np.linspace(0,1,9)[None,:]
    a=az+np.sign(az)*r.uniform(6,23,(n,1))*t
    e=el+t*r.uniform(2,16,(n,1))-np.sin(t*pi)*2
    hebras(superficie(esf(a,e),r.uniform(.005,.014,(n,1))*np.sin(2.4*t)),'ceja')

def degradado(r,centro,raiz,superficie,capa,hebras):
    # La dirección del remolino se va abriendo hacia la frente. Patillas y nuca
    # pierden a la vez longitud y altura sobre el cráneo.
    polo=u_(np.array([.09,.49,1.]))
    for n,m,ancho in [(628,7,.008),(340,8,.0029),(190,8,0)]:
        t=np.linspace(0,1,m)[None,:]
        az=r.uniform(-180,180,(n,1))
        lim=raiz(az)
        el=np.degrees(np.arcsin(r.uniform(np.sin(np.radians(lim)),1)))
        # Reparto más denso sobre la calota y menos regular en el contorno.
        if ancho:
            az[:n//4]=np.linspace(-180.,180.,n//4)[:,None]
            lim=raiz(az)
            el[:n//4]=r.uniform(34,84,(n//4,1))
        aux=paso(45,76,abs(az))
        el=np.maximum(el,lim+r.uniform(12,38,(n,1))*aux)
        d=esf(az,el)
        arriba=paso(6,55,el)
        lado=paso(1,26,el-lim)*aux+1-aux
        tangente=u_(d*(d@polo)[...,None]-polo+.83*np.cross(polo,d))
        largo=r.uniform(.3,.57,(n,1))*(.2+.8*lado)
        fase=az*.09+el*.15
        giro=(.012+.056*arriba)*(np.sin(6*t+fase)-np.sin(fase))
        D=u_(d+(largo*t)[...,None]*tangente+giro[...,None]*np.cross(d,tangente))
        a=np.degrees(np.arctan2(D[:,:,0],-D[:,:,1]))
        e=np.degrees(np.arcsin(D[:,:,2]))
        limite=np.interp(abs(a),[0,20,36,49,60,67,76,88,102,115,130,155,180],([37,39,34,27,18,8,-2,-1,0,-13,-33,-41,-45]))
        margen=limite+r.normal(0,2,(n,1))+aux*r.uniform(4,17,(n,1))
        e=np.maximum(margen,e)
        largo_local=paso(3,34,e-limite)*aux+1-aux
        altura=(.0006+.0047*arriba)*(.19+.81*lado)*np.sin(2.64*t)*r.uniform(.74,1.36,(n,1))
        p=superficie(esf(a,e),altura*largo_local-.0023*aux*t**3)
        p-=u_(p-centro)*(.002*aux*t**2*paso(45,5,e))[...,None]
        p[:,1:-1]=.23*p[:,:-2]+.54*p[:,1:-1]+.23*p[:,2:]
        if ancho:capa('coronilla',p,ancho*(.07+.93*largo_local[:,-1]**2),[1,2,3] if ancho>.005 else [3,4,5])
        else:hebras(p,'ceja')
    n=311
    t=np.linspace(0,1,10)[None,:]
    az=r.uniform(-61,61,(n,1))
    el=raiz(az)+r.uniform(-1,10,(n,1))
    giro=paso(59,25,abs(az))
    a=az-10*t*giro+np.sign(az)*(1-giro)*t*28
    e=el+(1-t)*r.uniform(13,25,(n,1))-t*r.uniform(1,6,(n,1))
    p=superficie(esf(a,e),(.003+giro*.002)*np.sin(t*pi*.95))
    p[:,:,0]-=giro*(.004*np.sin(t*pi)+.002*np.sin(2*t*pi))
    p[:,:,2]+=.002*np.sin(t*pi*1.6)*giro
    capa('frontal',p[:200],.0018,[2,3,4])
    hebras(p[200:],'ceja')
    # Puntas sueltas en diagonal, a distinta altura y con algo de aire.
    n=214
    az=r.uniform(-56,56,(n,1))
    t=np.linspace(0,1,7)[None,:]
    el=raiz(az)+r.uniform(6,14,(n,1))
    p=superficie(esf(az-12*t+3*np.sin(4*t),el-t*r.uniform(11,20,(n,1))),.001+np.sin(t*2.9)*r.uniform(.005,.011,(n,1)))
    capa('vellon',p,r.uniform(.00046,.0015,n),[2,3,4])
    # Raíces por filas escalonadas. La longitud se reduce a dos milímetros
    # en el borde y la patilla se prolonga por delante del pabellón.
    from uniforme import pon
    n=3650
    az=r.choice([-1,1],n)*r.uniform(59,180,n)
    margen=r.uniform(0,39,n)
    el=raiz(az)+margen
    normal=esf(az,el)
    p=superficie(normal,np.zeros(n))
    direccion=esf(az+np.sign(az)*r.uniform(.1,2.4,n),el-r.uniform(2,6,n))
    tangente=u_(direccion-normal+.015*normal)
    ancho=u_(np.cross(tangente,normal))*r.uniform(.000056,.000095,(n,1))
    punta=p+tangente*(.0018+.004*paso(0,28,margen[:,None]))
    v=np.stack([p-ancho,p+ancho,punta],1).reshape(-1,3)
    pon("rasurado",v,np.arange(len(v)).reshape(-1,3),"ceja",hueso=5)

def recorte(nombre,p,centro,ancho):
    """Desvanecer las guías largas por encima del pelo cortado a máquina."""
    d=p-centro
    a=np.abs(np.degrees(np.arctan2(d[...,0],-d[...,1])))
    e=np.degrees(np.arctan2(d[...,2],np.hypot(d[...,0],d[...,1])))
    limite=np.interp(a,[0,45,60,74,90,110,130,155,180],[36,33,23,10,7,0,-15,-26,-29])
    bajo=paso(27,1,e-limite)*paso(47,68,a)
    peso=bajo.max(axis=1)
    if nombre=='nacimiento':
        # Solo el borde de la frente necesita la capa de nacimiento adicional.
        p=p[:,:1]+(p-p[:,:1])*(1-.89*peso[:,None,None])
    else:
        p=p-u_(d)*(.009*bajo[...,None])
    return p,np.broadcast_to(ancho,(len(p),))*(1-.95*peso)

def ceja_calle(q,C,D,lo,recta):
    q[:,1]=.020+(C[:,1]-.020)*.54+(q[:,1]-C[:,1])*.84
    D[:,1]*=.29 if recta else .52
    D[:,0]=np.sqrt(1-D[:,1]**2)
    lo*=1.53 if recta else 1.28

def puntas_cortas(piezas,oz):
    """Abrir las últimas hebras en abanico y curvar las puntas hacia la sien."""
    for z in piezas:
        if z['n']!='pelo_vellon':continue
        v=z['v'].reshape(-1,7,2,3)
        r=np.random.default_rng(59)
        t=np.linspace(0,1,7)[None,:,None]
        centro=v.mean(2,keepdims=True)
        v[:]=centro+.56*(v-centro)
        extremo=v[:,-1].mean(1)
        minimo=oz+.069-.010*(abs(extremo[:,0])/.064)**2+r.uniform(-.003,.005,len(v))
        v[:,:,:,2]+=np.maximum(.002,minimo-extremo[:,2])[:,None,None]*t**1.6
        v[:,:,:,0]+=t**2*r.uniform(-.004,.012,(len(v),1,1))
        v[:,:,:,1]-=.002*np.sin(3*t)
        z['NV']=None
