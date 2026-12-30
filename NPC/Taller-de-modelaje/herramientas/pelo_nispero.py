"""Guías de coronilla a nuca con ondas cortas, entradas y canas por folículo."""
from melena import np,esf,paso,u_

def canoso(r,raiz,superficie,capa,hebras):
    for n,m,ancho in [(680,9,.0034),(390,8,.0014),(2530,7,0)]:
        a=r.uniform(-180,180,(n,1))
        e=raiz(a)
        e+=(88-e)*r.random((n,1))**1.65
        t=np.linspace(0,1,m)[None,:]
        d=esf(a,e)
        frontal=paso(80,30,abs(a))*paso(14,48,e)
        lateral=paso(43,72,abs(a))*paso(125,75,abs(a))*paso(65,35,e)
        destino=u_(np.stack([-.98*frontal+.32*np.sign(a),np.ones_like(a),-.91+1.86*frontal+.45*lateral],2))
        fase=r.uniform(0,6.28,a.shape)
        avance=t*r.uniform(.29,.56,a.shape)*(.78+.46*frontal)
        onda=np.sin(7*t+fase)*np.sin(2.9*t)
        guia=d+destino*avance[...,None]+np.cross(destino,d)*(.026*onda)[...,None]
        aire=(.0018+.001*frontal+.0008*onda)*paso(0,.35,t)+(.002+.005*frontal)*np.sin(2.8*t)*r.uniform(.46,1.15,a.shape)
        p=superficie(guia,aire)
        for _ in range(2):p[:,1:-1]=.5*p[:,1:-1]+.25*(p[:,:-2]+p[:,2:])
        if ancho:
            capa('onda',p,ancho*r.uniform(.65,1.18,n),[1,2,3,4,5])
        else:
            gris=(r.random(a.shape)<.31+.63*lateral).ravel()
            hebras(p[gris],'cana')
            hebras(p[~gris],'ceja')

def perilla(a,normal,oz):
    x,y,z=abs(a[:,0]),a[:,1],a[:,2]-oz
    bigote=paso(.044,.036,x)*paso(.006,.002,abs(z+.059+.017*(x/.04)**2))
    bajo=paso(.011,.005,x)*paso(.006,.003,abs(z+.089))
    menton=paso(.042,.034,x)*paso(-.107,-.116,z-.012*(x/.04)**2)*paso(-.137,-.127,z)
    return (bigote+bajo*.55+menton)*np.linalg.norm(normal,axis=1)*paso(-.112,-.139,y)*paso(-.1,.4,-u_(normal)[:,1])

def recogido(r,raiz,superficie,capa,hebras,centro):
    # Desde la línea irregular de sienes y nuca hasta el punto de recogida.
    for n,m,ancho in [(545,10,.0057),(321,8,0)]:
        a=np.linspace(-180,180,n)[:,None]+r.normal(0,.41,(n,1))
        e=raiz(a)
        t=np.linspace(0,1,m)[None,:]
        az=a+np.sin(t*7+a)*1.6
        el=e+(83-e)*t
        p=superficie(esf(az,el),(.0038+.0012*np.sin(t*13+a))*paso(0,.23,t))
        if ancho:capa('recogido',p,ancho,[1,2,3,4])
        else:hebras(p,'brillo')
    # Las raíces interiores ascienden hasta la coronilla antes de abrirse en espiral.
    for n,m,ancho in [(310,20,.0082),(361,27,.0036),(129,23,0)]:
        a=r.uniform(-180,180,(n,1))
        e=r.uniform(60,87,(n,1))
        p=superficie(esf(a,e),np.zeros_like(e))
        t=np.linspace(0,1,m)[None,:]
        ang=np.radians(a)
        # El bucle se vuelve hacia el recogido al final, en lugar de abrirse en radios.
        lado=np.stack([np.sin(ang),-np.cos(ang),np.zeros_like(ang)],2)
        tangente=np.cross(lado,[0,0,1])
        salida=centro+[0,.006,.090]
        # El eje de cada rizo termina en una zona distinta del recogido.
        # Los periféricos bajan rodeando la sien, los centrales se quedan altos.
        periferia=r.uniform(.15,1,(n,1)) if ancho>.006 else r.uniform(.06,1,(n,1))
        elevacion=(1-periferia)*2.65-1.21
        escala=r.uniform(.74,.97,(n,1)) if ancho>.006 else r.uniform(.91,1.04,(n,1))
        escala+=.043*np.sin(ang*5)+.028*np.cos(ang*9)
        distancia=(.022+.077*np.cos(elevacion))*escala
        vertical=.052*np.sin(elevacion)*escala
        # Primero sale de su raíz y sube. Luego hace dos vueltas completas
        # casi tangentes a la superficie, con las puntas metidas en el rizo.
        s=paso(0,.47,t)
        guia=p+(salida-p)*paso(0,.21,t)[...,None]
        guia+=lado*(distancia*s*(1-.12*paso(.83,1,t)))[...,None]
        guia[:,:,2]+=(.016+vertical)*s+.018*np.sin(np.pi*t)*(1-s)+.010*np.sin(5*t)*s
        fase=r.uniform(0,6.28,(n,1))
        giro=fase+t*r.uniform(12.4,15.2,(n,1))*r.choice([-1,1],(n,1))
        R=r.uniform(.006,.011,(n,1))*paso(.08,.38,t)
        normal=lado*np.cos(elevacion)[...,None]+np.sin(elevacion)[...,None]*[0,0,1]
        guia+=(tangente*np.cos(giro)[...,None]+np.cross(tangente,normal)*np.sin(giro)[...,None])*R[...,None]
        guia+=normal*((t-.47)*.012*s)[...,None]
        if ancho:capa('espiral',guia,ancho*r.uniform(.65,1.08,n),[1,2,3,4],salida)
        else:hebras(guia,'ceja')
    # Tirabuzones que quedan libres junto a las orejas y en la nuca.
    for a,l in [(-57,.071),(57,.104),(-155,.043),(149,.039)]:
        n=13
        t=np.linspace(0,1,25)[None,:]
        az=r.normal(a,.54,(n,1))
        p=superficie(esf(az,raiz(az)+2),np.zeros_like(az))
        fase=t*r.uniform(11,13,(n,1))+r.normal(0,.13,(n,1))
        d=esf(az,np.zeros_like(az))
        curva=p+d*(paso(0,.32,t)*.021)[...,None]
        curva[:,:,0]+=.006*np.sin(fase)*paso(0,.12,t)
        curva[:,:,1]+=.008*np.cos(fase)*paso(0,.12,t)
        curva[:,:,2]-=t*r.uniform(l*.94,l,(n,1))
        hebras(curva,'ceja')
