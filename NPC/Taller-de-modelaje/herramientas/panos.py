"""Desarrollo por paños sobre la prenda ya reducida, en metros."""
import numpy as np
from anat import paso
from fichero import ficha

def corta(z,E):
    v=z['v']
    n=z['n']
    q=E['q']
    longitudes=np.array(list(map(len,z['f'])))
    i=np.concatenate(z['f'])
    inicios=np.cumsum(longitudes)-longitudes
    def media(a):return np.repeat(np.add.reduceat(a,inicios)/longitudes,longitudes)
    x,y,h=v[i].T
    X,Y,H=map(media,(x,y,h))
    panel=np.full(len(i),{'casco':1,'polo':7,'pantalon':19,'cargo':29,'puno':37}.get(n,43))
    panel+=2*(X>0)
    a=x.copy();b=h.copy()
    if n=='casco':
        # Gajos desde la coronilla hasta el vivo. La distancia meridiana sigue la cúpula.
        t=np.arctan2(x/.111,-(y+.055)/.142)
        g=np.rint(np.arctan2(X/.111,-(Y+.055)/.142)*3/np.pi)
        d=(t-g*np.pi/3+np.pi)%(2*np.pi)-np.pi
        r=np.hypot(x,y+.055)
        a=r*d
        b=-.14*np.arctan2(r,h-E['oz'])
        panel=1+(g.astype(int)%6)
    elif n in ('polo','pantalon','puno'):
        pierna=n=='pantalon'
        manga=np.ones(len(i),bool) if n!='polo' else media(z['w'][i][:,[11,12,34,35]].sum(1))>.49
        for lado,s in ((-1,0),(1,23)):
            m=(X*lado>=0)&manga
            j=(6 if pierna else 11)+s
            centros=q[j:j+3][::-1]
            cx,cy=[np.interp(h,centros[:,2],centros[:,k]) for k in (0,1)]
            if pierna:
                cy-=.008
                cx*=1-.15*paso(.7,.95,h)
            # Dos medios cilindros. El corte sólo cambia al cruzar el canto.
            espalda=media(y-cy)>0
            signo=np.where(espalda,-1,1)
            t=np.arctan2(signo*(x-cx),-signo*(y-cy))
            radio=.060 if not pierna else .079+.018*paso(.54,.84,h)
            a[m]=(t*radio)[m]
            panel[m]+=espalda[m]+4
            if pierna:
                cintura=paso(.79,.95,h)
                a[m]+=(cintura*(signo*(x-cx)-a))[m]
        tronco=~manga
        a[tronco]=np.where(Y[tronco]>-.025,-x[tronco],x[tronco])
        panel[tronco]+=(Y[tronco]>-.025)
        if n=='polo' and abs(q[11,0])>.176:
            # Reservar tejido bajo la manga del dorsal ancho. La zona de giro se
            # desarrolla con longitud extra según cuánto levanta el brazo cada punto.
            t=z['w'][i][:,[11,12,34,35]].sum(1)
            lateral=tronco&(abs(X)>.109)
            a[lateral]=(.137*np.arctan2(y+.020,abs(x))*np.sign(X))[lateral]
            panel[lateral]+=17
            k=paso(.02,.089,q[11,2]-h)*paso(.25,.16,q[11,2]-h)*paso(.23,.16,abs(x))
            b+=.078*k*np.where(manga,1-t,t)
    else:
        # Plano dominante sólo en las piezas pequeñas.
        c=v[i[inicios]];d=v[i[inicios+1]];e=v[i[inicios+2]]
        k=np.repeat(abs(np.cross(d-c,e-c)).argmax(1),longitudes)
        a=np.where(k==0,y,x);b=np.where(k==2,y,h)
        panel+=k*4+int(abs(v[:,2].mean())*53)
    ang=.22*np.sin(panel*2.4)
    u=a*np.cos(ang)-b*np.sin(ang)
    w=a*np.sin(ang)+b*np.cos(ang)
    return np.stack([u,w],1)/np.array(ficha.repeticion)+np.stack([panel*.317,panel*.713],1)%1
