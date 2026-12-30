"""Láminas nacidas en la malla HM08. Coordenadas de trabajo de Blender, en metros."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
import runpy

registro=Path('Registro/ajuste-pelo')
def unidad(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)

def paso(a,b,x):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)

def esfera(a,e):
    a,e=np.radians(a),np.radians(e)
    return np.stack((np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)),-1)

def superficie(datos,centro,d):
    # Intersección con el primer triángulo de la cabeza en la dirección del folículo.
    caras=datos['caras']
    caras=caras[datos['W'][caras,5].sum(1)>1.1]
    tri=datos['x'][np.vstack((caras[:,[0,1,2]],caras[:,[0,2,3]]))]-centro
    tri=tri[abs(np.linalg.det(tri))>1e-13]
    inv=np.linalg.inv(tri).reshape(-1,3,3)
    radios=[]
    for grupo in np.array_split(d,max(1,len(d)//24)):
        bar=grupo@inv.transpose(1,0,2).reshape(3,-1)
        bar=bar.reshape(len(grupo),-1,3)
        radios.extend(1/np.where(bar.min(2)>=-1e-7,bar.sum(2),0).max(1))
    assert np.isfinite(radios).all()
    return centro+d*np.asarray(radios)[:,None]

def pelo_laminas(persona,tipo,largo,volumen,raiz,puntas,densidad=1,nivel=0):
    """Genera fondo, volumen y borde. Largo en m, colores sRGB hexadecimales."""
    ruta=Path('Personajes')/persona
    ficha=runpy.run_path(str(ruta/'ficha.py'))
    datos=np.load(ruta/'datos/anatomia.npz')
    centro=np.array([0,ficha['craneo'],float(datos['oz'])+.012])
    r=np.random.default_rng(907)
    rizo=tipo=='rizo'
    assert tipo in ('rizo','onda') and 0<densidad<=1
    tramos=3 if rizo else [7,5,3][nivel]
    tope=([10000,5000,2500] if rizo else [18000,7000,2500])[nivel]
    # Fondo y volumen con una cara a lo ancho. Borde combado.
    laminas=int(tope*densidad)//8 if rizo else 3*(int(tope*densidad)//(8*tramos))
    espirales=int([285,142,0][nivel]*densidad) if rizo else 0
    n=laminas+espirales
    capa=np.repeat([0,1,2,3],[laminas//3,laminas-2*(laminas//3),laminas//3,espirales])
    a=(np.arange(n)*137.508+r.uniform(-9,9,n))%360-180
    borde=np.interp(abs(a),[0,20,36,49,60,67,76,88,102,115,130,155,180],ficha['linea'])+1.2*np.sin(a*.22)+r.normal(0,1.3,n)
    if not rizo:
        borde=np.interp(abs(a),[0,28,55,89,145,180],[36,36,32,28,16,13])+r.normal(0,1.5,n)
    u=r.uniform(0,1,n)**1.12
    e=np.degrees(np.arcsin(1-u*(1-np.sin(np.radians(borde)))))
    e[::10]=borde[::10]+r.uniform(0,7,len(e[::10]))
    if rizo:
        # Desplazar el nacimiento cinco milímetros sobre el arco frontal.
        e+=paso(68,23,abs(a))*paso(25,0,e-borde)*(3.1+1.35*np.sin(.39*a)+.7*np.sin(.87*a))
        nuca=(abs(a)>117)&(capa==0)
        e[nuca]=np.degrees(np.arcsin(np.linspace(-.48,.88,nuca.sum())))
    d=esfera(a,e)
    if not rizo:
        # Un tercio de las guías cruza el remolino desde folículos vecinos.
        remolino=np.array([-.18,.43,.89])
        d[::3]=unidad(remolino+r.normal(0,.24,d[::3].shape))
        if nivel==0:d[1::6]=unidad(remolino+r.normal(0,.13,d[1::6].shape))
        e=np.degrees(np.arcsin(d[:,2]))
        a=np.degrees(np.arctan2(d[:,0],-d[:,1]))
    p=superficie(datos,centro,d)
    t=np.linspace(0,1,tramos+1)[None,:,None]
    b=unidad(np.cross(d,[0,0,1]))
    giro=r.uniform(-np.pi,np.pi,(n,1))
    lateral=np.cos(giro)*b+np.sin(giro)*np.cross(d,b)
    frente=paso(68,29,abs(a))*paso(65,35,e)
    sien=paso(44,76,abs(a))*paso(140,113,abs(a))*paso(42,0,e)
    orilla=paso(16,0,e-borde)*paso(95,40,abs(a))
    if rizo:
        origen=centro+[0,.012,-.002]
        radios=np.array([.132,.144,.151])*volumen
        # Intersección de la guía inclinada con la envolvente del peinado.
        angulo=np.radians(r.uniform(26,45,(n,1)))
        eje=unidad(d*np.cos(angulo)+lateral*np.sin(angulo)-[0,0,1]*(.08*sien+.70*frente)[:,None])
        v0=(p-origen)/radios
        v1=eje/radios
        A=(v1*v1).sum(1)
        B=(v0*v1).sum(1)
        distancia=(np.sqrt(np.maximum(0,B*B+A*(1-(v0*v0).sum(1))))-B)/A
        distancia*=np.choose(capa,[.78,.96,1.05,1.08])*r.uniform(.94,1.075,n)*largo/.052
        distancia*=1-.38*orilla
        fin=p+eje*distancia[:,None]
        fin[:,2]-=.002*sien
        fin[:,2]=np.maximum(fin[:,2],centro[2]-.086+.005*np.sin(.39*a))
        fin[:,1]+=sien*paso(88,50,abs(a))*.016
        fin[:,2]+=paso(105,158,abs(a))*paso(5,-35,e)*.013
        fin[:,1]+=.008*frente
        fin[:,2]+=frente*np.maximum(0,centro[2]+.049+.007*np.sin(a*.36)-fin[:,2])
        ancho=unidad(np.cross(eje,lateral))
        # Desfasar los bucles vecinos y cruzar las láminas de relleno.
        relleno=(capa==0)|(capa==1)
        fin[relleno]+=lateral[relleno]*.006
        trayectoria=p[:,None]+(fin-p)[:,None]*t+ancho[:,None]*.006*np.sin(t*np.pi*1.35)
        # Cruzar las guías interiores de abajo arriba dejando las puntas en la esfera.
        atras=paso(100,144,abs(a))*paso(74,38,e)
        k=(atras*(capa==0))[:,None,None]
        destino=origen+esfera(a+np.sign(a)*11,e+12)*radios*.99
        trayectoria+=k*t*(destino-fin)[:,None]
        ancho=unidad(ancho*(1-k[:,0])+b*k[:,0])
        anchura=r.uniform(.019,.025,n)*(1-.32*orilla)*[1,1,1.22][nivel]
        anchura=np.minimum(.025,anchura)
        tinte=paso(.36,.94,t)*(.88+.43*atras[:,None,None])
    else:
        origen=centro
        radios=np.array([.089,.115,.121])
        remolino=np.array([-.18,.43,.89])
        salida=d-remolino
        flujo=salida+.89*np.cross(remolino,salida)
        flujo[::3]=np.cross(remolino,salida[::3])-.75*salida[::3]
        flujo[:,0]-=.49*paso(.43,-.28,d[:,1])
        flujo[:,1]-=.62*paso(.57,-.15,d[:,1])
        flujo[:,0]-=.94*paso(.0,-.74,d[:,1])
        # Abanico posterior de relleno para unir el centro y el degradado.
        theta=np.arange(len(d[1::6]))*2.39996
        if nivel==0:flujo[1::6]=np.stack((np.cos(theta),np.sin(theta),-.4*np.sin(theta)),1)
        flujo[2::6]=np.cross(remolino,salida[2::6])+.18*salida[2::6]
        # Guías interiores de la sien hacia la raya, bajo los mechones de caída.
        relleno=(capa==0)&(e<62)&(np.arange(n)%2==0)
        flujo[relleno]=[0,-.16,1]+.28*lateral[relleno]
        flujo-=d*(flujo*d).sum(1,keepdims=True)
        caida=unidad(flujo)
        transversal=unidad(np.cross(d,caida))
        nuca=paso(105,155,abs(a))*paso(74,25,e)
        lado=paso(42,72,abs(a))*paso(140,106,abs(a))*paso(76,29,e)
        fleco=paso(72,35,abs(a))*paso(70,34,e)
        longitud=largo*r.uniform(.82,1.15,n)*(1-.47*lado-.48*nuca-.30*fleco)
        if nivel==0:longitud[1::6]*=.78
        longitud[relleno]=.052
        fase=(14*d[:,0]+9*d[:,1]+r.normal(0,.27,n))[:,None,None]
        recorrido=t*longitud[:,None,None]
        onda=np.sin(fase+6*t)-np.sin(fase)
        guia=unidad(d[:,None]+caida[:,None]*recorrido/.096+transversal[:,None]*(.086*onda*t))
        # El flequillo cae sobre la derecha de Yeray. La nuca termina sobre el degradado.
        guia[:,:,0]-=fleco[:,None]*.41*t[:,:,0]
        guia[relleno]=unidad(d[relleno,None]+caida[relleno,None]*recorrido[relleno]/.096)
        guia[:,:,2]=np.maximum(guia[:,:,2],np.maximum(.15,d[:,2]-.34)[:,None])
        guia=unidad(guia)
        base=superficie(datos,centro,guia.reshape(-1,3)).reshape(guia.shape)
        aire=volumen*np.choose(capa,[.014,.018,.021])*r.uniform(.82,1.13,n)*(1-.48*lado-.56*nuca)
        aire[relleno]*=1.12
        ola=paso(.05,-.76,d[:,1])*paso(25,54,e)
        grupo=np.sin(d[:,0]*17+d[:,1]*5)
        aire=aire*(1-ola)+ola*(.034+.005*grupo)*np.choose(capa,[.62,.92,1])

        altura=aire[:,None,None]*np.sin(2.64*t)*(1+.18*onda)+.003*t
        altura=np.minimum(altura,.039)
        altura*=1-.56*ola[:,None,None]*paso(.62,1,t)
        trayectoria=base+guia*altura
        trayectoria[:,:,0]+=ola[:,None]*(.009*np.sin(7.4*t[:,:,0])-.014*t[:,:,0])
        trayectoria[:,:,2]+=ola[:,None]*.005*np.sin(np.pi*t[:,:,0])
        trayectoria[:,:,2]-=(lado+nuca)[:,None]*t[:,:,0]**2*(.004+.005*np.sin(31*a[:,None]))

        # Acompañar la onda con el ancho local. Evitar puntas en abanico.
        trayectoria[:,1:-1]=.20*trayectoria[:,:-2]+.60*trayectoria[:,1:-1]+.20*trayectoria[:,2:]
        avance=unidad(np.gradient(trayectoria,axis=1))
        ancho=transversal
        ancho_local=unidad(np.cross(guia,avance))
        for i in range(1,tramos+1):
            invertida=(ancho_local[:,i]*ancho_local[:,i-1]).sum(1)<0
            ancho_local[invertida,i]*=-1
        ancho_local[:,1:-1]=unidad(.25*ancho_local[:,:-2]+.5*ancho_local[:,1:-1]+.25*ancho_local[:,2:])
        anchura_local=.18+.82*paso(1,.58 if nivel==0 else .85,t)
        anchura=r.uniform(.021 if nivel==0 else .028,.030,n)
        tinte=paso(.010,.022,recorrido)*r.uniform(.8,1.08,(n,1,1))
        tinte*=np.choose(capa,[.36,.62,1])[:,None,None]*(.77+.23*grupo[:,None,None])
        tinte*=1-(.53*(lado+nuca))[:,None,None]*paso(.64,.99,t)

    def lineal(c):
        return (np.frombuffer(bytes.fromhex(c.strip('#')),np.uint8)/255)**2.2
    oscuro,claro=lineal(raiz),lineal(puntas)
    def banda(v,normales,uv,color):
        i=np.arange(v.size//3).reshape(v.shape[:-1])[:,:-1,:-1].ravel()
        f=np.stack((i[:,None]+[0,1,3],i[:,None]+[1,4,3]),1).reshape(-1,3)
        puntos=v.reshape(-1,3)[f]
        mal=(np.cross(puntos[:,1]-puntos[:,0],puntos[:,2]-puntos[:,0])*normales.reshape(-1,3)[f].mean(1)).sum(1)<0
        f[mal]=f[mal,::-1]
        return [x.reshape(-1,x.shape[-1]) for x in (v,normales,uv,color)],f
    lado=np.array([-1,0,1])[None,None,:,None]
    radio=anchura[:,None,None,None]*.5*(.07+.93*paso(0,.32,t[:,:,None]))
    v=trayectoria[:,:,None]+radio*(ancho[:,None,None]*lado-.22*d[:,None,None]*lado**2)
    if not rizo:
        v=trayectoria[:,:,None]+radio*anchura_local[:,:,None]*(ancho_local[:,:,None]*lado-.28*guia[:,:,None]*lado**2)
    if rizo:
        # Combinar abanicos con inclinaciones opuestas sobre la misma zona.
        v+=lado*radio*lateral[:,None,None]*np.sin(t[:,:,None]*4+giro[:,None,None])*.74
    normales=unidad((v-origen)/radios**2)
    uv=np.empty(v.shape[:-1]+(2,))
    uv[...,0]=(r.integers(4,size=n)[:,None,None]+.5+.49*lado[...,0]*r.choice([-1,1],(n,1,1)))/4
    uv[...,1]=(capa[:,None,None]*1.33+.025+1.29*t)/4
    color=np.ones(v.shape[:-1]+(4,))
    color[...,:3]=np.minimum(1,(oscuro+(claro-oscuro)*tinte)[:,:,None]*r.uniform(.69,1.23,(n,1,1,1)))
    def matiz(v,color):
        # Compensar la luz en los tres niveles de la nuca de la foto 05.
        z=v[...,2]-centro[2]
        superior=paso(.043,.106,z)
        inferior=paso(.016,-.024,z)
        color[...,:3]*=1-superior[...,None]*np.array([.64,.49,.5])+inferior[...,None]*np.array([.02,.58,.35])
        np.minimum(color,1,out=color)
    if rizo:matiz(v,color)
    if laminas:
        interior=capa<2
        borde=capa==2
        x1=[x[interior,:,::2].reshape(-1,x.shape[-1]) for x in (v,normales,uv,color)]
        i=np.arange(len(x1[0])).reshape(-1,tramos+1,2)[:,:-1,0].reshape(-1,1)
        f1=np.stack((i+[0,1,2],i+[1,3,2]),1).reshape(-1,3)
        tri=x1[0][f1]
        mal=(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])*x1[1][f1].mean(1)).sum(1)<0
        f1[mal]=f1[mal,::-1]
        x2,f2=banda(*(x[borde] for x in (v,normales,uv,color)))
        if not espirales:
            yield x1,f1
            yield x2,f2
            return
        yield [np.vstack(par) for par in zip(x1,x2)],np.vstack((f1,f2+len(x1[0])))
    # Cinta de tres vértices por sección. El primer tramo une raíz y vuelta exterior.
    m=espirales
    q=slice(laminas,None)
    t=np.linspace(0,1,8)[None,:,None]
    eje=unidad(fin[q]-p[q])
    b=ancho[q]
    c=np.cross(eje,b)
    fase=giro[q,None]+t*r.uniform(6.2,7.8,(m,1,1))
    rayo=b[:,None]*np.cos(fase)+c[:,None]*np.sin(fase)
    curva=fin[q,None]+eje[:,None]*.010*(t-.94)+rayo*r.uniform(.003,.005,(m,1,1))
    curva[:,0]=p[q]
    tangente=unidad(np.gradient(curva,axis=1))
    normal=unidad(eje[:,None]+.56*rayo)
    ancho=unidad(np.cross(tangente,normal))
    grosor=r.uniform(.00021,.00037,(m,1,1,1))*(1-.94*paso(.69,1,t[:,:,None]))
    v=curva[:,:,None]+grosor*(lado*ancho[:,:,None]-.43*lado**2*normal[:,:,None])
    normales=unidad(normal[:,:,None]+.69*lado*ancho[:,:,None])
    color=np.ones(v.shape[:-1]+(4,))
    color[...,:3]=np.minimum(1,(oscuro+(claro-oscuro)*paso(0,.52,t))[:,:,None]*r.uniform(.94,1.55,(m,1,1,1)))
    matiz(v,color)
    yield banda(v,normales,np.zeros(v.shape[:-1]+(2,)),color)

def mapas(tipo):
    original=Image.open(registro/(tipo+'.png'))
    for lado in (2048,1024):
        img=original.resize((lado,lado),Image.Resampling.LANCZOS)
        gris=np.array(img.getchannel(0),float)
        alfa=np.array(img.getchannel(3),float)/255
        # Extender el color bajo la transparencia para evitar halos negros.
        gris=np.where(alfa>.1,gris,194)
        sombra=.72+.28*paso(.02,.84,(np.arange(lado)*4/lado%1.33)/1.29)
        rgb=np.clip(gris*1.14*sombra[:,None],0,255).astype('uint8')
        opacidad=np.minimum(1,paso(.12,.67,alfa))
        if lado==1024:
            for j in range(3):
                franja=slice(round(j*lado/3),round((j+1)*lado/3))
                objetivo=(base[franja.start*2:franja.stop*2]>.32).mean()
                corte=np.quantile(opacidad[franja],1-objetivo)
                opacidad[franja]=np.interp(opacidad[franja],[0,np.clip(corte,.02,.98),1],[0,.32,1])
        else:
            base=opacidad
        ruta=registro/f'{tipo}-{lado}'
        Image.fromarray(np.stack((rgb,rgb,rgb,opacidad*255),2).astype('uint8')).save(str(ruta)+'.png')
        y,x=np.gradient(gris/255*alfa)
        normal=unidad(np.stack((-x,y,np.full_like(x,.47)),2))
        Image.fromarray(((normal+1)*127.5).astype('uint8')).save(str(ruta)+'-n.jpg',quality=94,subsampling=0)
    from cobertura_pelo import corrige
    corrige(registro/tipo)
