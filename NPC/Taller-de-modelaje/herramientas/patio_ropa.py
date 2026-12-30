"""Prendas del Patio del Níspero sobre los patrones simulados de Azahar."""
from azahar_ropa import *
from azahar_ropa import materiales as tejidos

def materiales(T):
    tejidos(T)
    for n in ('cuerpo','cabeza','mechon'):T[n]=((1.,1.,1.),*T[n][1:])
    for n,c,r,m in [('correa',(.083,.033,.019),.67,0),('acero',(.69,.7,.71),.29,.94),('esfera',(.85,.82,.75),.36,.1),('hilo vaquero',(.39,.36,.33),.88,0),('botón al tono',np.array(ficha.algodon)*.52,.47,0)]:
        T[n]=(c,r,m,None,None,1)
    if ella:
        T['piernas']=T['cuerpo']
        T['uña']=(ficha.esmalte,.31,0,None,None,1)
        T['canalé']=(ficha.algodon,.86,0,'fibra','sarga_n',.29)
    else:
        for n,c in [('napa',(.135,.059,.03)),('cordón',(.225,.103,.041)),('suela',(.62,.49,.35))]:
            T[n]=(c,*T[n][1:])
        T['napa']=(*T['napa'][:4],'cuero_n',.35)

def disco(n,centro,e,b,r,h,mat,j=None,m=24):
    eje=np.cross(e,b)
    v=[centro+r*(e*np.cos(t)+b*np.sin(t))+eje*z for t in np.arange(m)*2*pi/m for z in [0,h]]
    f=[a[::-1] for a in rejilla(m,2,True)]+[tuple(range(0,m*2,2))[::-1],tuple(range(1,m*2,2))]
    return pieza(n,np.array(v),f,mat,j)

def reloj(x,q):
    j=35
    d=u(q[j]-q[j+1])
    o=q[j+1]+d*.039
    b=u(np.cross(d,[1,-.38,0]))
    e=np.cross(b,d)
    S=Sup(x,fs)
    filas=[]
    for t in np.arange(48)*pi/24:
        r=e*np.cos(t)+b*np.sin(t)
        fila=[]
        for z in [-.010,0,.010]:
            a=o+d*z
            p=S.rayo(a,r)[0]
            radio=.034 if p is None else np.clip((p-a)@r,.025,.048)
            fila.append(a+r*(radio+.002))
        filas.append(fila)
    v,f=lamina(np.array(filas),.002,True)
    pieza('joyas',v,f,'correa',j)
    c=filas[0][1]+e*.001
    disco('joyas',c,b,d,.021,.008,'acero',j,40)
    c=c+e*.008
    disco('joyas',c,b,d,.018,.0006,'esfera',j,36)
    for i in range(12):
        t=i*pi/6
        r=d*np.cos(t)+b*np.sin(t)
        cordon('joyas',[c+r*a+e*.0009 for a in [.014,.017]],.00055,'oro',j,4)
    for t,l in [(1.2,.015),(-.98,.011)]:
        cordon('joyas',[c+e*.001,c+e*.001+(d*np.cos(t)+b*np.sin(t))*l],.00081,'correa',j,5)

def nauticos(q):
    zapatillas(q)
    piezas[:]=[p for p in piezas if p['n']!='bota_cordón']
    for j in (8,31):
        a=q[j]*[1,1,0]
        d=u((q[j+1]-q[j])*[1,1,0])
        b=np.cross([0,0,1.],d)
        z=next(z for z in piezas if z['n']=='bota_cuero' and z['hueso']==j)
        v=z['v']
        v[:,2]-=.013*paso(.065,.102,v[:,2])*paso(.106,.06,(v-a)@d)
        S=Sup(v,z['f'])
        def empeine(x,y):
            p=a+x*b+y*d+[0,0,.2]
            h=S.rayo(p,[0,0,-1])[0]
            return (h if h is not None else p-[0,0,.12])+[0,0,.002]
        for s in (-1,1):
            for y in (.082,.108):
                c=empeine(s*.023,y)
                cordon('bota_canto',[c+.004*(np.cos(t)*b+np.sin(t)*d) for t in np.linspace(0,2*pi,14)],.001,'oro',j,5)
            cordon('bota_cordón',[empeine(s*.024,.107),empeine(0,.098),empeine(-s*.024,.082)],.0024,'cordón',j)
            cordon('bota_cordón',[a+s*b*.047+d*t+[0,0,.063] for t in np.linspace(-.025,.082,8)],.0019,'cordón',j)
        L=np.linalg.norm((q[j+1]-q[j])*[1,1,0])*1.52
        cordon('bota_canto',[empeine(.038*np.sin(t),.11+(L-.128)*np.cos(t)) for t in np.linspace(-1.64,1.64,42)],.0013,'suela',j)

def pinzas(q):
    cin,S=vaqueros(q)
    p=next(z for z in piezas if z['n']=='pantalon')
    v=p['v']
    p['col']=.85+.14*p['col']
    for j in (6,29):
        k=v[:,0]*q[j,0]>0
        x,y,h=v[k].T
        eje=np.interp(h,q[j:j+3,2][::-1],q[j:j+3,0][::-1])
        raya=np.exp(-abs(x-eje)/.012)*paso(.01,-.05,y)
        pinza=paso(cin-.29,cin-.06,h)
        v[k,1]-=raya*(.005+.007*pinza)*paso(.11,.18,h)
        p['col'][k]*=(1+.09*raya-.19*pinza*np.exp(-abs(x-eje-.012)/.009))[:,None]
    for parte in piezas:
        if parte['n'] in ('pantalon','bragueta','bolsillos','costado'):
            h=parte['v'][:,2]
            parte['v'][:,:2]*=1-.18*paso(cin-.14,cin-.038,h)[:,None]
            h[:]=np.maximum(.074,h-.013*paso(.24,.09,h))
    return cin,S

def solapas(c,S):
    alto=c[:,2].min()
    for lado in (-1,1):
        filas=[]
        for t in np.linspace(0,1,23):
            ang=.12+3.022*t
            punto=c[np.argmin((np.arctan2(c[:,0]*lado,-c[:,1]-.026)-ang)**2)]
            d=np.array([lado*np.sin(ang),-np.cos(ang),0])
            a=punto-d*.005+[0,0,.008]
            b=punto+d*.035+[0,0,-.023]
            b+=np.array([lado*.035,-.028,-.033])*paso(.38,0,t)
            b[1]=min(b[1],curva(S,b[0],b[2])[1]-.006) if t<.24 else b[1]
            filas.append([a,a+d*.010+[0,0,.003],.42*a+.58*b+d*.007,b])
        paño('ribete',np.array(filas),.0024,'punto')
        cordon('ribete',[fila[-1] for fila in filas],.0011,'canalé')
    z=alto-.091
    proyeccion(S,'ribete',[(-.016,z),(-.016,alto),(.016,alto),(.016,z)],'canalé',.002)
    for h in (alto-.018,alto-.062):
        a=curva(S,0,h,False,.006)
        disco('ribete',a,np.array([1.,0,0]),np.array([0.,0,1]),.006,.002,'botón al tono')

def vestir(x,q,E):
    cin,S=pinzas(q) if not ella else (q[0,2]+ficha.talle,None)
    superior(q,cin,S)
    if ella:
        from patio_falda import vestir_falda
        vestir_falda(x,q,cin)
        zapatillas(q)
    else:
        reloj(x,q)
        nauticos(q)
    E['saliente']=0.

def superior(q,cin,S):
    v,f,w,_=patron('polo')
    e=vecinos(f,len(v))
    base=np.load(SAL+'polo.npz')['x0']
    v=alisa(v,e,5,.53)
    x,y,z=v.T
    h=q[11,2]
    bajo=cin-ficha.largo_camiseta
    if not ella:
        # Desarrollar el bajo por la tangente a la barriga, sin ceñir el retorno inferior.
        k=paso(cin+.138,cin-.012,z)
        ang=np.arctan2(base[:,0]/.19,-base[:,1]/np.where(base[:,1]<0,.24,.14))
        perfil=.209-.011*paso(cin+.063,bajo,z)
        pliegue=.004*np.sin(92*z+3*np.cos(ang*3)+.6*np.sin(ang*9))*paso(.23,.85,abs(ang))
        x+=k*((perfil+pliegue)*np.sin(ang)-x)
        y+=k*(-(.155+.135*paso(-.6,.85,np.cos(ang))+pliegue)*np.cos(ang)-y)
        z+=k*(bajo+.003*np.sin(ang*4)-base[:,2].min()+.48*(base[:,2]-z))
        w+=k[:,None]*(np.eye(54)[0]-w)
        v[:]=alisa(v,e,9,.5)
    else:
        # Acortar el patrón descartando la parte que quedaría dentro de la falda.
        nivel=np.minimum(z-cin+.022,np.maximum(1.34+1.6*abs(x)-z,y+.045))
        rec=divide(dict(v=v,f=f,w=w,uv=mapa(v,f)),nivel,'punto','punto')[0]
        v,f,w=[rec[k] for k in ('v','f','w')]
        f=[(a[0],a[j],a[j+1]) for a in f for j in range(1,len(a)-1)]
        x,y,z=v.T
        k=paso(cin+.153,cin+.037,z)
        ang=np.arctan2(x/.166,-(y+.041)/.12)
        holgura=paso(cin-.002,cin+.041,z)
        onda=.009*np.sin(ang*13+z*28)*holgura
        x+=k*((.145+.034*holgura+onda)*np.sin(ang)-x)
        y+=k*(-.048-(.098+.04*holgura+onda)*np.cos(ang)-y)
        w+=k[:,None]*(np.eye(54)[0]-w)
        v[:]=alisa(v,vecinos(f,len(v)),11,.56)
    apoyo=Sup(np.load(SAL+'maniqui.npy'),fs)
    for _ in range(0 if ella else 4):
        d,_,n=apoyo.dist(v)
        v+=n*(np.maximum(.003-d,0)*(d>-.022))[:,None]
    if not ella:
        v,f,w=continuo(v,f,w,cin+.092,bajo+.016)
        x,y,z=v.T
    bordes=lazos(v,f)
    for l in bordes:
        if abs(x[l].mean())<.105:continue
        j=34 if x[l].mean()>0 else 11
        eje=u(q[j+1]-q[j])
        c=q[j]+eje*(.18 if not ella else .147)
        r=v[l]-c
        radial=u(r-(r@eje)[:,None]*eje)
        v[l]=c+radial*(.076 if not ella else .067)
        w[l]=np.eye(54)[j]
    fijado=np.zeros(len(v),bool)
    for l in bordes:fijado[l]=True
    v[:]=alisa(v,vecinos(f,len(v)),6,.47,fijado)
    for l in bordes:
        if z[l].mean()<cin+.018:z[l]=bajo+(.016 if not ella else 0)+.004*np.cos(17*x[l]+8*y[l])
    if ella:
        # Caída suave entre los dos lados del pecho.
        y-=paso(.091,.018,abs(x))*paso(-.065,-.124,y)*paso(1.364,1.31,z)*paso(cin+.032,cin+.13,z)*np.maximum(0,.179+y)
        v[:]=alisa(v,vecinos(f,len(v)),9,.58,fijado)
    prenda=pieza('polo' ,v,f,'punto')
    prenda['w']=w
    inicio=len(piezas)
    for l in bordes:
        if len(l)<16:continue
        c=alisa_lazo(remuestrea(v[l],72),2)
        manga=abs(c[:,0].mean())>.105
        cuello=c[:,2].mean()>h and not manga
        if cuello and not ella:solapas(c,Sup(v,f))
        if manga:
            j=34 if c[:,0].mean()>0 else 11
            eje=u(q[j+1]-q[j])
            exterior=u(c-c.mean(0))
            b=c+exterior*.003
            a=b-eje*(.012 if ella else .024)
            vv,g=lamina(np.stack([a,b,b+eje*.003-exterior*.004],1),.0014,True)
            pieza('ribete',vv,g,'canalé',j)
            c=a
        cordon('ribete',np.vstack([c,c[0]]),.002 if cuello else .0016,'canalé')
    hereda([(prenda,piezas[inicio:])])
    corregir_pesos(q,cin)

def continuo(v,f,w,h,bajo):
    # Sustituir solo el retorno bajo el abdomen por una caída desde el máximo contorno.
    parte=divide(dict(v=v,f=f,w=w,uv=mapa(v,f)),v[:,2]-h,'punto','punto')[0]
    v,f,w=[parte[k] for k in ('v','f','w')]
    borde=next(l for l in lazos(v,f) if v[l,2].max()<h+.002)
    a=alisa_lazo(v[borde],3)
    v[borde]=a
    u0=a[:,0];s=a[:,1]
    ang=np.arctan2(u0,-s)
    filas=[v];pesos=[w]
    prev=borde
    from collections import Counter
    aristas={(i,j) for cara in f for i,j in zip(cara,np.roll(cara,-1))}
    rev=(int(prev[0]),int(prev[1])) in aristas
    for t in np.linspace(0,1,25)[1:]:
        altura=h+t*(bajo-h)+t*.004*np.cos(ang*3)
        ondula=.005*np.sin(altura*73+3*np.cos(ang*3)+.8*np.sin(ang*7))*paso(.19,1.26,abs(ang))*np.sin(t*pi)
        curva=a.copy()
        curva[:,0]+=np.sin(ang)*ondula
        curva[:,1]-=np.cos(ang)*ondula
        curva[:,1]+=t*t*.026*paso(-.07,-.28,s)
        curva[:,2]=altura
        ix=np.arange(len(a))+sum(map(len,filas))
        for cara in zip(prev,np.roll(prev,-1),np.roll(ix,-1),ix):f.append(cara[::-1] if rev else cara)
        filas.append(curva)
        pesos.append(w[borde]*(1-t)+np.eye(54)[0]*t)
        prev=ix
    return np.vstack(filas),[(a[0],a[j],a[j+1]) for a in f for j in range(1,len(a)-1)],np.vstack(pesos)
