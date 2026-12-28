"""Refuerzo de la raya y del contorno de la media melena."""
from melenas import *

def cortina(ch,r,n,capa):
    # Cada lado se abre en abanico desde la raya hasta la nuca.
    lineas=[]
    for lado in (-1,1):
        for i in range(n):
            u=(i+r.uniform(.06,.9))/n
            ang=-.82+u*2.43
            raiz=np.array([.023-.015*u+lado*.001,.001+.129*u,.25])
            a=ch.b.ray_cast(Vector(raiz),Vector((0,0,-1)))[0]
            if a is None:continue
            base=np.array(a)
            fase=r.uniform(-.45,.45)+u*5
            radio=np.array([lado*.100*np.cos(ang),.102*np.sin(ang),0])
            centro=np.array([0,.086,.005])
            borde=centro+radio
            largo=r.uniform(.135,.155)-.009*capa+.005*np.sin(ang*5)
            curva=[]
            for s in np.linspace(0,1,24):
                t=s*np.pi/2
                p=base+(borde-base)*np.sin(t)
                p[2]=base[2]*np.cos(t)+.014*np.sin(2*t)
                p[1]+=.011*np.sin(np.pi*s)*(1-u)
                curva.append(p)
            for s in np.linspace(.05,1,20):
                p=borde+radio*(.086*np.sin(s*8+fase)*paso(0,.35,s)-.126*paso(.64,1,s))
                p[1]+=(.013*np.sin(8*s+fase)-.009*(1-u))*s
                # Curva en S y vuelta hacia dentro en la última sección.
                delante=paso(.43,0,u)
                p[0]+=lado*(.010*np.sin(8*s+fase+.42*lado)*paso(0,.35,s)*delante-.020*paso(.73,1,s)*np.cos(ang))
                p[1]+=.011*delante*np.sin(7*s+fase)*s
                p[2]=-largo*s
                curva.append(p)
            lineas.append(np.array(curva))
    G=reparte([v for par in zip(lineas[:n],lineas[n:]) for v in par],24)
    for j in range(3):
        G=suaviza(fuera(G,ch,.009+capa*.0027),2)
    return G

def orienta(d):
    G=d['c']
    t=norma(np.gradient(G,axis=1))
    v=G-[0,.087,0]
    v[:,:,2]=np.maximum(0,v[:,:,2])
    f=norma(v-t*(t*v).sum(2,keepdims=True))
    d['f']=f
    d['l']=np.cross(t,f)
    return d

def media(P,T,N,ch,w,r,separados):
    Z,_=melena(P,T,None,N,ch,w,'media',r,separados,m=24)
    salida=[]
    for c,(n,an,gr) in enumerate([(18,.029,.008),(15,.018,.005),(10,.009,.003),(7,.003,.0015)]):
        G=cortina(ch,r,n,c)
        d=lazo(G,ch,an,gr,r,punta=10.,raiz=.45,giro=.12)
        # Guías interiores. Se suprimen las que chocan de punta con el cuello.
        base=Z[c][0]
        q=base['c']
        bien=(q[:,-1,2]<-.09)&(np.abs(q[:,-1,0])>.054)&(q[:,-1,1]<.129)
        
        base['c'][:,12:,2]+=paso(.5,1,np.linspace(0,1,24)[12:])*.043
        d=junta([d,{k:v[bien & (q[:,:,1].max(1)<.135)][:4] for k,v in base.items()}])
        p=d['c']
        # Envolvente exterior del cuello levantado de la camisa.
        b=paso(-.01,-.110,p[:,:,2])*paso(.115,.178,p[:,12:13,1])
        fondo=.196-.030*(p[:,:,0]/.09)**2
        p[:,:,1]+=b*np.maximum(0,fondo-p[:,:,1])
        d['c']=suaviza(p,3)
        salida.append((orienta(d),24))
    return salida

def raya(ch,r,c):
    """Desde la línea de separación hasta el moño, pasando por encima de la oreja."""
    G=[]
    for j in range(16):
        for lado in (-1,1):
            t=(j+.26+c*.17)/16
            y=.001+t*.137
            x=.017-.012*t+lado*.001
            a=ch.b.ray_cast(Vector((x,y,.20)),Vector((0,0,-1)))[0]
            if a is None:continue
            u=np.linspace(0,1,30)
            X=x*(1-u)+lado*.088*(1-t**1.5)*np.sin(u*np.pi)**.78
            Y=y+(.178-y)*u**1.55
            Z=a.z*(1-u)+(-.029)*u+.028*np.sin(u*np.pi)
            centro=np.array([0,.09,.005])
            guia=[]
            for s,p in zip(u,np.c_[X,Y,Z]):
                v=norma(p-centro)
                q=ch.b.ray_cast(Vector(centro+v*.28),Vector(-v))[0]
                if q is None:q=p
                guia.append(np.array(q)+v*((.006+c*.002+.004*(1-t))*paso(0,.18,s)))
            G.append(np.array(guia))
    G=suaviza(reparte(G,14),1)
    return lazo(G,ch,[.028,.013,.004][c],[.006,.004,.002][c],r,punta=9.,cierre=.58,giro=.07,raiz=.35)

def frente(ch,r,c):
    R=[]
    for i in range(24):
        x=(i-11.5+r.uniform(-.45,.45))*.00495
        z=.062-(x/.06)**2*.012+.005*np.exp(-((abs(x)-.036)/.012)**2)+r.uniform(-.001,.002)
        h=ch.b.ray_cast(Vector((x,-.14,z)),Vector((0,1,0)))[0]
        if h is not None:R.append(h[:])
    return np.array(R)

def nuca(ch,r,c,mateo):
    """Guías continuas por detrás de la oreja hasta la patilla."""
    G=[]
    cantidad=[28,26,23][c]
    for j in range(cantidad):
        for lado in (-1,1):
            a=(j+r.uniform(.1,.9))/cantidad*2.29
            fin=np.interp(a,[0,.57,.97,1.26,1.51,1.72,1.91,2.1,2.29],
                          [-.056,-.052,-.030,.006,.020,.013,-.009,.013,.043])
            fin+=r.uniform(-.002,.005)+c*.003
            alto=max(.046,fin+.015) if mateo else .080+r.uniform(-.004,.005)
            guia=[]
            for t in np.linspace(0,1,16):
                z=alto+(fin-alto)*t
                angulo=a+.20*np.sin(a)*(1-t)
                v=np.array([lado*np.sin(angulo),np.cos(angulo),0])
                inicio=np.array([0,.09,z])+v*.18
                p=ch.b.ray_cast(Vector(inicio),Vector(-v))[0]
                if p is None:continue
                guia.append(np.array(p)+v*(.001+(.0025+c*.00085)*np.sin(np.pi*t)))
            if len(guia)>5:G.append(np.array(guia))
    G=suaviza(reparte(G,11),2)
    d=lazo(G,ch,[.021,.010,.004][c],[.004,.0026,.0016][c],r,punta=3.2,raiz=.46,giro=.12)
    return orienta(d)

def coronilla(ch,r,c):
    """Peinado hacia atrás. La punta de cada guía vuelve a tocar la capa inferior."""
    lineas=[]
    for base in frente(ch,r,c):
        centro=np.array([0,.09,.005])
        inicial=base-centro
        angulo=np.arctan2(-inicial[1],inicial[2])
        fin=r.uniform(-1.36,-.94)
        guia=[]
        for t in np.linspace(0,1,29):
            a=angulo*(1-t)+fin*t
            borde=paso(.030,.055,abs(inicial[0]))
            x=inicial[0]*(1+(.32+.40*borde)*np.sin(t*np.pi))-.008*np.sin(t*np.pi)*(1-borde)
            v=norma(np.array([x,-np.sin(a)*.079,np.cos(a)*.079]))
            p=ch.b.ray_cast(Vector(centro+v*.22),Vector(-v))[0]
            if p is None:continue
            volumen=(1-.81*paso(.033,.057,abs(base[0])))*(.0075+.0014*c+.005*np.cos(np.pi*t))*paso(0,.15,t)
            guia.append(np.array(p)+v*volumen)
        lineas.append(np.array(guia))
    G=suaviza(reparte(lineas,11),1)
    d=lazo(G,ch,[.021,.011,.005][c],[.005,.003,.0016][c],r,punta=4.,raiz=.32,giro=.09)
    d['h']*=1-.56*paso(.035,.058,np.abs(G[:,0:1,0]))
    return orienta(d)
