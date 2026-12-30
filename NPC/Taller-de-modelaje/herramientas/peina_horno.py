"""Capas sobre guías HM08, atlas de Cycles en cuadrícula 4 × 4."""
import sys,runpy
argumentos=sys.argv[1:]
from monta_horno import montar,raiz
from rizo_suelto import np,banda,unir,unidad,esfera,paso,superficie
from laminas_uip import cuero

def coordenadas(celda,t):
    c=np.asarray(celda).reshape(-1,1,1)
    return np.stack(np.broadcast_arrays((c%4+[.005,.995])/4,(c//4+.005+.99*t)/4),-1)

def rizo_suelto(datos,largo=.316,grosor=.016,volumen=1.,raya=.029,cuarto=False,craneo=-.055):
    """Largo desde coronilla, grosor como diámetro, raya en X. Devuelve malla, pesos."""
    r=np.random.default_rng(294)
    oz=float(datos['oz'])
    centro=np.array([0,craneo,oz+.012])
    alto=datos['x'][datos['caras'],2].max()-oz
    partes=[]
    for capa,cantidad,tramos in [(0,64,20),(1,54,23),(2,55,23),(3,56,23),(4,36,23)]:
        k=cantidad//4 if cuarto else cantidad
        a=np.arange(k)*2/cantidad-1
        if capa:a+=r.uniform(0,2/cantidad,k)
        if cuarto:a=np.linspace(-.99,-.48,k)
        if capa==4:a=np.r_[r.uniform(-1,-.925,20),r.uniform(.89,.99,16)]
        s=np.array([0,1]) if capa==0 else np.array([-.5,.5])
        t=np.linspace(0,1,tramos+1)[None,:,None]

        ang=a[:,None,None]+s[None,None,:]*(2/cantidad if not capa else 0)
        ang=np.broadcast_to(ang,(k,1,2))
        lado=np.where(ang<0,-1.,1.)
        b=1-abs(ang)
        inicio=np.where(lado>0,78,43)
        az=lado*(inicio+(180-inicio)*b)
        nuca=paso(.32,.94,b)
        # La raya discurre por el cuero hasta la coronilla.
        d=unidad(np.stack([(raya+.003*np.sin(29*b))*(1-paso(.36,.9,b))/.096,-.72+1.24*b,.74+.22*b],-1))
        raiz=superficie(datos,centro,d.reshape(-1,3)).reshape(k,1,2,3)
        def p(x,y,z):
            return np.stack(np.broadcast_arrays(x,y,z),-1)
        def arco(rx,ry,z):
            abre=np.where(lado>0,np.interp(float(z) if np.isscalar(z) else np.mean(z),[-.17,-.05,.025,.08],[25,28,2,-33]),0.)
            grado=az+abre*(1-b)
            return p(np.sin(np.radians(grado))*rx,-np.cos(np.radians(grado))*ry,z)
        extra=(-.004,.005,.014,.021,-.006)[capa]
        azar=r.uniform(-.006,.006,(k,1,1)) if capa else 0
        alt=alto+.018+extra*.55+azar+.005*(lado<0)
        fin=alto+.016-largo+.055*np.sin(np.pi*b)**2+.010*paso(.7,1,b)+azar
        fin-=.017*np.sin(np.pi*b)**2
        fin+=.008*(1-paso(.03,.25,b))+.028*(capa==0)
        if capa:fin+=r.uniform(-.016,.009,(k,1,1))
        puntos=[raiz-[0,craneo,oz]+[0,0,.001],
          p(.53*raya*(1-b)+lado*.038*np.sin((1-b)*2),-.09+.145*b,alt-.004*(1-b)-.012*b**5),
          arco(.085+extra,.115+extra,.082+azar),
          arco(.102+extra,.124+extra,.031+azar),
          arco(.119*volumen+extra,.133+extra,-.024+azar),
          arco(.127*volumen+extra,.144+extra,-.084+azar),
          arco(.118*volumen+extra,.148+extra,fin+.031),
          arco(.107*volumen+extra,.147+extra,fin)]
        q=np.stack(puntos,axis=0)[:,:,0]
        u=t*(len(q)-1)
        i=np.minimum(u.astype(int).ravel(),len(q)-2)
        h=(u-i[None,:,None])[...,None]
        A,B,C,D=[q[np.clip(i+j,0,len(q)-1)].transpose(1,0,2,3) for j in (-1,0,1,2)]
        v=B+.5*h*(C-A+h*(2*A-5*B+4*C-D+h*(3*(B-C)+D-A)))
        v[...,0]*=1-.29*(lado<0)*(1-paso(0,.17,b))*(1-paso(.33,.56,t))
        v[...,1]+=.008*paso(.39,.64,t)*(1-nuca)
        v[...,2]-=.011*(1-paso(.15,.43,t))*paso(0,.16,t)
        v[...,1]-=.014*nuca*paso(.43,.88,t)
        v[...,2]+=.009*np.sin(4.6*b)*paso(.02,.16,t)*(1-paso(.17,.43,t))
        # Remontar la raíz de la raya hacia la onda de delante.
        rampa=paso(0,.085,t)*(1-paso(.09,.3,t))
        v[...,0]+=.019*rampa*(1-b)
        v[...,2]+=.011*rampa*(1-b)
        if capa==4:
            hacia=paso(.13,.5,t)
            v[...,0]-=lado*hacia*r.uniform(.001,.036,(k,1,1))
            v[...,1]+=hacia*np.where(lado>0,-.021,.028)
        nor=unidad(v*np.stack(np.broadcast_arrays(t*0+1.24,t*0+1,1-paso(.22,.52,t)),-1))
        tang=unidad(np.gradient(v,axis=1))
        eje=unidad(np.cross(tang,nor))
        # Orientación continua de la sección incluso al salir de la raya.
        for j in range(1,len(i)):
            eje[:,j]*=np.where((eje[:,j]*eje[:,j-1]).sum(-1,keepdims=True)<0,-1,1)

        if capa:
            fase=r.uniform(0,6.28,(k,1,1))+r.uniform(15,24,(k,1,1))*t
            amp=paso(.04,.31,t)*grosor*.51
            v+=amp[...,None]*(np.cos(fase)[...,None]*eje+np.sin(fase)[...,None]*nor)
            giro=r.uniform(-.68,.68,(k,1,1))*paso(.16,.42,t)+.25*np.sin(fase)*t
            seccion=eje*np.cos(giro)[...,None]+nor*np.sin(giro)[...,None]
            ancho=r.uniform(.035,.040,(k,1,1))*(.48+.52*paso(0,.15,t))*(1-.41*t**8)
            v+=seccion*(ancho*s)[...,None]
            v[...,0]-=lado*.009*t**10
            v[...,2]+=.005*np.sin(3.14*np.minimum(1,t/.15))
        v+=[0,craneo,oz]
        # Apoyo en los tirantes y salida hacia la espalda.
        suelo=oz-.139-.059*paso(.023,.077,v[...,1])-.065*paso(-.072,-.135,v[...,1])
        v[...,2]=np.maximum(v[...,2],suelo+.002*paso(0,1,t))

        if not capa:
            partes.append(banda(v,nor,coordenadas(np.full(k,11),t)))
        else:
            def tramo(inicio,fin,celdas):
                uv=coordenadas(celdas,np.linspace(0,1,fin-inicio)[None,:,None])
                partes.append(banda(v[:,inicio:fin],nor[:,inicio:fin],uv))
            tramo(0,24,r.integers(0,4,k))
    v,n,u,f=unir(partes)
    # Holgura sobre el tirante en la transición del cuello al hombro.
    apoyo=paso(.142,.088,abs(v[:,0]))*paso(.079,.025,abs(v[:,1]))
    v[:,2]+=.012*apoyo*paso(oz-.086,oz-.131,v[:,2])
    peso=paso(oz-.016,oz-.129,v[:,2])
    return (v,n,u,f,np.c_[1-.99*peso,.09*peso,.90*peso])

def onda_gris(datos,ficha,cuarto=False):
    r=np.random.default_rng(2027)
    oz=float(datos['oz'])
    centro=np.array([0,ficha['craneo'],oz+.012])
    punto=cuero(datos,centro,'Anselmo')
    partes=[]
    def borde(a):
        e=np.interp(abs(a),[0,20,36,49,60,67,76,88,102,115,130,155,180],ficha['linea'])
        return e+1.6*np.sin(a*.19)+.82*np.sin(.53*a)+paso(110,170,abs(a))*(-11+2*np.cos(np.radians(6*a)))
    n=22 if cuarto else 68
    a=np.linspace(0,90,n+1) if cuarto else np.linspace(-180,180,n+1)
    t=np.linspace(0,1,16)[None,:]
    e=borde(a)[:,None]+(89.98-borde(a)[:,None])*t
    d=esfera(np.broadcast_to(a[:,None],e.shape),e)
    v=punto(d.reshape(-1,3)).reshape(d.shape)+d*.0019
    def junta(x):return np.stack([x[:-1],x[1:]],2)

    partes.append(banda(junta(v),junta(d)/[.8,1,1.04],coordenadas(np.full(n,11),t[:,:,None])))
    # Ondas cruzadas de la coronilla al cuello, con remate corto independiente.
    for fila in range(5):
        k=34
        t=np.linspace(0,1,9)[None,:,None]
        ang=np.linspace(126,234,k)[:,None,None]+r.normal(0,2,(k,1,1))
        elev=82-20*fila+r.uniform(-5,5,(k,1,1))
        e=elev-(39 if fila<4 else 32)*t
        a=ang+8*np.sin(5*t+ang*.21)+np.array([-7,7])*(.6+.4*np.sin(t*3))
        d=esfera(a,e)
        salida=(.005+.013*np.sin(2.94*t))*paso(-32,14,e)+.002
        v=punto(d.reshape(-1,3)).reshape(d.shape)+d*salida[...,None]
        partes.append(banda(v,d,coordenadas(r.choice([6,7,8] if fila<4 else [12],k),t)))
    for capa,cantidad,m in [(0,412,8),(1,276,8),(2,160,6)]:
        k=cantidad//4 if cuarto else cantidad
        a=r.uniform(0,90,k) if cuarto else (np.arange(k)*137.508)%360-180
        inicio=borde(a)
        e=inicio+(87-inicio)*r.random(k)**1.39
        if capa==1:
            j=95 if not cuarto else 24
            a[:j]=r.uniform(54,89,j)*(1 if cuarto else r.choice([-1,1],j))
            e[:j]=borde(a[:j])+r.uniform(-4,25,j)
        if capa==2:
            e=inicio+r.uniform(-4,7,k)
            j=k//3
            a[:j]=r.uniform(64,72,j)*(1 if cuarto else r.choice([-1,1],j))
            e[:j]=r.uniform(-14,12,j)
        t=np.linspace(0,1,m+1)[None,:,None]
        d=esfera(a,e)
        frente=paso(78,26,abs(a))*paso(14,46,e)
        sien=paso(37,66,abs(a))*paso(125,82,abs(a))*paso(58,22,e)
        nuca=paso(110,151,abs(a))*paso(32,-19,e)
        # Remolino y onda de Yeray con el flujo invertido en el flequillo.
        polo=unidad(np.array([-.18,.43,.89]))
        salida=d-polo
        remolino=paso(.78,.15,np.linalg.norm(salida,axis=1))
        flujo=np.stack([-.95*frente+.22*np.sign(a),np.ones(k),-.91+2.01*frente+.7*sien],1)
        flujo=flujo*(1-remolino[:,None])+remolino[:,None]*(salida+.99*np.cross(polo,salida))
        patilla=(abs(a)<79)&(e<3)
        flujo[patilla]=[0,.13,-1]
        flujo+=r.normal(0,.15,d.shape)
        avance=unidad(flujo-d*(flujo*d).sum(1,keepdims=True))
        lado=unidad(np.cross(d,avance))
        largo=r.uniform(.05,.07,k)*(1-.48*sien-.69*nuca)
        largo[patilla]=.014
        limite=np.maximum(.008,(e-borde(a)+3)*.00165)
        largo=np.minimum(largo,limite+.07*(1-paso(106,146,abs(a))))
        fase=(14*d[:,0]+9*d[:,1]+r.normal(0,.31,k))[:,None,None]
        onda=np.sin(fase+6*t)-np.sin(fase)
        guia=unidad(d[:,None]+avance[:,None]*t*largo[:,None,None]/.096+lado[:,None]*(.054*onda*t))
        aire=(.012+.006*frente-.005*sien-.009*nuca)*r.uniform(.69,1.21,k)*[.81,1.03,.57][capa]
        aire[patilla]=.003
        altura=aire[:,None,None]*np.sin(t*2.7)*(1+.18*onda)+.003*t+.001*sien[:,None,None]-.002*nuca[:,None,None]*t
        ancho=r.uniform(.017,.028,k)*[1,.74,.56][capa]*(1-.49*sien-.39*nuca)
        ancho*=1-.56*nuca
        ancho[patilla]*=.61
        u=ancho[:,None,None]*(.19+.81*paso(0,.32,t))*(1-.68*paso(.68,1,t))
        eje=unidad(lado[:,None]-guia*(guia*lado[:,None]).sum(2,keepdims=True))
        normales=unidad(guia[:,:,None]+eje[:,:,None]*u[:,:,:,None]*np.array([-.5,.5])[None,None,:,None]/.096)
        v=punto(normales.reshape(-1,3)).reshape(normales.shape)+normales*altura[:,:,None]
        v[:,1:-1]=.17*v[:,:-2]+.66*v[:,1:-1]+.17*v[:,2:]
        v[:,0]-=.001*normales[:,0]

        c=r.choice([6,7,8],k,p=[.55,.32,.13])
        c[nuca>.28]=12
        c[sien>.4]=r.choice([8,12,13],(sien>.4).sum(),p=[.3,.22,.48])
        c[patilla]=r.choice([12,14],patilla.sum())
        if capa==2:c=r.choice([14,15],k)
        partes.append(banda(v,normales/[.85,1.05,1.04],coordenadas(c,t)))
    v,n,uv,f=unir(partes)
    cuello=.47*paso(oz-.01,oz-.072,v[:,2])*paso(-.056,.022,v[:,1])
    return (v,n,uv,f,np.c_[1-cuello,cuello,cuello*0])

if __name__=='__main__':
    for nombre in argumentos:
        origen=raiz/nombre/'original'
        datos=dict(np.load(origen/'anatomia.npz'))
        ficha=runpy.run_path(str(origen/'ficha.py'))
        malla=rizo_suelto(datos) if nombre=='Rosalia' else onda_gris(datos,ficha)
        montar(nombre,malla,.27,.31)
