"""Equipo de campaña. Metros, frente hacia -Y en el espacio de patronaje."""
from uniforme import *
from cuerpo import OJOS,recorta
from fichero import SAL,ficha
from botas import bota
from anat import paso
import pickle

def equipa(x,q,x0):
    import melena as ML
    from viste import SITIO
    ML.EJES=q
    ML.MANGA=q[11,2]-.10
    SITIO.update(funda=np.zeros(3),porra=np.zeros(3))
    def carga(n):
        d=np.load(SAL+n+'.npz')
        return d['v'],pickle.load(open(SAL+n+'.pkl','rb')),d['w'],d['x0'],float(d['CIN'])
    v,f,w,a,c=carga('polo')
    p,l,r,b,c=carga('pantalon')
    h=q[11,2];grande=ficha.sexo=='H'
    # Conservar los frunces de tela.cpp, compensando la caída longitudinal del patrón.
    p[:,2]+=.11*paso(.99,.31,b[:,2])
    p[:,2]=np.maximum(.145+.32*(p[:,2]-.14),p[:,2])
    # El fondo del delantero disminuye antes del cinturón.
    v[:,1]+=paso(-.098,-.163,v[:,1])*paso(h-.128,c,v[:,2])*paso(.171,.125,abs(v[:,0]))*.038
    brazo=w[:,[11,12,34,35]].sum(1)
    manga=brazo>.55
    f=[t for t in f if np.all((a[list(t),2]>c-.027)|manga[list(t)])]
    v[:,2]+=paso(h,h-.44,a[:,2])*.044*brazo
    # Dar amplitud en las articulaciones y recoger la bocamanga en el puño.
    for s,g in ((0,-1),(23,1)):
        j,k,t=q[[11+s,12+s,13+s]]
        m=manga&(g*v[:,0]>0)&(a[:,2]<j[2]-.12)
        z=v[m,2];z=np.maximum(z,t[2]+.005)
        v[m,2]=z
        eje=np.stack([np.interp(z,[t[2],k[2],j[2]],[t[i],k[i],j[i]]) for i in range(2)],1)
        d=v[m,:2]-eje
        onda=np.sin(z*85+38*d[:,1]+1.5*np.sin(d[:,0]*49+g)+4*g)
        radio=np.linalg.norm(d,axis=1)
        bolsa=.057+.003*onda+.0023*np.cos(z*63-d[:,0]*56)
        objetivo=np.maximum(radio*.94,bolsa) + .002*onda
        u0=paso(t[2]+.095,t[2]+.025,z)
        radio2=(1-u0)*objetivo+u0*.041
        v[m,:2]=eje+u(d)*radio2[:,None]
        j,k,t=q[[6+s,7+s,8+s]]
        m=(g*p[:,0]>0)&(p[:,2]<j[2]-.09)
        z=p[m,2];eje=np.stack([np.interp(z,[t[2],k[2],j[2]],[t[i],k[i],j[i]]) for i in range(2)],1)
        d=p[m,:2]-eje
        onda=np.sin(z*92+d[:,0]*33+2*np.sin(d[:,1]*46+g))
        ang=np.arctan2(d[:,0],d[:,1])
        objetivo=.074+.004*onda+.002*np.sin(z*138-3*ang)
        radio=np.linalg.norm(d,axis=1)
        dif=paso(j[2]-.09,k[2]+.075,z)*(.64*objetivo+.36*np.clip(radio,.064,.094)-radio+.001*onda)
        p[m,:2]+=u(d)*dif[:,None]
    # Redistribuir los picos del paño sin perder el volumen de la bolsa.
    from cuerpo import vecinos,alisa
    for a0,f0,k0 in [(p,l,paso(.90,.64,p[:,2])),(v,f,brazo)]:
        a0+=k0[:,None]*(alisa(a0,vecinos(f0,len(a0)),6,.52)-a0)
    pon('polo' ,v,f,'boscoso');piezas[-1]['w']=w
    pon('pantalon',p,l,'boscoso');piezas[-1]['w']=r
    for n,V,F,_ in bota(x0,q-[0,0,.020]):pon('bota_'+n,V,F,n,caja_uv(V,F,.035),ref='cuerpo')
    def pieza(n,V,F,mat,hueso):
        pon(n,V,F,mat,None if mat=='boscoso' else caja_uv(V,F,.057),hueso=hueso)
    def caja(n,centro,dim,mat='oliva',j=3,radio=.004,angulo=0,marco=None):
        V,F=bloque(*dim,radio,2)
        if marco is not None:V=V@marco.T
        if angulo:
            C,S=np.cos(angulo),np.sin(angulo)
            V=V@np.array([[C,S,0],[-S,C,0],[0,0,1]])
        pieza(n,V+centro,F,mat,j)
    def cordon(n,P,d,mat='borde',j=3):
        pieza(n,*tubo(P,d,6),mat,j)
    def aro(n,centro,rx,ry,alto,j,mat='oliva',gr=.004):
        a=np.arange(32)*np.pi/16
        C=np.stack([rx*np.sin(a),-ry*np.cos(a),a*0],1)+centro
        Q=C[:,None,:]+np.array([[0,0,-alto/2],[0,0,alto/2]])
        V,F=lamina(Q,gr,True,1)
        pieza(n,V,F,mat,j)
    if ficha.oficio in ('UIP','GEO'):
        for j in (12,35):
            aro('puno',q[j+1]+[0,.007,.023],.047,.048,.054,j,'guante')
        return v,f,w,p,r
    def rombo(n,C,g=0,j=3):
        e=np.array([1.,0,0]) if not g else np.array([0,1.,0])
        cordon(n,[C+e*x+[0,0,z] for x,z in [(0,.022),(.021,0),(0,-.022),(-.021,0),(0,.022)]],.0023,'oro',j)
    def bolsa(n,C,an,al,gr,signo,j):
        X,Y,Z=C
        def b(a,y,z,d,m='oliva',r=.004):caja(n,(X,Y+signo*y,Z+z),(a,d[0],d[1]),m,j,r)
        b(an,0,0,(al,gr),'borde',.009)
        b(an-.006,.004,.001,(al-.005,gr),'oliva',.008)
        b(an+.001,gr/2+.006,al*.245,(al*.51,.013),'cincha',.006)
        b(an-.006,gr/2+.013,al*.257,(al*.42,.004))
        b(.026,gr/2+.01,-al*.106,(al*.28,.007),'cincha')
        b(.023,gr/2+.015,-al*.21,(.005,.004),'borde')
        for s in (-1,1):
            cordon(n,[[X+s*(an/2-.006),Y+signo*(gr/2+.011),Z-al*.43],[X+s*(an/2-.006),Y+signo*(gr/2+.011),Z+al*.43]],.0009,'costura',j)
    # Placas con el mismo plano exterior a izquierda y derecha.
    N='chaleco'
    ancho=.326 if grande else .292
    z0=c+.029;z1=h-.036
    m=(abs(v[:,0])<.121)&(v[:,2]>z0)&(v[:,2]<z1)
    frente=np.min(v[m,1])-.026;dorso=np.max(v[m,1])+.021
    print('PLACAS',frente,dorso,c,h,'exterior',frente-.078)
    inicio=len(piezas)
    for lado,y in [(-1,frente),(1,dorso)]:
        # Chaflán en clavículas y ribete perimetral.
        V,F=bloque(ancho,z1-z0,.039,.013,3)
        V[:,2]+=(z1+z0)/2;V[:,1]+=y-lado*.019
        V[:,0]*=1-.29*paso(z1-.105,z1,V[:,2])
        pieza(N,V,F,'oliva',3)
        for i in range(8):
            z=z0+.031+.038*i
            if z>z1-.01:break
            an=ancho-.006-.087*paso(z1-.105,z1,z)
            caja(N,(0,y+lado*.002,z),(an,.024,.005),'cincha',3,.001)
            for x1 in np.arange(-3,4)*.036:
                if abs(x1)<an/2-.004:caja(N,(x1,y+lado*.005,z),(.002,.024,.001),'borde',3,.0003)
    # Línea de borde bajo las cintas, con refuerzo textil lateral.
    for g in (-1,1):
        caja(N,[g*(ancho/2-.014),(frente+dorso)/2,z0+.087],(.026,.165,dorso-frente-.026),'borde')
        for y,sg in [(frente,-1),(dorso,1)]:
            for i in range(2):
                a=g*(ancho/2-.003-i*.004)
                cordon(N,[[a,y+sg*.001,z0+.011],[a,y+sg*.001,z1-.108],[a*.71,y+sg*.001,z1-.014]],.00155,'borde')
    caja(N,[0,frente-.009,z1-.081],(.120,.064,.008),'parche')
    rombo(N,np.array([0,frente-.014,z1-.081]))
    for i in range(4):bolsa(N,[(i-1.5)*ancho*.243,frente-.035,z0+.083],ancho*.234,.157,.062,-1,3)
    for g in (-1,1):
        for i in range(3):caja(N,[g*(ancho/2-.005),(dorso+frente)/2,z0+.063+i*.048],(.019,.043,dorso-frente-.008),'cincha')
        # Tirante curvo continuo sobre el hombro.
        X=g*.100
        Y=np.array([frente-.004,frente,frente+.038,-.100,-.075,-.04,0,.039,dorso-.008,dorso+.005])
        Z=h+np.array([-.119,-.060,-.020,.024,.044,.063,.068,.055,-.008,-.099])
        Q=np.array([[[X+t,y,z] for t in [-.025,.025]] for y,z in zip(Y,Z)])
        pieza(N,*lamina(Q,.013,False,-1),'cincha',3)
        for lado in (-1,1):cordon(N,np.stack([Y*0+X+lado*.023,Y,Z+.002],1),.0025,'borde')
        for y,sg in [(frente,-1),(dorso,1)]:
            caja(N,[X,y+sg*.008,h-.077],(.058,.034,.014),'borde')
            caja(N,[X,y+sg*.016,h-.077],(.045,.018,.006),'cincha')
        # Cuello vuelto con abertura central.
        caja('cuello',[g*.064,-.096,h+.019],(.063,.083,.027),'boscoso',3,.007,g*.25)
    aro('cuello',[0,-.041,h+.022],.080,.073,.064,3,'boscoso')
    # Canesú y camiseta opaca cierran el espacio entre cuello y camisola.
    Q=[]
    for t0 in np.linspace(0,2*np.pi,41)[:-1]:
        Q.append([[np.sin(t0)*rx,-.038-np.cos(t0)*ry,h+dz-.018*np.cos(t0)] for rx,ry,dz in [(.056,.067,.057),(.077,.082,.046),(.105,.11,.015),(.121,.126,-.051)]])
    pieza('cuello',*lamina(np.array(Q),.004,True,-1),'boscoso',3)
    # Emisora y antena en el tirante izquierdo.
    X=.116;Y=frente-.034;Z=z1-.075
    caja('radio',[X,Y,Z],(.057,.112,.040),'plastico',3,.007)
    caja('radio',[X,Y-.022,Z+.019],(.046,.044,.006),'goma')
    for i in range(6):caja('radio',[X,Y-.026,Z+.005+i*.006],(.039,.0025,.002),'plastico2',3,.0006)
    for i in (-1,1):cordon('radio',[[X+.013*i,Y,Z+.051],[X+.013*i,Y,Z+.068]],.007,'goma')
    cordon('radio',[[X+.014,Y,Z+.062],[X+.014,Y,Z+.17]],.0033,'goma')
    caja(N,[X,Y+.023,Z],(.062,.075,.023),'borde')
    # La placa se inclina hacia la clavícula. Los bolsillos quedan en la parte baja plana.
    for a0 in piezas[inicio:]:
        if a0['n'] not in (N,'radio'):continue
        X,Y,Z=a0['v'].T
        Y+=paso(-.089,frente+.027,Y)*(.042*paso(z1-.098,z1+.045,Z)+.010*paso(z0+.153,z0,Z))
        Y+=np.sign(-Y)*.008*(X/.155)**2
    # Cinto y tres bolsas de la espalda.
    y0=p[p[:,2]>c-.035,1].mean();z=c-.019
    rx=np.percentile(abs(p[p[:,2]>c-.035,0]),99)+.008
    ry=np.max(abs(p[p[:,2]>c-.035,1]-y0))+.005
    ry=max(ry,.142 if grande else .140)
    aro('cinturon',[0,y0,z],rx,ry,.056,0,'cincha',.009)
    caja('hebilla',[0,y0-ry-.006,z],(.084,.046,.017),'borde',0)
    caja('hebilla',[0,y0-ry-.015,z],(.049,.039,.007),'plastico2',0)
    for i in (-1,1):
        caja('hebilla',[.033*i,y0-ry-.015,z],(.006,.033,.004),'cincha',0)
        caja('cinturon',[.095*i,y0-ry+.009,z],(.024,.068,.025),'oliva',0,angulo=i*.45)
    for i in (-1,0,1):
        Y=y0+ry+.009-.026*abs(i)
        bolsa('cinturon',[.122*i,Y,c-.052],.092 if i else .138,.139,.063,1,0)
    caja('cinturon',[0,y0+ry+.055,c-.053],(.039,.036,.009),'plastico2',0)
    for s,g in ((0,-1),(23,1)):
        j=11+s;mu=q[j+2]
        aro('puno',mu+[0,0,.029],.047,.048,.052,j+1,'boscoso')
        aro('guantes',mu,.042,.041,.039,j+2,'borde')
        caja('puno',mu+[g*.046,0,.032],(.008,.028,.058),'oliva',j+1)
        # Parche de manga con cerco y velcro.
        z=h-.081
        m=(abs(v[:,2]-z)<.022)&(v[:,0]*g>.14)
        X=g*(max(g*v[m,0])+.001);Y=q[j,1]
        caja('parche',[X,Y,z],(.011,.09,.089),'parche',j)
        if g>0:
            for d,al,mat in [(0,.028,'amarillo'),(-.021,.014,'rojo'),(.021,.014,'rojo')]:
                caja('parche',[X+.007,Y,z+d],(.004,al,.078),mat,j,.0006)
        else:rombo('parche',np.array([X-.008,Y,z]),g,j)
        for k in (6+s,7+s):
            Z=q[k,2]-(.206 if k==6+s else .175)
            m=(abs(p[:,2]-Z)<.035)&(g*p[:,0]>.065)
            X=g*(np.percentile(g*p[m,0],96)+.007);Y=np.mean(p[m,1])
            for i,(dx,dz,al,gr) in enumerate([(0,0,.136,.030),(.017,.046,.046,.016)]):
                caja('cargo',[X+g*dx,Y,Z+dz],(gr,al,.122),'boscoso',k,.006)
            cordon('cargo',[[X+g*.026,Y+b,Z+.025] for b in (-.056,.056)],.0013,'costura',k)
        k=7+s;K=q[k]
        for dz in (-.051,.051):aro('rodilleras',K+[0,.012,dz],.088,.091,.032,k,'cincha')
        V,F=bloque(.125,.152,.044,.021,5)
        V[:,0]*=1-.30*np.abs(V[:,2]/.076)**2
        V[:,2]*=1-.22*(V[:,0]/.063)**2
        V[:,1]+=.024*(V[:,0]/.063)**2+.013*(V[:,2]/.076)**2
        pieza('rodilleras',V+K+[0,-.080,0],F,'borde',k)
        pieza('rodilleras',V*.93+K+[0,-.089,0],F,'oliva',k)
        for dx in (-.039,.039):
            for dz in (-.047,.047):
                a0=K+[dx,-.091,dz];cordon('rodilleras',[a0,a0+[0,-.006,0]],.0048,'goma',k)
    # Funda exterior y cinta elástica. El borde sube en la frente y salva el moño detrás.
    oz=x[OJOS['l'],2].mean()
    e=np.arange(64)[:,None]*2*np.pi/64
    t=np.linspace(0,np.pi/2,18)[None,:]
    al=.044-.079*paso(.99,-.48,np.cos(e))
    al+=.028*paso(-.6,-1,np.cos(e))*(not grande)
    R=np.cos(t)**.80
    def casco(r):
        return np.stack([(r+.003*grande)*R*np.sin(e),-.055-(r+.031)*R*np.cos(e),oz+al+(.151+.005*grande-al)*np.sin(t)],2)
    Q=casco(.111)
    V=Q[:,:-1].reshape(-1,3)
    F=rejilla(64,17,True)
    F=[a[::-1] for a in F]
    F.extend([(i*17+16,((i+1)%64)*17+16,len(V)) for i in range(64)])
    pieza('casco',np.vstack([V,[0,-.055,oz+.151+.005*grande]]),F,'boscoso',5)
    cordon('casco',np.vstack([Q[:,0],Q[0,0]]),.004,'borde',5)
    pieza('casco',*lamina(casco(.113)[:,:2],.002,True),'oliva',5)
    for g in (-1,1):
        for ruta in (((.092,-.11,.018),(.078,-.091,-.046),(.061,-.104,-.091),(.037,-.126,-.117),(.018,-.131,-.125),(0,-.132,-.126)),((.097,.007,-.021),(.087,-.018,-.052),(.061,-.104,-.091))):
            a=np.array(ruta)*[g,1,1]+[0,0,oz-.008*grande]
            T=u(np.gradient(a,axis=0));D=u(np.cross(T,u(a-[0,-.04,oz])))*.009
            pieza('casco',*lamina(np.stack([a-D,a+D],1),.003),'goma',5)
        caja('casco',[g*.064,-.105,oz-.085-.008*grande],(.011,.026,.029),'plastico2',5)
    caja('casco',[0,-.136,oz-.122-.008*grande],(.056,.015,.029),'goma',5,.006)
    if grande:
        from gafas import monta
        o=monta(np.load(SAL+ficha.soporte_barba)+[0,0,.020],oz)
        for k,mat in enumerate(('montura','goma','lente')):
            caras=[tuple(a.vertices) for a in o.data.polygons if a.material_index==k]
            i=np.unique(np.concatenate(caras))
            F=[tuple(np.searchsorted(i,a)) for a in caras]
            pieza('gafas',np.array([a.co[:] for a in o.data.vertices])[i],F,mat,5)
    return v,f,w,p,r

def guante(P,E):
    from cuerpo import normales
    z=next(z for z in P if z['n']=='brazos')
    v=z['v'];q=E['q']
    m=v[:,2]<q[13,2]+.025
    F=[a for a in z['f'] if m[list(a)].all()]
    i,F=recorta(F)
    n=normales(v,z['f'])
    z['v']=v[i];z['f']=F;z['w']=z['w'][i];z['uv']=None
    z.pop('idx',None)
    V=v[i]+.0024*n[i]
    P.append(dict(z,n='guantes',mat='guante',v=V,uv=caja_uv(V,F,.038),sub=False,D=None,NV=None))
    for g in (-1,1):
        m=(n[i,0]*g>.54)&(V[:,0]*g>0)&(V[:,2]<q[13,2]-.022)&(V[:,2]>q[13,2]-.094)
        f=[a for a in F if m[list(a)].all()]
        if f:
            k,f=recorta(f)
            P.append(dict(z,n='guantes',mat='borde',v=V[k]+.002*n[i[k]],f=f,w=z['w'][k],uv=None,sub=False,D=None,NV=None))

def prepara_equipo(P,E):
    guante(P,E)
    for z in P:
        if z['n']=='cejas' and not ficha.barba:
            par=z['v'].reshape(-1,3,3)
            eje=par.mean(1,keepdims=True)
            par[:]=eje+(par-eje)*(.68+.32*paso(.013,.029,abs(eje[:,:,0:1])))
    print('Hombros',E['q'][34]-E['q'][11])

def materiales(T):
    for k,color in dict(oliva='555341',cincha='636049',borde='3a392f',parche='3c3b28',guante='504d3c',costura='534d37',oro='deb34c',rojo='b6211c',amarillo='edbd39',cuero='a08e7b',cordón='ad9980',suela='796754',ojal='564735',ante='948374',tejido='524e39',hebilla_casco='494333',montura='524e48',lente='b6ae9c').items():
        c=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))
        T[k]=(c,.8 if k!='montura' else .31,.62 if k=='montura' else 0,None,None if k in ('montura','lente','oro') else 'cuero_n' if k=='cuero' else 'nailon_n',.43)
    for k,n in [('oliva','bolson'),('cincha','cinta'),('tapadera','tapadera'),('guante','bolson')]:
        T[k]=((.77,.80,.85),.94,0,n,'nailon_n',.13)
    T['boscoso']=((.93,.92,.89),.86,0,'boscoso','sarga_n',.075)
    T['cuero']=(T['cuero'][0],.99,0,'ante','cuero_n',.65)
    T['cana']=((.45,.44,.42),.59,0,None,None,1)
    for k in ('cuerpo','cabeza'):
        T[k]=((.91,.982,1.) if k=='cuerpo' else (.96,.99,1.),*T[k][1:])

def terminado(P,E,vestido):
    for z in P:
        if z['mat']=='tapadera':
            v=z['v'];uv=(v[:,[0,2]]-v[:,[0,2]].min(0))/np.ptp(v[:,[0,2]],0)
            z['uv']=(.01+.98*uv)[np.concatenate(z['f'])]
        if z['mat']=='boscoso':
            from panos import corta
            z['uv']=corta(z,E)
        if z['n']=='paladar' and not ficha.barba:
            v=z['v'];t=np.clip((v[:,2].min()+.022-v[:,2])/.022,0,1)
            v[:,0]*=1-.39*t
            v[:,2]+=.008*t
        if z['n'] in ('chaleco','casco','cinturon','rodilleras','cargo','parche','radio','guantes'):z['NV']=None
    return P

def separables(glb,ap,pri,E,tam,G,R,q,esquinas,cuat):
    j=glb.j
    def nodo(nombre,pr,**extras):
        i=len(j['nodes'])
        j['nodes'].append(dict(name=nombre,mesh=len(j['meshes']),**extras))
        j['meshes'].append(dict(name=nombre,primitives=pr))
        return i
    guantes=[a for a in pri if a['extras']['nombre']=='guantes']
    if guantes:
        pri[:]=[a for a in pri if a not in guantes]
        j['nodes'][0]['children'].append(nodo('guantes',guantes,skin=0))
        j['meshes'][-1].update(weights=[0.]*17,extras=j['meshes'][0]['extras'])
    for nombre in ('cabello','casco','gafas'):
        if nombre not in ap:continue
        pr=[]
        for mat,partes in ap[nombre].items():
            V=[];N=[];T=[];U=[];C=[];D=[];k=0
            for z in partes:
                i,n,uv,t=esquinas(z)
                v=z['v'][i]
                if nombre=='casco' and mat=='casquete' and ficha.oficio=='UIP':
                    from costura_uip import une
                    n=une(v,n)
                V.append(v);N.append(n);T.append(t+k);U.append(uv);k+=len(v)
                C.append(z['col'][i] if z.get('col') is not None else np.ones_like(v))
                if nombre=='cabello':
                    altura=v[:,2]-E['oz']
                    peso=paso(-.022,.008,altura-.25*np.maximum(-v[:,1]-.061,0))
                    if z['n']=='pelo_moño':peso*=0
                    a=v-[0,-.055,E['oz']]
                    # Recoger las puntas exteriores dentro de la funda, sin borrar el moño.
                    radio=np.linalg.norm(a/[.098,.124,.130],axis=1)
                    if ficha.oficio=='GEO':
                        from geo import recogida
                        radio=recogida(a,radio)
                    delta=-a*(peso*np.maximum(0,1-1/np.maximum(.01,radio)))[:,None]
                    if ficha.oficio=='UIP' and getattr(ficha,'recogido_casco',False):
                        from recogido_uip import aplasta
                        delta=aplasta(v,delta,E['oz'],paso)
                    if getattr(ficha,'corte_ab',None) and (ficha.corte_ab=='canas' or (mat=='mechon_f' and tam==512)):
                        from pelo_ab import bajo_casco
                        delta=bajo_casco(v,delta,E['oz'])
                    D.append(delta)
            v=np.concatenate(V);t=np.concatenate(T)
            def dato(x,tipo='VEC3',lim=False):return glb.dato(np.asarray(x,'f'),tipo,34962,lim)
            uv=np.concatenate(U)
            at=dict(POSITION=dato((v-q[5])@G.T,lim=True),NORMAL=dato(np.concatenate(N)@G.T),TEXCOORD_0=dato(np.c_[uv[:,0],1-uv[:,1]],'VEC2'))
            a=dict(attributes=at,indices=glb.dato(t.ravel().astype('I' if k>65535 else 'H'),'SCALAR',34963),material=glb.material(mat,tam),extras=dict(nombre='pelo' if D else nombre))
            if D:
                at['COLOR_0']=dato(np.clip(np.concatenate(C),0,1),'VEC3')
                a['targets']=[dict(POSITION=dato(np.concatenate(D)@G.T,lim=True))]
            pr.append(a)
        nd=nodo(nombre,pr,rotation=cuat(((G@R[5]).T)[None])[0].tolist())
        j['nodes'][7].setdefault('children',[]).append(nd)
        if nombre=='casco':j['nodes'][nd].update(scale=[0,0,0],extras=dict(recoger='cabello.corr_casco'))
        if nombre=='cabello':j['meshes'][-1].update(weights=[0.],extras=dict(targetNames=['corr_casco']))

def ajuste(P,E):
    """Acoplar los remates a los ejes efectivos de flexión antes de reducir."""
    q=E['q'];h=q[11,2];c=q[0,2]+.082
    placa=[z for z in P if z['n']=='chaleco']
    an=max(np.ptp(z['v'][:,0]) for z in placa)
    z0=c+.029
    F=min(z['v'][:,1].min() for z in placa if np.ptp(z['v'][:,2])>.25)
    for z in P:
        n=z['n'];V=z['v'];X,Y,Z=V.T
        g=1 if X.mean()>0 else -1
        s=23 if g==1 else 0
        if n=='puno':
            A=q[13+s];d=u(q[12+s]-A)
            V[:,:2]+=(Z-A[2])[:,None]*d[:2]
            z['w'][:]=np.eye(54)[12+s]
            z['hueso']=12+s;z['D']=None
        if n=='parche':
            # Centrar el parche en la curva del bíceps, repartiendo el giro con la manga.
            t=Z-h+.081
            X+=g*(-.002-.155*t)
            if z['mat']=='oro':X-=g*.0017
            if z['mat'] in ('rojo','amarillo'):X-=g*.0006
            mezcla=paso(h-.100,h+.035,Z)*.37
            z['w'][:]=np.eye(54)[11+s]*(1-mezcla[:,None])+np.eye(54)[10+s]*mezcla[:,None]
        if n=='rodilleras' and np.ptp(X)>.145:
            K=q[7+s]
            arriba=Z.mean()>K[2]
            V[:,:2]=K[:2]+(V[:,:2]-K[:2]-[0,.012])*[.84,.85]+[g*(-.006 if arriba else .003),.003]
            if arriba:z['w'][:]=np.eye(54)[6+s]
        if n=='cinturon' and np.ptp(X)>.29:
            X*=.967;Y+=.018*paso(.0,.108,Y)
            Y-=.007*paso(.06,.135,Y)+.010*paso(.08,.001,abs(X))*paso(-.085,-.132,Y)
        if n=='polo':
            # El volumen sujeto por la faja desaparece bajo la placa y las cinchas laterales.
            t=paso(-.065,-.145,Y)*paso(.194,.153,abs(X))*paso(h-.023,h-.103,Z)
            Y+=t*(.026+.009*paso(.036,.103,abs(X)))
            Y-=.026*paso(h-.102,h-.01,Z)*paso(h+.075,h+.021,Z)*paso(-.03,-.092,Y)*paso(.153,.093,abs(X))
            Z-=.048*paso(-.038,-.102,Y)*paso(.097,.036,abs(X))*paso(h-.04,h+.032,Z)
            z['NV']=None
        if n=='chaleco':
            if Y.mean() < F-.055 and z['mat']=='costura' and np.ptp(X)<.005:Y+=.003
            if z['mat']=='oro':Y[:]=np.mean(Y)+.002+(Y-np.mean(Y))*.78
            if np.ptp(Y)>.20 and np.ptp(Z)<.05:
                Y[:]=Y.mean()+np.sign(Y-Y.mean())*np.minimum(abs(Y-Y.mean()),.139)
            if np.ptp(Z)>.25 and np.ptp(X)>.21 and Y.mean()<0:
                Y+=.019*paso(F+.006,F+.035,Y)
            if np.ptp(Y)>.19 and np.ptp(X)<.06 and np.ptp(Z)<.19:
                t=paso(.04,-.11,Y)
                X-=g*.009*t
            # Los portacargadores conservan el canto recto y se redondean abajo.
            if Y.mean()<F-.016 and Z.mean()<z0+.17:
                Y+=.006
                X-=(X-X.mean())*.145*paso(z0+.074,z0,Z)
            if Y.mean()<-.14 and Z.mean()>h-.17 and np.ptp(X)<.13 and np.ptp(Z)<.08:
                Y-=.006
        if n=='radio':
            # Alinear la caja y la rejilla sin doblar la antena con el perfil superior.
            Y[:]=Y-.042*paso(h-.134,h+.009,Z)-.008*(X/.155)**2+.006
        if n=='cuello':
            Z+=.004
            Z-=.053*paso(-.065,-.127,Y)*paso(.093,.02,abs(X))
        if n=='hebilla':Y-=.019
        if n=='chaleco' and Z.mean()<z0+.168 and Y.mean()>.02:
            Y+=.005
    def añade(n,V,f,m,j):
        P.append(dict(n=n,v=V,f=f,w=np.tile(np.eye(54)[j],(len(V),1)),uv=caja_uv(V,f,.05),hueso=j,ref=None,mat=m,nor=None,col=None,NV=None,D=None))
    # Panel de contacto acolchado y solapas sobre el cuello abierto.
    for g in (-1,1):
        for i in range(2):
            V,f=bloque(.053,.21,.076,.017,3)
            V+=np.array([g*(an*.5-.031-i*.036),F+.059,z0+.135])
            añade('chaleco',V,f,'borde',3)
        Q=np.array([[[g*.015,-.168,h-.048],[g*.087,-.142,h-.021]],[[g*.046,-.131,h+.046],[g*.108,-.106,h+.026]],[[g*.063,-.089,h+.084],[g*.089,-.082,h+.069]]])
        añade('cuello',*lamina(Q,.006,False,g),'boscoso',3)
    # Pico interior de punto y dos hojas dobladas que siguen la clavícula.
    V,f=bloque(.123,.108,.042,.016,3)
    V[:,1]+=.55*V[:,2]
    añade('cuello',V+[0,-.146,h+.003],f,'borde',3)
    for g in (-1,1):
        a=np.array([[g*.009,-.192,h-.037],[g*.087,-.167,h-.017],[g*.048,-.132,h+.068],[g*.085,-.123,h+.043]])
        añade('cuello',*lamina(a.reshape(2,2,3),.006,False,g),'boscoso',3)
        añade('cuello',*tubo(a[[2,0,1]],.0015,6),'costura',3)
    # Pespuntes reales, borde de tapeta y tirador.
    for z in list(placa):
        v=z['v'];x,y,h0=v.mean(0)
        if abs(x)>.15 or y>F-.042 or np.ptp(v[:,2])<.060 or np.ptp(v[:,2])>.084 or z['mat']!='oliva':continue
        w=.44*np.ptp(v[:,0]);d=.42*np.ptp(v[:,2]);y=v[:,1].min()-.001
        añade('chaleco',*tubo([[x+w*a,y,h0+b*d] for a,b in [(-1,1),(-1,-.76),(-.84,-1),(.84,-1),(1,-.76),(1,1)]],.0011,5),'costura',3)
    # Cuerpo acolchado de las placas, con transición continua entre peto y hombro.
    for sg in (-1,1):
        filas=[]
        for z1 in np.linspace(c+.023,h-.038,12):
            f0=paso(h-.134,h+.009,z1)
            y1=F+.042*f0 if sg<0 else max(z['v'][:,1].max() for z in placa if np.ptp(z['v'][:,2])>.25)+.002
            ancho=an*.488*(1-.30*paso(h-.145,h-.038,z1))
            filas.append([[x1,y1-sg*(.008*(x1/.155)**2+.003),z1] for x1 in np.linspace(-ancho,ancho,7)])
        añade('chaleco',*lamina(np.array(filas),.075,False,-sg),'oliva',3)
    # Interior del cinto y apoyo de la hebilla.
    for sg in [-1,1]:
        V,f=bloque(.213,.051,.056,.011,3)
        V[:,1]-=sg*.026*(V[:,0]/.11)**2
        añade('cinturon',V+[0,F+.043 if sg<0 else .094,c-.019],f,'borde',0)
    for z in P:
        n=z['n'];v=z['v'];x,y,al=v.mean(0);w,d,a=np.ptp(v,0)
        if n=='chaleco' and y<F-.048 and al<z0+.162 and z['mat']=='oliva' and .056<a<.093:
            z['mat']='tapadera'
            v[:,0]-=.12*(v[:,0]-x)*paso(al-.014,al-.033,v[:,2])
        if n=='cinturon' and y>.10 and z['mat']=='oliva' and .047<a<.079:z['mat']='tapadera'
        if n=='chaleco' and w>.17 and d<.04 and z['mat']=='cincha' and y<0:v[:,1]+=.001
        if n=='chaleco' and y<F-.04 and a>.114 and w<.10 and z['mat']=='costura':v[:,1]+=.006
        if n=='cargo':
            v[:,0]-=np.sign(x)*.009
            v[:,0]-=np.sign(x)*.012*((v[:,1]-y)/.063)**2
        if n=='rodilleras' and w>.145:
            v[:,0]=x+.947*(v[:,0]-x)
        if n=='cuello' and z['mat']=='borde':
            v[:,1]+=.014
            v[:,2]-=.006
        if n=='pantalon':
            zt=v[:,2]
            k=paso(.33,.145,zt)
            v[:,2]+=k*(.009+.009*np.sin(v[:,0]*76)+.004*np.sin(v[:,1]*99))
            v[:,0]+=np.sign(v[:,0])*.003*np.sin(87*zt+v[:,1]*31)*paso(.37,.22,zt)
    # Dorso continuo sobre la mano, con nudillos acolchados. Evita un borde de quads en zigzag.
    P[:]=[z for z in P if not(z['n']=='guantes' and z['mat']=='borde' and z['hueso'] is None)]
    guante=next(z for z in P if z['n']=='guantes' and z['mat']=='guante')
    sup=Sup(guante['v'],guante['f'])
    for s,g in ((0,-1),(23,1)):
        nud=q[[17+s,20+s,23+s,26+s]]
        eje=u(nud.mean(0)-q[13+s]);l=u(nud[-1]-nud[0]);normal=u(np.cross(eje,l))
        if g*normal[0]<0:normal*=-1
        def punto(x,y,sale):
            C=q[13+s]+(nud.mean(0)-q[13+s])*y+l*x
            a=sup.rayo(C+.06*normal,-normal)[0]
            return (a if a is not None else C+normal*.018)+normal*sale
        Q=np.array([[punto(x*(1-.15*abs(y-.58)*2),y,.0018) for x in np.linspace(-.030,.030,9)] for y in np.linspace(.22,.91,9)])
        añade('guantes',*lamina(Q,.0017,False,1 if g*normal[0]>0 else -1),'cincha',13+s)
        for t in [-.021,-.007,.007,.021]:
            añade('guantes',*tubo([punto(t,y,.004) for y in np.linspace(.58,.91,5)],.004,6),'borde',13+s)
