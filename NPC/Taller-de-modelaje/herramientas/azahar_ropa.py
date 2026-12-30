"""Prendas del barrio. Dimensiones de patrón en metros, colores lineales."""
from civil_ropa import *
from civil_ropa import materiales as comunes

def materiales(T):
    comunes(T)
    for nombre,color,aspereza,metal,base,normal in [
        ('punto',ficha.algodon,.93,0,'fibra','pique_n'),
        ('sarga',ficha.denim,.89,0,'fibra','sarga_n'),
        ('hilo vaquero',(.092,.075,.061) if ella else (.141,.079,.041),.87,0,None,None),
        ('canalé',np.array(ficha.algodon)*.56,.91,0,None,'pique_n'),
        ('suela',(.689,.681,.651),.85,0,None,None),
        ('napa',(.79,.768,.732),.65,0,None,None),
        ('cordón',(.94,.917,.88),.92,0,None,None),
        ('nylon',(.018,.017,.021),.82,0,'fibra','pique_n'),
        ('cremallera',(.079,.075,.074),.46,.63,None,None),
        ('oro',(.95,.558,.154),.29,.87,None,None)]:
        T[nombre]=(color,aspereza,metal,base,normal,.53)
    if ella:
        for nombre in ('cuerpo','cabeza'):
            T[nombre]=((1.,.89,.78),*T[nombre][1:])
    if ella:T['mechon']=((.81,.77,.71),*T['mechon'][1:])
    if getattr(ficha,"plata",False):T["oro"]=((.86,.87,.91),.27,.89,None,None,.53)
    if ficha.peinado=="afro":
        T["hilo vaquero"]=((.53,.39,.255),*T["hilo vaquero"][1:])
        T["cuerpo"]=((1.,1.,1.),*T["cuerpo"][1:])
        T["cabeza"]=((1.,1.,1.),*T["cabeza"][1:])

def zapatillas(q):
    for j in (8,31):
        a=q[j]
        d=q[j+1]-a
        d[2]=0
        L=np.linalg.norm(d)*1.52
        d=u(d)
        e=np.cross([0,0,1.],d)
        def pie(x,y,z):
            return a*[1,1,0]+x*e+y*d+[0,0,z+.009*max(0,(y/L-.64)/.36)**2]
        def horma(n,mat,perfiles):
            m=44
            anillos=[]
            for z,talon,punta,ancho in perfiles:
                fila=[]
                for t in np.arange(m)*2*pi/m:
                    y=(punta+talon)*.5+(punta-talon)*.5*np.sign(np.cos(t))*abs(np.cos(t))**.94
                    x=ancho*np.sign(np.sin(t))*abs(np.sin(t))**.91*(.88+.12*np.sin(y/L*2.7))
                    fila.append(pie(x,y,z))
                anillos.append(fila)
            f=rejilla(m,len(perfiles),True)
            f.extend([tuple(range(0,m*len(perfiles),len(perfiles)))[::-1],tuple(range(len(perfiles)-1,m*len(perfiles),len(perfiles)))])
            pieza('bota_'+n,np.transpose(anillos,(1,0,2)).reshape(-1,3),[a[::-1] for a in f],mat,j)
            return anillos
        w=.051 if ella else .056
        h=ficha.suela
        pisos=horma('suela','suela',[(0,-.062,L,w-.002),(.004,-.066,L+.003,w+.002),(h-.003,-.066,L+.003,w+.002),(h,-.064,L+.001,w)])
        cordon('bota_canto',pisos[-2]+pisos[-2][:1],.0012,'napa',j)
        piel=horma('cuero','napa',[(h-.003,-.062,L,w),(h+.012,-.064,L-.002,w),(h+.022,-.062,L-.009,w-.001),(h+.029,-.061,L-.027,w-.004),(h+.041,-.06,.134,w-.005),(h+.062,-.055,.091,w-.007),(h+.078,-.052,.065,w-.009),(h+.083,-.048,.053,w-.011)])
        cordon('bota_canto',piel[-1]+piel[-1][:1],.003,'cordón',j)
        for t in np.linspace(0,1,6):
            y=.135-.063*t
            z=h+.043+.034*t
            for s in (-1,1):
                cordon('bota_cordón',[pie(s*.024,y,z-.009),pie(s*.021,y,z-.001),pie(0,y-.004,z+.003),pie(-s*.021,y-.010,z+.002),pie(-s*.024,y-.010,z-.007)],.0021,'cordón',j)

def vaqueros(q):
    v,g,b,cin=patron('pantalon')
    ini=len(piezas)
    z=v[:,2]
    z+=paso(.31,.09,z)*(.007 if ella else .006)
    z[:]=np.maximum(z,.063)
    for j in (6,29):
        k=v[:,0]*q[j,0]>0
        h=z[k]
        eje=np.stack([np.interp(h,q[j:j+3,2][::-1],q[j:j+3,i][::-1]) for i in (0,1)],1)
        r=v[k,:2]-eje
        a=np.arctan2(r[:,0],r[:,1])
        fase=h*144+np.sin(2*a)*1.9+np.sin(h*51+a)
        onda=.004*np.sin(fase)*np.exp(-((h-.135)/.071)**2)+.0027*np.sin(.8*fase+a)*np.exp(-((h-q[j+1,2])/.073)**2)
        mezcla=paso(q[j,2]-.1,.28,h)*(.83 if ella else .41)
        radio=np.linalg.norm(r,axis=1)
        v[k,:2]+=u(r)*((ficha.ancho_bajo-radio)*mezcla+onda)[:,None]
    for l in lazos(v,g):
        if z[l].mean()>.2:continue
        z[l]=.093+.009*paso(-.03,-.085,v[l,1])
    v=alisa(v,vecinos(g,len(v)),3,.4)
    z=v[:,2]
    if ella:
        apoyo=Sup(np.load(SAL+'maniqui.npy'),fs)
        for _ in range(4):
            d,a,n=apoyo.dist(v)
            v+=n*(np.maximum(.002-d,0)*(d>-.026))[:,None]
        print('Apoyo del vaquero',int((apoyo.dist(v)[0]<0).sum()))
    pantalon=pieza('pantalon',v,g,'sarga')
    pantalon['w']=b
    lavado=np.exp(-((z-q[7,2]-.112)/.173)**2)*paso(.04,-.09,v[:,1])
    pantalon['col']=(.94+.72*lavado+.08*np.sin(z*83+v[:,0]*37))[:,None]*np.ones(3)
    S=Sup(v,g)
    for l in (-1,1):
        a,bx=l*.029,l*(.145 if ella else .13)
        alto=cin-.052
        pts=[(a,alto),(bx,alto-.006),(bx,alto-.108),(.083*l,alto-.132),(a,alto-.107),(a,alto)]
        proyeccion(S,'bolsillos',[pts[i] for i in (0,1,2,4)],'sarga',.0013,True)
        cordon('bolsillos',linea(S,pts,True,.004,9),.00094,'hilo vaquero')
        cordon('bolsillos',linea(S,[(l*.077,cin-.025),(l*.135,cin-.084)]),.0014,'hilo vaquero')
        k=v[:,0]*l>0
        cost=[]
        for h in np.linspace(z.min()+.01,cin-.03,65):
            a=S.rayo(np.array([.45*l,-.017,h]),np.array([-l,0.,0.]))[0]
            if a is not None:cost.append(np.array(a)+[.0009*l,0,0])
        cordon('costado',cost,.001,'hilo vaquero')
    cordon('bragueta',linea(S,[(.014,cin-.015),(.012,cin-.106),(0,cin-.123)]),.0012,'hilo vaquero')
    for l in lazos(v,g):
        if len(l)<15:continue
        c=alisa_lazo(remuestrea(v[l],60),2)
        cordon('costado',np.vstack([c,c[0]]),.002,'sarga')
    hereda([(pantalon,piezas[ini:])])
    return cin,S

def camiseta(q,cin,tejano):
    p,f,w,_=patron('polo')
    ini=len(piezas)
    p=alisa(p,vecinos(f,len(p)),2,.38)
    x,y,z=p.T
    bajo=cin-ficha.largo_camiseta
    k=paso(cin+.16,cin-.025,z)
    z+=k*(bajo-z.min()+.003*np.sin(23*x+11*y))
    for l in lazos(p,f):
        if z[l].mean()<cin+.012:z[l]=bajo+.008+.004*np.sin(21*x[l]+13*y[l])
    # La prenda cae sobre la cinturilla. Medir su radio sobre la sarga en cada dirección.
    for i in np.where(z<cin+.014)[0]:
        d=u(p[i]*[1,1,0])
        a=tejano.rayo(d*.41+[0,0,min(z[i],cin-.018)],-d)[0]
        if a is not None:p[i]+=d*max(0,np.dot(a-p[i],d)+.009)
    pliegue=.0035*np.sin(107*z+3*np.sin(x*16)+y*16)*np.exp(-((z-cin-.025)/.094)**2)
    p+=u(p*[1,1,0])*pliegue[:,None]
    apoyo=Sup(np.load(SAL+'maniqui.npy'),fs)
    for _ in range(5):
        d,a,n=apoyo.dist(p)
        p+=n*(np.maximum(.0028-d,0)*(d>-.026))[:,None]
    if ella:
        # En las axilas estrechas el maniquí entero alterna entre brazo y tórax.
        # Buscar el apoyo más próximo que esté fuera de los dos.
        for _ in range(5):
            d,a,n=apoyo.dist(p)
            indices=np.where(d<0)[0]
            if not len(indices):break
            candidatos=[]
            for eje in (1,2,0):
                for sentido in (-1,1):
                    for radio in (.003,.006,.012,.020,.030,.043):
                        candidatos.append(np.eye(3)[eje]*sentido*radio)
            prueba=p[indices,None]+np.array(candidatos)
            costes=apoyo.dist(prueba.reshape(-1,3))[0].reshape(len(indices),-1)
            eleccion=np.argmin((costes<.0005)*1.+np.linalg.norm(candidatos,axis=1),axis=1)
            p[indices]=prueba[np.arange(len(indices)),eleccion]
        cerca=paso(q[4,2]-.064,q[4,2]-.004,z)*paso(.146,.093,abs(x))
        p[:,0]*=1-.23*cerca
        p[:,1]+=(q[4,1]-.027-p[:,1])*.16*cerca
        p[:,2]-=cerca*.006
        for _ in range(4):
            d,a,n=apoyo.dist(p)
            p+=n*(np.maximum(.0014-d,0)*cerca)[:,None]
    print('Apoyo',int((apoyo.dist(p)[0]<0).sum()))
    camiseta=pieza('polo',p,f,'punto')
    camiseta['w']=w
    for l in lazos(p,f):
        if len(l)<15:continue
        a=p[l]
        cuello=a[:,2].mean()>q[11,2]
        c=alisa_lazo(remuestrea(a,84 if cuello or a[:,2].mean()<cin else 52),2)
        def vuelta(c):return np.vstack([c,c[0]])
        cordon('ribete',vuelta(c),.0037 if cuello else .0021,'canalé')
        if cuello:
            b=c+u(c*[1,1,0])*.009-[0,0,.005]
            v,g=lamina(np.stack([c,b],1),.001,True)
            pieza('ribete',v,g,'canalé')
    hereda([(camiseta,piezas[ini:])])
    corregir_pesos(q,cin)
    return camiseta

def bolsa(S,q):
    # Banda continua por delante y detrás, desde la cadera derecha al hombro izquierdo.
    h=q[11,2]
    ini=len(piezas)
    def cinta(t,atras):
        x=-.124+.239*t
        z=h-.342+.365*t
        return curva(S,x,z,atras,.005)
    for atras in [False,True]:
        filas=[]
        for t in np.linspace(0,1,40):
            a=cinta(t,atras)
            filas.append([curva(S,a[0]+s*.015,a[2]-s*.009,atras,.005) for s in [-1,0,1]])
        paño('riñonera',filas,.002,'nylon')
        if not atras:primera=np.array(filas)
        else:
            for i in (0,-1):
                puente=np.linspace(primera[i],filas[i],19)
                for j,fila in enumerate(puente[1:-1],1):
                    for k,v in enumerate(fila):
                        a=pi*j/18
                        d=np.array([0.,-np.cos(a),np.sin(a)]) if i else np.array([-np.sin(a),-np.cos(a),0.])
                        o=(primera[i,k]+filas[i][k])/2
                        p=S.rayo(o+d*.114,-d)[0]
                        if p is not None:v[:]=np.array(p)+d*.006
                paño('riñonera',puente,.002,'nylon')
    def punto(t,s):
        x=-.133+.185*t
        z=h-.324+.139*t
        b=.059*(.41+.59*np.sin(pi*t)**.46)
        return curva(S,x-.6*s*b,z+.8*s*b,False,.011+.047*(1-s*s)*np.sin(pi*t)**.58)
    paño('riñonera',[[punto(t,s) for s in np.linspace(-1,1,12)] for t in np.linspace(0,1,24)],.004,'nylon')
    c=[punto(t,.46)-[0,.004,0] for t in np.linspace(.07,.96,27)]
    cordon('riñonera',c,.003,'cremallera')
    cordon('riñonera',[c[-3],c[-3]-[0,.007,.006],c[-3]-[.005,.009,.037]],.004,'cremallera')
    return piezas[ini:]

def vestir(x,q,E):
    cin,S=vaqueros(q)
    prenda=camiseta(q,cin,S)
    if ella:
        # Igualar los pesos del bajo y del canesú del vaquero para la flexión de muslo.
        jeans=next(z for z in piezas if z['n']=='pantalon')
        arbol=KDTree(len(jeans['v']))
        for i,v in enumerate(jeans['v'].tolist()):arbol.insert(v,i)
        arbol.balance()
        for z in piezas:
            v=z['v']
            if z['n'] in ('polo','ribete'):
                k=paso(cin+.048,cin-.009,v[:,2])
                for i in np.where(k>0)[0]:
                    indices=[j for _,j,_ in arbol.find_n(v[i],5)]
                    z['w'][i]+=(jeans['w'][indices].mean(0)-z['w'][i])*k[i]
            if z['n'] in ('pantalon','bragueta','bolsillos','costado'):
                v[:,:2]*=1-.085*paso(cin-.092,cin-.047,v[:,2:3])
    if ficha.rinonera:hereda([(prenda,bolsa(Sup(prenda['v'],prenda['f']),q))])
    else:
        from azahar_joyas import adornos
        adornos(x,q,prenda)
    zapatillas(q)
    E['saliente']=0.
