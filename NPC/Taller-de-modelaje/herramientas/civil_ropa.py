"""Ropero. Las dos capas comparten el patrón simulado y los pesos de la sisa."""
from mats import *
from civil_caida import delantero,hombro,raya
from prendas import divide
from mathutils.kdtree import KDTree
ella=ficha.sexo=='M'
abrigo='cazadora' if ella else 'chaqueta'
ext='detalle_abrigo'
tela='cuero usado' if ella else 'lana'
camisa='algodón' if ella else 'popelín'
vaquero='denim' if ella else 'lana'
def materiales(T):
    for n,c,r,m,normal in [
        ('cuero usado',(.053,.049,.047),.79,0,'cuero_n'),('denim',(.019,.018,.021),.84,0,'sarga_n'),
        ('lana',(.018,.021,.033),.96,0,'sarga_n'),('algodón',(.79,.775,.74),.89,0,'pique_n'),
        ('popelín',(.41,.576,.76),.76,0,'pique_n'),('seda',(.089,.008,.019),.82,0,'sarga_n'),
        ('latón',(.35,.235,.126),.39,.75,None),('roce',(.099,.064,.038),.73,0,None),
        ('pespunte',(.049,.044,.04) if ella else (.016,.026,.056),.79,0,None)]:
        T[n]=(c,r,m,'fibra' if n in ('cuero usado','lana') else None,normal,.64)
    T['mechon']=(((.53,.426,.365) if ella else ficha.matiz_pelo),*T['mechon'][1:])
    if ella:T['cabeza']=((.99,.944,.906),*T['cabeza'][1:])

def mapa(v,f):
    return np.c_[v[:,0]+.68*v[:,1],v[:,2]+.32*v[:,1]][np.concatenate(f)]/.075

def pieza(n,v,f,mat,h=None):
    pon(n,v,f,mat,mapa(v,f),ref='tela',hueso=h)
    return piezas[-1]

def cordon(n,c,r,m,h=None,k=6):
    v,f=tubo(c,r,k)
    return pieza(n,v,f,m,h)

def paño(n,a,g,m,h=None):
    v,f=lamina(np.asarray(a),g)
    return pieza(n,v,f,m,h)

def recortar(z,d):
    return divide(z,d,z['mat'],z['mat'])[0]

def patron(nombre):
    a=np.load(SAL+nombre+'.npz')
    f=pickle.load(open(SAL+nombre+'.pkl','rb'))
    v=a['v']
    return v,f,a['w'],float(a['CIN'])

def curva(S,x,z,atras=False,aire=.002):
    s=1 if atras else -1
    p=S.rayo(np.array([x,.48*s,z]),np.array([0.,-s,0.]))[0]
    if p is not None:return np.array(p)+[0,aire*s,0]
    return np.array(S.cerca(np.array([[x,.16*s,z]]))[0][0])+[0,aire*s,0]

def linea(S,pts,atras=False,d=.002,n=16):
    return np.array([curva(S,x,z,atras,d) for a,b in zip(pts,pts[1:]) for x,z in np.linspace(a,b,n,endpoint=False)]+[curva(S,*pts[-1],atras,d)])

def proyeccion(S,n,pts,mat,g=.002,atras=False):
    a,b,c,d=pts
    tira=[[curva(S,x,z,atras,.0028) for x,z in np.linspace(i,j,10)] for i,j in zip(np.linspace(a,d,9),np.linspace(b,c,9))]
    return paño(n,tira,g,mat)

def hereda(zonas):
    for fuente,lista in zonas:
        t=KDTree(len(fuente['v']))
        for i,v in enumerate(fuente['v'].tolist()):t.insert(v,i)
        t.balance()
        for z in lista:
            if z.get('w') is not None:continue
            if z.get('hueso') is not None:z['w']=np.eye(54)[[z['hueso']]*len(z['v'])]
            else:
                z['w']=np.array([sum(fuente['w'][i]/(.0001+d) for _,i,d in t.find_n(v,4)) for v in z['v'].tolist()])
                z['w']/=z['w'].sum(1,keepdims=True)

def vestir(x,q,E):
    p,f,w,cin=patron('polo')
    v,g,b,_=patron('pantalon')
    h=q[11,2]
    brazo=w[:,[11,12,13,34,35,36]].sum(1)
    cuerpo=paso(.64,.13,brazo)
    zonas=[]
    # Largo del bajo y recogida del tejido sobre la caña.
    v[:,2]=np.maximum(v[:,2]+(-.001 if ella else -.008)*paso(.28,.06,v[:,2]),.091 if ella else .065)
    inicio=len(piezas)
    if ella:v[:,:2]*=1-.12*paso(cin-.056,cin-.006,v[:,2:3])
    if not ella:raya(v,q,.007)
    pantalon=pieza('pantalon',v,g,vaquero)
    pantalon['w']=b
    S=Sup(v,g)
    for l in (-1,1):
        a,bx=l*.035,l*.136
        alto=cin-.056
        pts=[(a,alto),(bx,alto-.006),(bx,alto-.098),(.083*l,alto-.121),(a,alto-.097),(a,alto)]
        if ella:
            proyeccion(S,'bolsillos',[pts[i] for i in (0,1,2,4)],vaquero,.0015,True)
            cordon('bolsillos',linea(S,pts,True,.004),.0013,'pespunte')
        else:cordon('bolsillos',linea(S,pts[:2],True,.002),.0025,'pespunte')
        cordon('bolsillos',linea(S,[(l*.077,cin-.025),(l*.135,cin-.084)]),.002,'pespunte')
        k=v[:,0]*l>0
        cost=[]
        for z in np.linspace(v[:,2].min()+.01,cin-.03,70):
            a=v[k&(abs(v[:,2]-z)<.012)]
            if len(a):cost.append(a[np.argmax(l*a[:,0])]+[.0006*l,0,0])
        cordon('costado',cost,.0012,'pespunte')
    cordon('bragueta',linea(S,[(.014,cin-.015),(.012,cin-.106),(0,cin-.123)]),.0016,'pespunte')
    if not ella:cinto(S,cin)
    zonas.append((pantalon,piezas[inicio:]))
    # Se recorta sobre el paño continuo. Los vértices nuevos interpolan peso y UV.
    p=alisa(p,vecinos(f,len(p)),3,.43)
    if not ella:apoya_camisa(p,cin,cuerpo)
    if ella:
        ajustar_bajos(p,v,cin,cuerpo,q)
        k=paso(cin+.10,cin,p[:,2])*cuerpo
        p+=(alisa(p,vecinos(f,len(p)),17,.53)-p)*k[:,None]
    N=normales(p,f)
    bajo=cin-(.039 if ella else .018)
    z=p[:,2]
    nivel=z-bajo+.6*paso(.11,.55,brazo)
    interior=dict(v=p.copy(),w=w,f=f,uv=mapa(p,f),mat=camisa,n='polo',hueso=None,ref='tela',nor=None,col=None)
    interior=recortar(interior,nivel)
    if not ella:
        x0,y0,z0=interior['v'].T
        abertura_cuello=h+.053+.45*abs(x0)+.07*paso(-.086,-.013,y0)-z0
        interior=recortar(interior,abertura_cuello)
    if not ella:interior=recortar(interior,nivel_manga(interior['v'],interior['w'],q,.004))
    if ella:
        a=interior['w'][:,[11,12,13,34,35,36]].sum(1)
        interior=recortar(interior,np.maximum(interior['v'][:,2]-h+.118,.48-a))
    else:
        iv=interior['v']
        iv[:,:2]*=1-.14*(paso(cin+.065,cin,iv[:,2])*paso(.6,.11,interior['w'][:,[11,12,34,35]].sum(1)))[:,None]
    inicio=len(piezas)
    piezas.append(interior)
    Si=Sup(interior['v'],interior['f'])
    for l in lazos(interior['v'],interior['f']):
        a=interior['v'][l]
        if len(a)<15:continue
        c=alisa_lazo(remuestrea(a,96),3)
        if not ella and c[:,2].mean()>h:continue
        cordon('ribete',np.vstack([c,c[0]]),.005 if c[:,2].mean()>h else .002,camisa)
    if not ella:camiseria(Si,q,cin,h)
    zonas.append((interior,piezas[inicio:]))
    # Espesor y holgura. La cara interior coincide en la costura, la exterior vuela.
    d=.011 if ella else .015
    r=p+N*d
    r[:,2]+=.004*paso(h-.04,h+.05,z)
    bajo=cin+(.002 if ella else -.095)
    if ella:delantero(r,q,cuerpo,cin)
    else:
        hombro(r,q)
        r[:,2]-=.062*paso(cin+.11,cin-.10,z)*cuerpo
        frente=paso(-.065,-.127,p[:,1])*cuerpo*paso(h-.02,h-.14,z)
        objetivo=-.179+.011*paso(h-.15,cin-.05,z)+.021*(p[:,0]/.15)**2
        r[:,1]+=(objetivo-r[:,1])*frente*paso(.166,.098,abs(r[:,0]))*.89
    # Una pizca de desgaste en los codos y los bordes.
    ini=len(piezas)
    a=dict(interior,v=r,w=w,f=f,uv=mapa(p,f),n='exterior',mat=tela)
    a=recortar(a,r[:,2]-bajo+.6*paso(.09,.45,brazo))
    a=recortar(a,nivel_manga(a['v'],a['w'],q,.013 if ella else .024))
    X,Y,Z=a['v'].T
    hueco=abertura(Z,h,cin)
    a=recortar(a,np.maximum(abs(X)-hueco,Y+.036))
    if not ella:
        X,Y,Z=a['v'].T
        hueco=np.maximum(np.abs(np.abs(X)-.146)-.0035*paso(bajo+.137,bajo,Z),.04-Y)
        a=recortar(a,hueco)
        X,Y,Z=a['v'].T
        X-=np.sign(X)*.0035*paso(.037,0,abs(X))*paso(cin+.119,cin+.068,Z)*paso(-.065,-.105,Y)
        Z+=.009*paso(.115,.19,abs(X))*paso(h-.029,h+.045,Z)
    piezas.append(a)
    if ella:
        X,Y,Z=a['v'].T
        desgaste=np.exp(-((Z-q[12,2])/.046)**2)*paso(.16,.21,abs(X))*paso(-.024,.028,Y)
        ruido=.68+.28*np.sin(X*511+Z*305)*np.cos(Y*645)
        canto=paso(.012,.001,abs(abs(X)-abertura(Z,h,cin)))*paso(-.07,-.12,Y)
        canto+=paso(.014,0,Z-bajo)*paso(.17,.14,abs(X))
        a['col']=np.array([.49,.51,.55])+(desgaste+canto)[:,None]*ruido[:,None]*[1.65,.83,.36]
    So=Sup(a['v'],a['f'])
    puños(a,q)
    for l in lazos(a['v'],a['f']):
        c=a['v'][l]
        if len(c)<12:continue
        t=alisa_lazo(remuestrea(c,340 if len(c)>200 else 72),2)
        cordon(ext,np.vstack([t,t[0]]),.0025,tela)
    if ella:cazadora(So,h,cin,bajo,q)
    else:americana(So,h,cin,bajo,q)
    zonas.append((a,piezas[ini:]))
    def profundidad(z):
        X,Y,Z=z['v'].T
        return np.min(Y[(abs(X)<.125)&(abs(Z-h+.135)<.045)])
    E['saliente']=max(.0,profundidad(interior)-profundidad(a))
    hereda(zonas)
    corregir_pesos(q,cin)
    zapatos(q)

def abertura(z,h,cin):
    if ella:return .055+.020*paso(h-.10,h+.02,z)+.006*paso(cin+.10,cin,z)
    return .003+.082*paso(cin+.066,h+.05,z)+.035*paso(cin-.023,cin-.101,z)

def cazadora(S,h,cin,bajo,q):
    for l in (-1,1):
        z=np.linspace(bajo+.004,h+.004,116)
        c=np.array([curva(S,l*(abertura(y,h,cin)+.003),y,False,.002) for y in z])
        cordon(ext,c,.003,'roce')
        cordon(ext,c+[0,-.003,0],.00165,'latón')
        for p in c[::2]:cordon(ext,[p+[-.002,-.004,0],p+[.002,-.004,0]],.0011,'latón',k=4)
        if l>0:
            p=c[1]+[0,-.006,-.013]
            v,f=bloque(.010,.033,.004,.001,2)
            pieza(ext,v+p,f,'latón')
        b=linea(S,[(l*.129,cin+.052),(l*.105,cin+.157)],False,.004,27)
        cordon(ext,b,.006,'cuero2')
        cordon(ext,b+[.004*l,-.005,0],.0014,'roce')
        cordon(ext,b+[0,-.005,0],.0016,'latón')
        cordon(ext,b[-5:]+[0,-.008,0],.003,'latón')
        pts=[(.076*l,h+.069),(.103*l,h+.056),(.149*l,h-.021),(.071*l,h+.001)]
        proyeccion(S,ext,pts,tela,.004)
        cordon(ext,linea(S,pts[1:],False,.007),.0017,'roce')
        cordon(ext,linea(S,[(l*.083,cin+.012),(l*.104,h-.077)],True),.0015,'pespunte')
        cordon(ext,linea(S,[(.063*l,bajo+.023),(.13*l,bajo+.021)],False,.004),.0019,'roce')
    cordon(ext,linea(S,[(-.135,h-.068),(0,h-.049),(.135,h-.068)],True),.0016,'roce')
    cordon(ext,linea(S,[(-.137,bajo+.029),(.137,bajo+.029)],True),.002,'pespunte')

def zapatos(q):
    for j in (8,31):
        a=q[j]
        d=q[j+1]-a
        d[2]=0
        d=u(d)
        e=np.cross([0,0,1.],d)
        l=np.sign(a[0])
        L=np.linalg.norm(q[j+1,:2]-a[:2])*(1.71 if ella else 1.65)
        def pie(x,y,z):
            return a*[1,1,0]+x*e+y*d+[0,0,z]
        def horma(n,mat,perfiles):
            m=52
            anillos=[]
            for z,talon,punta,ancho in perfiles:
                fila=[]
                for t in np.arange(m)*2*pi/m:
                    y=(punta+talon)*.5+(punta-talon)*.5*np.sign(np.cos(t))*abs(np.cos(t))**(1.30 if ella else .81)
                    x=ancho*np.sign(np.sin(t))*abs(np.sin(t))**(.91 if ella else .79)*(.89+.11*np.sin(y/L*2.7))
                    fila.append(pie(x,y,z+.01*max(0,(y/L-.68)/.32)**2))
                anillos.append(fila)
            f=rejilla(m,len(perfiles),True)
            f.extend([tuple(range(0,m*len(perfiles),len(perfiles)))[::-1],tuple(range(len(perfiles)-1,m*len(perfiles),len(perfiles)))])
            pieza('bota_'+n,np.transpose(anillos,(1,0,2)).reshape(-1,3),[a[::-1] for a in f],mat,j)
        w=.050 if ella else .056
        horma('suela','suela',[(0,-.063,.026,w*.92),(.004,-.066,.028,w*.95),(.023,-.067,.028,w*.94)])
        horma('suela','suela',[(.001,-.064,L,w),(.007,-.068,L+.003,w+.002),(.015 if ella else .018,-.068,L+.003,w+.002),(.019 if ella else .023,-.067,L,w)])
        p=[(.016 if ella else .019,-.064,L-.002,w),(.035,-.065,L-.003,w),(.049,-.064,L-.007,w-.001),(.057,-.061,L-.019,w-.002),(.064,-.06,.153,w-.003),(.079,-.055,.10,w-.005),(.092,-.052,.068,w-.006)]
        if ella:p=[(z-.007*paso(.022,.055,z),t,a,b) for z,t,a,b in p]
        if ella:p.extend([(.118,-.048,.052,.045),(.167,-.051,.051,.047),(.176,-.05,.05,.046)])
        horma('cuero','cuero',p)
        if ella:
            for lado in (-1,1):
                paño('bota_elastico',[[pie(lado*(.042+.001*np.sin(t*pi)),y,.078+.093*t) for y in np.linspace(-.024,.024,7)] for t in np.linspace(0,1,8)],.0018,'goma',j)
        else:
            for t in np.linspace(0,1,5):
                y=.124-.056*t
                z=.078+.021*t
                for s in (-1,1):
                    cordon('bota_cordón',[pie(s*.023,y,z-.006),pie(0,y-.004,z+.003),pie(-s*.023,y-.010,z-.003)],.00185,'cordón',j)

def ajustar_bajos(p,v,cin,cuerpo,q):
    # Envolvente del cinturón por sectores. Se prolonga hacia arriba sin seguir los pliegues del pantalón.
    x,y,z=p.T
    c=-.024
    ang=np.arctan2(x,c-y)
    a=np.arctan2(v[:,0],c-v[:,1])
    rad=np.hypot(v[:,0],c-v[:,1])
    centros=np.linspace(-np.pi,np.pi,85)
    tope=np.array([rad[(np.cos(a-t)>.995)&(v[:,2]>cin-.042)].max() for t in centros])
    for _ in range(3):tope=(np.roll(tope,1)+2*tope+np.roll(tope,-1))/4
    R=np.hypot(x,c-y)
    k=paso(cin+.168,cin-.008,z)*cuerpo
    radio=np.interp(ang,centros,tope)+.003+.0017*np.sin(ang*11+z*46)
    objetivo=radio+np.maximum(0,R-radio)*.25
    p[:,:2]+=np.c_[np.sin(ang),-np.cos(ang)]*((objetivo-R)*k)[:,None]

def nivel_manga(v,w,q,margen):
    altura=np.ones(len(v))
    for j in (12,35):
        d=u(q[j]-q[j+1])
        k=w[:,j:j+2].sum(1)>.55
        altura[k]=(v[k]-q[j+1])@d-margen
    return altura

def puños(a,q):
    for l in lazos(a['v'],a['f']):
        v=a['v'][l]
        if abs(v[:,0].mean())<.155 or len(l)<15:continue
        j=12 if v[:,0].mean()<0 else 35
        d=u(q[j]-q[j+1])
        c=alisa_lazo(remuestrea(v,48),3)
        r=c.mean(0)
        t=r+1.035*(c-r)
        V,F=lamina(np.stack([t,t+d*.007,t+d*.033],1),.002,True)
        pieza(ext,V,F,tela,j)
        cordon(ext,np.vstack([t,t[0]])+.028*d,.0013,'pespunte',j)

def corregir_pesos(q,cin):
    # Las costuras del bajo se acercan al puño pero pertenecen siempre al torso.
    for a in piezas:
        if a['n'] not in (ext,'ribete','polo','exterior'):continue
        w=a['w']
        x,y,z=a['v'].T
        if a['n']==ext and z.max()>cin+.19 or a['n']=='ribete' and z.mean()<cin+.05:
            k=(z<q[11,2]-.115)&(abs(x)<abs(q[11,0])+.044)
            if a['n']==ext and abs(x.mean())>.16:continue
            w[k,11:29]=0
            w[k,34:52]=0
            w[k,0]+=np.maximum(0,1-w[k].sum(1))
        if a['n']=='ribete' and abs(x.mean())>.10:
            w[:]=np.eye(54)[34 if x.mean()>0 else 11]

def iguala_codo(P,q):
    """Compartir plano de flexión entre la piel, las dos mangas y sus ribetes."""
    for z in P:
        if z['n'] not in ('brazos','polo','exterior','ribete','detalle_abrigo'):continue
        v,w=z['v'],z['w']
        for j in (12,35):
            t=(v-q[j])@u(q[j-1]-q[j+1])
            k=(w[:,j-1:j+1].sum(1)>.72)&(t<.12)
            if not k.any():continue
            mezcla=paso(-.042,.054,t[k])
            w[k]=0
            w[k,j-1]=mezcla
            w[k,j]=1-mezcla
            if z['n']!='exterior':continue
            A=q[j+1]
            eje=u(q[j]-A)
            h=(v[k]-A)@eje
            centro=A+h[:,None]*eje
            radial=v[k]-centro
            radio=np.linalg.norm(radial,axis=1)
            ancho=np.interp(h,[0,.06,.17,.245,.37],[.044,.045,.058,.056,.059])
            holgura=(np.maximum(0,ancho-radio)*.68+.0029*np.sin(134*h+v[k,1]*37)*paso(.055,.16,h))*paso(.114,.012,t[k])*paso(.003,.034,h)
            v[k]+=u(radial)*holgura[:,None]

def cinto(S,cin):
    c=np.array([0.,-.017,cin-.027])
    tira=[]
    for t in np.arange(88)*pi/44:
        d=np.array([np.sin(t),-np.cos(t),0])
        p=S.rayo(c+.40*d,-d)[0]
        if p is None:p=c+.154*d
        tira.append(p+.005*d)
    p=alisa_lazo(np.array(tira),3)
    v,f=lamina(np.stack([p-[0,0,.020],p,p+[0,0,.020]],1),.004,True)
    pieza('cinturón',v,f,'cuero',0)
    for i in [6,17,31,43,56,71,82]:
        cordon('cinturón',[p[i]-[0,0,.024],p[i]+[0,0,.024]],.006,'lana',0)
    y=p[0,1]-.008
    cordon('hebilla',[[x,y,c[2]+z] for x,z in [(-.031,-.019),(.031,-.019),(.031,.019),(-.031,.019),(-.031,-.019)]],.0034,'metal',0)

def reloj(q):
    eje=u(q[35]-q[36])
    fuera=u(np.cross(eje,[0,-1.,0]))
    lateral=np.cross(eje,fuera)
    c=q[36]+.011*eje
    a=np.linspace(0,2*pi,44,endpoint=False)
    banda=c+.041*np.cos(a[:,None])*fuera+.049*np.sin(a[:,None])*lateral
    v,f=lamina(np.stack([banda-.012*eje,banda+.012*eje],1),.003,True)
    pieza('reloj',v,f,'cuero',35)
    p=c+.042*fuera
    for m,r,h in [('metal',.022,.008),('plastico',.018,.0095)]:
        v,f=disco(p,fuera,r,h,32)
        pieza('reloj',v,f,m,35)
    p=p+.010*fuera
    cordon('reloj',[p+.012*eje,p,p+.009*lateral],.00087,'metal',35)

def camiseria(S,q,cin,h):
    reloj(q)
    # Pie de cuello, puntas y nudo de cuatro vueltas.
    z=h+.049
    # Pie abierto por delante y doblado en la nuca sobre el escote.
    a=np.linspace(.13,2*pi-.13,65)
    c=np.c_[.073*np.sin(a),-.036-.074*np.cos(a),h+.099-.029*np.cos(a)]
    v,f=lamina(np.stack([c-[0,0,.044],c+[0,0,.001]],1),.0025)
    pieza('cuello camisa',v,f,camisa,3)
    for l in (-1,1):
        filas=[]
        for t in np.linspace(0,1,13):
            a=[l*(.009+.046*t),-.129-.022*t,z+.023-.086*t]
            b=[l*(.061+.021*t-.023*t**5),-.096-.053*t,z+.049-.108*t**3]
            fila=np.linspace(a,b,9)
            fila[:,1]-=.004*np.sin(np.linspace(0,pi,9))
            filas.append(fila)
        paño('cuello camisa',filas,.0025,camisa,3)
    def corbata(z0,z1,anchos,aire,n):
        filas=[]
        for t in np.linspace(0,1,n):
            altura=z0+t*(z1-z0)
            ancho=np.interp(t,np.linspace(0,1,len(anchos)),anchos)
            centro=curva(S,0,altura,False,.005)
            centro[1]=min(centro[1],-.119)
            filas.append([[ancho*u,centro[1]-aire*(1-.65*u*u),altura] for u in np.linspace(-1,1,9)])
        paño('corbata',filas,.003,'seda')
    corbata(z-.032,cin-.007,[.016,.031,.034,.035,.036,.036,.036,.036,.036,.036,.036,.036,.036,.036,.036,.036,.001],.009,33)
    corbata(z+.008,z-.046,[.017,.024,.021,.014],.019,7)
    for j in (12,35):
        d=u(q[j]-q[j+1])
        a=u(np.cross(d,[1,0,0]))
        b=np.cross(d,a)
        p=q[j+1]+(.021 if j==35 else .003)*d
        t=np.linspace(0,2*pi,40,endpoint=False)
        banda=p+.051*np.cos(t[:,None])*a+.043*np.sin(t[:,None])*b
        v,f=lamina(np.stack([banda,banda+d*.038],1),.002,True)
        pieza('puño de camisa',v,f,camisa,j)

def americana(S,h,cin,bajo,q):
    for l in (-1,1):
        # Solapa con muesca, bolsillo con tapeta y dos aberturas de espalda.
        puntos=[(.077*l,h+.026),(.14*l,h-.04),(.114*l,h-.065),(.136*l,h-.076),(.004*l,cin+.081)]
        filas=[]
        for t in np.linspace(0,1,28):
            z=h+.012-t*(h+.012-cin-.071)
            x=abertura(z,h,cin)+.002
            ancho=np.interp(t,[0,.14,.208,.24,.68,1],[.018,.066,.044,.068,.036,.005])
            a=curva(S,l*x,z,False,.009)
            b=curva(S,l*(x+ancho),z,False,.006)
            filas.append(np.linspace(a,b,8))
        paño(ext,filas,.003,tela)
        cordon(ext,np.array(filas)[:,0],.0014,'pespunte')
        cordon(ext,np.array(filas)[:,-1],.0012,'pespunte')
        a=.088*l
        b=.159*l
        z=cin+.026
        proyeccion(S,ext,[(a,z),(b,z+.008),(b,z-.038),(a,z-.047)],tela,.004)
        cordon(ext,linea(S,[(a,z),(b,z+.008)],False,.007),.002,'pespunte')
        cordon(ext,linea(S,[(l*.135,bajo+.008),(l*.143,bajo+.145)],True,.002),.003,'pespunte')
        j=12 if l<0 else 35
        eje=u(q[j]-q[j+1])
        for i in range(4):
            p=q[j+1]+eje*(.046+i*.014)+[.039*l,.036,0]
            v,f=disco(p,[l,.6,0],.0058,.0028,12)
            pieza(ext,v,f,'boton',j)
    proyeccion(S,ext,[(.085,h-.104),(.15,h-.092),(.15,h-.11),(.085,h-.121)],tela,.003)
    cordon(ext,linea(S,[(0,bajo+.008),(0,h+.053)],True,.001),.0014,'pespunte')
    for z in [cin+.076,cin-.032]:
        p=curva(S,.012,z,False,.004)
        p[0]=.003
        v,f=disco(p,[0,-1.,0],.011,.005,24)
        pieza(ext,v,f,'boton')
        cordon(ext,[p+[.005,0,0],p+[.034,0,0]],.0018,'pespunte')

def apoya_camisa(p,cin,cuerpo):
    S=Sup(np.load(SAL+'maniqui.npy'),fs)
    for _ in range(5):
        d,h,n=S.dist(p)
        k=(d<.002)&(d>-.023)
        p[k]=h[k]+.0022*n[k]
    print('Apoyo camisa, vértices interiores',int((S.dist(p)[0]<0).sum()))
    # Reducir el vuelo al entrar en la cinturilla.
    p[:,1]+=.016*cuerpo*paso(cin+.26,cin,p[:,2])*paso(-.065,-.145,p[:,1])
