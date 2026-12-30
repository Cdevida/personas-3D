"""Falda de tablas en una sola pieza. El patrón liso cae antes de abrir las tablas."""
from civil_ropa import *
from cuerpo import FC,UVc,W,recorta
import ropa as tela
import os

def reparto(v,q):
    x,y,h=v.T
    pierna=paso(q[0,2]+.025,q[6,2]-.176,h)
    izquierda=paso(-.063,.063,x)
    w=np.zeros((len(v),54))
    w[:,0]=1-pierna
    w[:,6]=pierna*(1-izquierda)
    w[:,29]=pierna*izquierda
    # La vuelta posterior del bajo acompaña la pantorrilla al doblar la rodilla.
    rodilla=paso(q[7,2]+.057,q[7,2]-.119,h)*(.83+.17*paso(-.14,.02,y))
    # La espalda de la falda tiende un paño entre la cadera y el talón.
    # Sin el apoyo superior la tela gira con la rodilla y pasa por dentro del gemelo.
    trasera=paso(-.052,.056,y)
    puente=trasera*np.interp(h,[.31,.41,.54,.67,.8,.93],[.115,.21,.43,.63,.54,0])
    w[:,0]+=puente*pierna
    w[:,[6,29]]*=1-puente[:,None]
    rodilla*=1-.08*trasera
    for j in (6,29):
        w[:,j+1]=rodilla*w[:,j]
        w[:,j]-=w[:,j+1]
    return w

def falda(x,q,cin):
    n=ficha.tablas*4
    m=25
    bajo=ficha.bajo_falda
    a=np.arange(n)[:,None]*2*pi/n
    z=np.broadcast_to(np.linspace(cin-.037,bajo,m),(n,m))
    d=cin-z
    rx=np.interp(d,[0,.04,.135,.215,cin-bajo],[.19,.198,.219,.231,ficha.vuelo])
    ry=np.interp(d,[0,.04,.16,.28,cin-bajo],[.168,.174,.185,.187,ficha.vuelo*.77])
    eje=np.interp(d,[0,.16,.32,cin-bajo],[-.065,-.063,-.042,-.031])
    v=np.stack([rx*np.sin(a),eje-ry*np.cos(a),z],2).reshape(-1,3)
    caras=rejilla(n,m,True)
    ruta=SAL+'caida-falda.npz'
    if os.path.exists(ruta) and np.array_equal(np.load(ruta)['v'],v) and np.array_equal(np.load(ruta)['x'],x):
        caida=np.load(ruta)['caida']
    else:
        campo=tela.campo([tela.cierra(x,fs)],.0035)
        caida=tela.teje('falda',v,caras,v,v[:,2]>cin-.039,.006,campo,(1e-7,1.3e-6,9e-7),90,sub=9,propia=1)
        np.savez(ruta,v=v,x=x,caida=caida)
    v+=.24*(caida-v)
    # Quiebre exterior e interior con el mismo sentido en toda la circunferencia.
    fase=np.arange(n)%4
    radio=np.array([.005,.006,-.005,-.004])[fase,None]*paso(.038,.169,d)
    radio+=.003*np.cos(5*a+3*z)*paso(.08,.38,d)
    v[:,0]+=(radio*np.sin(a)).ravel()
    v[:,1]-=(radio*np.cos(a)).ravel()
    v[:,2]+=(.004*np.sin(a*6)*paso(.31,.67,d)).ravel()
    # La parte de la cinturilla que queda bajo la blusa comparte la pelvis.
    k=paso(.664,.766,v[:,2])
    v[:,0]*=1-.19*k
    v[:,1]-=.17*k*(v[:,1]+.055)
    p=pieza('pantalon',v,caras,'sarga')
    p['w']=reparto(v,q)
    p['w']+=k[:,None]*(np.eye(54)[0]-p['w'])
    uv=np.stack([np.broadcast_to(a*7/(2*pi),z.shape),z/.223],2).reshape(-1,2)[np.array(caras)]
    salto=np.ptp(uv[:,:,0],axis=1)>1
    uv[salto,:,0]+=7*(uv[salto,:,0]<1)
    p['uv']=uv.reshape(-1,2)
    p['col']=np.repeat(np.repeat(np.array([1.,.96,.79,.9])[fase],m)[:,None],3,1)
    # Cinturilla doble y pespunte. El dobladillo es solidario con el último anillo.
    t=np.arange(96)*pi/48
    cen=[]
    for h in [0,.003,.022,.044,.048]:
        cen.append(np.stack([(.171+h*.28)*np.sin(t),-.065+h*.21-(.135+.32*h)*np.cos(t),cin-h+0*t],1))
    vv,f=lamina(np.stack(cen,1),.0025,True)
    pieza('bolsillos',vv,f,'sarga',0)
    for c in (cen[0],cen[-1]):
        cordon('costado',np.vstack([c,c[0]]),.0014,'sarga',0)
    c=v[m-1::m]
    borde=cordon('costado',np.vstack([c,c[0]]),.0017,'sarga')
    borde['w']=reparto(borde['v'],q)
    cordon('costado',[[0,.079,cin-.006],[0,.084,cin-.019],[0,.09,cin-.031]],.002,'sarga',0)


def melena(x,oz):
    for j in range(3):
        a=np.load(SAL+f'lisa{j}.npz')
        v,n,uv,w,f=[a[k] for k in ('v','n','uv','w','f')]
        v[:,2]+=oz-float(np.load(SAL+'anatomia.npz')['oz'])
        pon('melena'+str(j),v,f,'mechon' if j==1 else 'fondo_peinado',uv[f.ravel()],nor=n[f.ravel()])
        pesos=np.zeros((len(v),54))
        pesos[:,[5,4,3]]=w
        piezas[-1]['w']=pesos

def caida(v,q,cin,bajo):
    # Continuar la sección máxima del pecho hasta el vientre y salvar el vuelo de la falda.
    a=np.load(SAL+'polo.npz')['x0']
    x,y,z=v.T
    h=a[:,2]
    ang=np.arctan2(a[:,0],-.055-a[:,1])
    z[:]=h+(bajo-h.min()+.008*np.sin(ang*3))*paso(1.132,h.min(),h)
    k=paso(1.245,1.119,h)
    r=paso(1.133,.751,z)
    vuelo=.004*np.sin(ang*13+z*9)+.003*np.cos(ang*17-z*11)
    x+=k*((.196+.043*r+vuelo)*np.sin(ang)-x)
    y+=k*(-.058-(.194+.005*r+vuelo)*np.cos(ang)-y)
    v+=.59*paso(1.134,1.237,h)[:,None]*(a-v)

def conjunto(x,q,cin):
    from patio_ropa import disco
    falda(x,q,cin)
    centro=x[FC].mean(1)
    sel=(centro[:,2]<ficha.bajo_falda+.148)&(W[:,[6,7,8,9,29,30,31,32]].sum(1)[FC].mean(1)>.45)
    i,f=recorta(FC[sel])
    pon('piernas',x[i],f,'piernas',UVc.reshape(-1,4,2)[sel].reshape(-1,2))
    piezas[-1]['w']=W[i]
    S=Sup(x,fs)
    for j,signo in [(8,-1),(31,1)]:
        def pie(u,y,z):return np.array([signo*(.141+u),y,z])
        filas=[]
        for t in np.arange(48)*pi/24:
            y=-.086-.125*np.sign(np.cos(t))*abs(np.cos(t))**.81
            ancho=.039+.013*paso(-.015,-.132,y)
            u=ancho*np.sign(np.sin(t))*abs(np.sin(t))**.79
            filas.append([pie(u*k,y,.001+h) for k,h in [(.94,0),(1,.003),(1,.013),(.96,.017)]])
        f=rejilla(48,4,True)+[tuple(range(0,192,4)),tuple(range(3,192,4))[::-1]]
        pieza('bota_suela',np.array(filas).reshape(-1,3),f,'napa',j)
        # Banda sobre el empeine y correa posterior, con canto de cuero.
        tira=[]
        for t in np.linspace(0,pi,30):
            fila=[]
            for y in np.linspace(-.141,-.107,6):
                a=pie(-.047*np.cos(t),y,.017)
                p=S.rayo(a+[0,0,.112],np.array([0.,0.,-1.]))[0]
                a[2]=max(.018+.033*np.sin(t),p[2]+.002 if p is not None else .018)
                fila.append(a)
            tira.append(fila)
        paño('bota_cuero',tira,.003,'napa',j)
        a=np.linspace(-pi/2,3*pi/2,36)
        curva=[pie(.042*np.sin(t),-.028+.05*np.cos(t),.086-.019*np.cos(t)) for t in a]
        paño('bota_cuero',[[p,p+[0,0,.016]] for p in curva],.0024,'napa',j)
        for lado in (-1,1):
            paño('bota_cuero',[[pie(lado*.039,y,.018),pie(lado*.042,y,.094)] for y in [-.028,-.007]],.003,'napa',j)
        cordon('bota_canto',[pie(.045,y,h) for y,h in [(-.053,.085),(-.029,.085),(-.029,.106),(-.053,.106),(-.053,.085)]],.0016,'latón',j)
        for u,y,r in [(-.025,-.18,.007),(-.006,-.181,.005),(.008,-.174,.0045),(.023,-.163,.004),(.033,-.151,.0035)]:
            p=S.rayo(pie(u,y,.105),np.array([0.,0.,-1.]))[0]
            if p is not None:disco('bota_uña',np.array(p),np.array([1.,0,0]),np.array([0.,1.,0]),r,.0009,'uña',j,10)
    # Collar sobre la envolvente del cuello y la blusa.
    blusa=next(z for z in piezas if z['n']=='polo')
    tela=Sup(blusa['v'],blusa['f'])
    puntos=[]
    for t in np.arange(42)*2*pi/42:
        d=np.array([np.sin(t),-np.cos(t),0])
        o=np.array([0,-.038,q[4,2]+.009-.076*max(0,np.cos(t))**2])
        hits=[s.rayo(o+d*.36,-d)[0] for s in (S,tela)]
        radio=max([.079]+[(p-o)@d for p in hits if p is not None and (p-o)@d<.185])
        puntos.append(o+d*(radio+.009))
    puntos=np.array(puntos)
    for i in range(2):puntos=.6*puntos+.2*(np.roll(puntos,1,0)+np.roll(puntos,-1,0))
    cordon('joyas',np.vstack([puntos,puntos[0]]),.002,'madera',3)
    for p in puntos:
        filas=[[p+.0074*np.array([np.cos(t)*np.cos(h),np.sin(t)*np.cos(h),np.sin(h)]) for h in np.linspace(-1.54,1.54,6)] for t in np.arange(8)*pi/4]
        pieza('joyas',np.array(filas).reshape(-1,3),rejilla(8,6,True),'madera',3)

def holguras(P,q):
    """Mantener la costura y el bajo en el mismo plano al flexionar la cadera."""
    for z in P:
        v=z['v']
        x,y,h=v.T
        w=z['w']
        if z['n'] in ('polo','ribete','brazos','uña'):
            brazo=w[:,11:29].sum(1)+w[:,34:52].sum(1)
            k=brazo*paso(1.34,1.108,h)*paso(.797,1.009,h)
            x+=.023*np.sign(x)*k
            if z['n']=='uña':continue
            if z['n']=='brazos':
                for j in (11,34):
                    d=u(q[j+1]-q[j])
                    t=(v-q[j])@d
                    interior=(x*q[j,0]>0)&(t<.157)
                    centro=q[j]+t[interior,None]*d
                    centro[:,0]+=.023*np.sign(q[j,0])
                    v[interior]+=.76*(centro-v[interior])
            else:
                x*=1-.049*paso(.104,.198,abs(x))*paso(1.25,1.09,h)*(1-brazo)
                k=paso(.958,.719,h)
                apoyo=reparto(v,q)
                w+=k[:,None]*(apoyo-w)
        if z['n']=='piernas':
            # Conservar el tobillo y el dorso completo hasta las cinco falanges.
            h[:]=np.where(h>.181,.181+.24*(h-.181),h)
            h-=.004*paso(.053,.019,h)
        if z['n']=='bota_cuero':
            x+=.003*np.sign(x)*np.sign(abs(x)-.141)*paso(-.086,-.11,y)
        if z['n'] in ('pantalon','costado') and h.min()<.3:
            zona=paso(.42,.255,h)
            izq=paso(-.101,.101,x)
            base=np.zeros_like(w)
            base[:,7]=1-izq
            base[:,30]=izq
            w+=.39*zona[:,None]*(base-w)
            y+=.013*zona*paso(-.04,.144,y)
            h+=.010*zona
