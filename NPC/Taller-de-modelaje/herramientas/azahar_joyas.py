"""Bisutería a escala sobre HM08, con apoyo en la piel y sobre la camiseta."""
from civil_ropa import *

def anillos(q,S):
    for j in ((23,46) if getattr(ficha,"plata",False) else (17,20,23,40,43,46)):
        origen=q[j]*.54+q[j+1]*.46
        d=u(q[j+1]-q[j])
        e=u(np.cross(d,[0.,1.,0.]))
        b=np.cross(e,d)
        filas=[]
        for t in np.arange(20)*pi/10:
            r=np.cos(t)*e+np.sin(t)*b
            p=S.rayo(origen,r)[0]
            radio=.009 if p is None else np.clip(np.linalg.norm(p-origen),.006,.011)
            filas.append([origen+r*(radio+a)+d*z for z,a in [(-.004,0),(-.0036,.001),(.0036,.001),(.004,0)]])
        pieza('joyas',np.array(filas).reshape(-1,3),rejilla(20,4,True),'oro',j)

def adornos(x,q,prenda):
    S=Sup(x,fs)
    T=Sup(prenda['v'],prenda['f'])
    i=len(piezas)
    anillos(q,S)
    for l in ([] if getattr(ficha,"plata",False) else [-1,1]):
        a=np.array([.074*l,-.048,x[OJOS['l'],2].mean()-.063])
        cordon('joyas',[a+[.009*l*np.sin(t),-.006*np.sin(t),.012*np.cos(t)] for t in np.linspace(0,2*pi,25)],.00163,'oro',5,7)
    h=q[4,2]
    cuellos=[Sup(p['v'],p['f']) for p in piezas if p['n']=='ribete' and p['v'][:,2].mean()>q[11,2]]
    def apoya(p,aire):
        # Lanzar desde arriba y fuera para librar el borde del cuello también en la nuca.
        x,y,z=p
        d=u([x,y+.026,.092*paso(h-.115,h-.008,z)])
        avance=[]
        for sup in [S,T]+cuellos:
            a=sup.rayo(p+d*.045,-d)[0]
            if a is not None:avance.append(np.dot(a-p,d))
        return p+d*np.clip(max(avance,default=0)+aire,-.017,.041)

    def contacto(t,altura):
        d=np.array([np.sin(t),-np.cos(t),0])
        o=np.array([0.,-.028,altura])
        apoyos=[]
        for superficie in (S,T):
            p=superficie.rayo(o+d*.219,-d)[0]
            if p is not None:apoyos.append(np.dot(p-o,d))
        return o+d*(max(apoyos,default=.058)+.0036)
    # Cadena corta. Eslabones alternados sobre la curva remuestreada por distancia.
    c=np.array([contacto(t,h+.001-.043*np.cos(t)) for t in np.arange(144)*pi/72])
    c=alisa_lazo(c,3)
    c=remuestrea(c,60)
    for _ in range(3):
        c=alisa_lazo(np.array([apoya(p,.0051) for p in c]),1)
    c=remuestrea(c,60)
    for j,a in enumerate(c):
        e=u(c[(j+1)%len(c)]-c[j-1])
        d=u(np.cross(e,[0.,0.,1.]))
        b=u(np.cross(e,d)+(-1)**j*.56*d)
        largo=np.linalg.norm(c[(j+1)%len(c)]-a)*.68
        cordon('joyas',[a+e*largo*np.cos(t)+b*.0025*np.sin(t) for t in np.linspace(0,2*pi,10)],.00145 if getattr(ficha,"plata",False) else .00083,'oro',k=4)
    # La cadena larga toma la curva de la nuca y baja en V por delante.
    c=[]
    for t in np.linspace(pi/2,1.5*pi,32):
        c.append(contacto(t,h+.003-.039*np.cos(t)))
    inicio=c[0]
    final=c[-1]
    for signo,origen in [(-1,final),(1,inicio)]:
        lado=[origen]
        for t in np.linspace(.025,1,39):
            a=origen[0]*(1-t**1.25)
            z=h+.003-.162*t
            puntos=[sup.rayo(np.array([a,-.4,z]),np.array([0.,1.,0.]))[0] for sup in (S,T)]
            y=min([p[1] for p in puntos if p is not None],default=origen[1])
            lado.append([a,y-.003,z])
        c.extend(lado[1:] if signo<0 else lado[-2::-1])
    v=alisa_lazo(np.array(c),2)
    for _ in range(3):
        v=alisa_lazo(np.array([apoya(p,.0035) for p in v]),1)
    cordon('joyas',np.vstack([v,v[0]]),.00104,'oro',k=5)
    centro=curva(T,0,h-.172,False,.005)
    cordon('joyas',[centro+[0,0,.009],v[np.argmin(v[:,2])]],.00155,'oro')
    if getattr(ficha,"plata",False):
        a,f=placa(T,h)
    else:a,f=disco(centro,[0,-1.,.04],.0125,.0021,24)
    pieza('joyas',a,f,'oro')
    hereda([(prenda,piezas[i:])])

def placa(tela,h):
    from uniforme import bloque
    v,f=bloque(.016,.038,.0028,.0012,3)
    v+=curva(tela,0,h-.181,False,.005)
    for p in v:
        p[1]+=curva(tela,0,p[2],False,.005)[1]-curva(tela,0,h-.181,False,.005)[1]
    return v,f
