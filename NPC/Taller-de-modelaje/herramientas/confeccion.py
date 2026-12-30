"""Remates de campaña aplicados al patrón de tela.cpp antes de reducirlo."""
import numpy as np
from uniforme import bloque,tubo,lamina,caja_uv
from anat import paso
from cuerpo import Sup,alisa,FC
from fichero import ficha

def unidad(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)

def sisa(z,q):
    # Separar por conectividad debajo de la sisa aunque el tejido toque el costado.
    v=z['v'];w=z['w'];h=q[11,2]-v[:,2]
    a=np.concatenate(z['f']);b=np.concatenate([np.roll(f,1) for f in z['f']])
    corte=.12 if ficha.barba else .138
    m=(h[a]>corte)&(h[b]>corte)
    g=np.arange(len(v))
    for _ in range(24):
        x,y=g[a[m]],g[b[m]]
        if (x==y).all():break
        np.minimum.at(g,np.maximum(x,y),np.minimum(x,y));g=g[g]
    cuerpo=g==np.bincount(g).argmax()
    peso=w[:,[11,12,34,35]].sum(1)
    # Retirar la punta estirada del costado y repartir solo a lo largo de aristas.
    d=np.zeros(len(v));d[cuerpo&(peso>.06)]=1
    for _ in range(5):np.maximum.at(d,a,d[b]*.82)
    e=np.stack([a,b],1)
    v+=(alisa(v,e,14,.62)-v)*d[:,None]
    if ficha.barba:
        # En el dorsal ancho la sisa toca el chaleco. Replegar el margen hacia dentro
        # y llevar la transición hasta la bifurcación, nunca al costado de la cintura.
        reparto=alisa(cuerpo[:,None]*1.,e,17,.74)[:,0]
        v[:,0]*=1-.134*reparto*paso(.09,.154,abs(v[:,0]))*paso(.37,.218,h)
        t=np.maximum(reparto,paso(corte,corte+.017,h)*cuerpo)
    else:t=paso(.138,.169,h)*cuerpo
    j=paso(q[2,2]-.03,q[3,2],v[:,2])
    w*=1-t[:,None];w[:,2]+=t*(1-j);w[:,3]+=t*j
    k=paso(.044,.12,h)*paso(.22,.15,h)
    w+=(alisa(w,e,12,.64)-w)*k[:,None]
    z['NV']=None

def perneras(z,q):
    v=z['v']
    # Un bajo de la simulación puede estar 7 cm más alto por delante que por detrás.
    # Medir la cota del borde por ángulo, antes de recogerlo en la caña.
    f=z['f']
    a=np.concatenate(f);b=np.concatenate([np.roll(c,1) for c in f])
    e,c=np.unique(np.sort(np.stack([a,b],1),axis=1),axis=0,return_counts=True)
    borde=np.zeros(len(v),bool);borde[np.unique(e[c==1])]=True
    for s,g in ((0,-1),(23,1)):
        j,k,t=q[[6+s,7+s,8+s]]
        m=(g*v[:,0]>0)&(v[:,2]<j[2]-.04)
        x,y,h=v[m].T
        eje=np.stack([np.interp(h,[t[2],k[2],j[2]],[t[i],k[i],j[i]]) for i in range(2)],1)
        d=v[m,:2]-eje
        a=np.arctan2(d[:,0],d[:,1])
        r=np.linalg.norm(d,axis=1)
        # Dobladillo embutido en la caña y tejido de sobra apoyado en el collarín.
        arista=borde[m]&(h<.27)
        base=np.interp(a,a[arista],h[arista],period=2*np.pi)
        h=h+(.145-base)*paso(.370,.213,h)
        bajo=paso(.36,.21,h)
        pliegue=np.sin(92*h+1.9*np.sin(a+g)+.8*np.sin(3*a+41*h))
        tajo=np.sin(154*h+2.7*np.sin(a+2*h)+g)
        altura=np.interp(h,[.12,.17,.19,.225,.31,.40],[.167,.187,.209,.242,.311,.40])+np.maximum(h-.4,0)
        altura+=bajo*(.003*np.sin(3*a+.9*g)+.002*np.cos(a*2+h*28))
        cintura=paso(j[2]-.035,j[2]-.177,h)
        rodilla=np.exp(-((h-k[2])/.105)**2)
        r+=cintura*(.006+.008*paso(k[2],k[2]+.16,h)+(.003+.004*rodilla)*pliegue+.0025*tajo)
        boca=np.interp(altura,[.155,.187,.198,.208,.218,.231,.244,.261,.282,.32],[.039,.042,.049,.062,.059,.073,.067,.080,.076,.080])
        r+=bajo*(boca-r+paso(.194,.235,altura)*(.005*pliegue+.003*tajo))
        # Dejar espacio a la cara posterior de las correas de rodilla.
        for dz in [-.056,.058]:r-=.009*np.exp(-((h-k[2]-dz)/.020)**4)
        v[m,:2]=eje+unidad(d)*r[:,None]*[1,1.04]
        bajo=paso(.226,.184,altura)
        v[m,1]+=.011*bajo
        v[m,2]=altura
    z['NV']=None

def remata(P,E,nivel):
    q=E['q'];oz=E['oz'];h=q[11,2]
    def pieza(n,v,f,mat,j):
        P.append(dict(n=n,v=v,f=f,w=np.tile(np.eye(54)[j],(len(v),1)),uv=caja_uv(v,f,.11),hueso=j,ref=None,mat=mat,nor=None,col=None,NV=None,D=None))
    def quitar(z):
        n=z['n'];m=z['mat']
        return n=='rodilleras' or (n=='casco' and m in ('goma','plastico2')) or m=='costura'
    P[:]=[z for z in P if not quitar(z)]
    espalda=max(z['v'][:,1].max() for z in P if z['n']=='chaleco' and z['mat']=='cincha' and np.ptp(z['v'][:,0])>.15)
    for z in list(P):
        n=z['n'];m=z['mat'];v=z['v'];x,y,al=v.mean(0);w,d,a=np.ptp(v,0)
        g=np.sign(x)
        if n=='polo':sisa(z,q)
        if n=='pantalon':perneras(z,q)
        if n=='cargo':
            ancho=abs((v[:,1]-y)/.061)
            v[:,0]-=g*.009*ancho**2
            v[:,2]+=.004*np.sin(29*(v[:,1]-y)+g)+.009*paso(al,al-.068,v[:,2])*ancho**2
            v[:,1]=y+(v[:,1]-y)*(1-.105*paso(al,al-.06,v[:,2]))

            # Fuelle con pliegue central y tapeta más ancha que la bolsa.
            v[:,0]+=g*(.003 if al>.52 else -.001)
            if a>.10:
                v[:,0]+=g*.008*paso(al+.06,al-.054,v[:,2])
                v[:,1]=y+(v[:,1]-y)*1.04
                if nivel!='LOD2':
                    X=g*max(g*v[:,0])
                    b=np.array([[[X+g*(pl-.009*(t/.061)**2),y+t,al+dz] for t,pl in [(-.039,-.004),(-.012,.003),(-.009,-.002),(.010,-.002),(.013,.003),(.039,-.004)]] for dz in [-.062,-.023,.022,.054]])
                    pieza('cargo',*lamina(b,.002,False,-g),'boscoso',z['hueso'])
            else:
                v[:,1]=y+(v[:,1]-y)*1.10
                v[:,0]+=g*.003
        if n=='chaleco':
            if y<-.152 and al<q[0,2]+.272 and .02<abs(x)<.14 and .045<w<.091 and a>.05:
                # Rematar la esquina inferior y dar holgura al borde de la tapa.
                t=paso(al-.014,al-.5*a,v[:,2])
                v[:,2]+=.006*t*((v[:,0]-x)/(.5*w))**4
                v[:,0]-=.12*t*(v[:,0]-x)
                if m=='tapadera':v[:,1]-=.003*t

            # Bolsas independientes. Delimitar la tapa y despegar visualmente los cantos.
            if y<-.152 and al<q[0,2]+.273 and .018<abs(x)<.14 and w<.09 and a<.17 and m in ('cincha','oliva','borde','tapadera') and d<.100 and w>.014:
                indice=int(x>0)*2+int(abs(x)>.069)
                caida=[-.003,.004,.001,-.005][indice]
                v[:,0]=x+.906*(v[:,0]-x)
                v[:,2]+=caida+(v[:,0]-x)*[.043,-.055,.026,-.036][indice]
                v[:,1]+=.008*paso(.045,.078,abs(v[:,2]-q[0,2]-.193))+.003*((v[:,0]-x)/.034)**2
                if m=='tapadera':v[:,2]-=.003
            if y>.025 and w>.156 and d<.04 and m=='cincha':
                v[:,1]=espalda+.001+(v[:,1]-y)*.95
            if m=='cincha' and a>.125 and w<.062 and d>.17:
                v[:,2]-=.001*paso(h-.047,h+.031,v[:,2])
        if n=='chaleco' and w>.15 and a>.24 and y>.025 and m=='oliva':
            # Plano de apoyo detrás de las cinchas. Evitar la cuña oscura del panel añadido.
            if len(v)==168:
                # Apoyo común para que ni el canto ni el centro atraviesen la banda.
                v[:,1]=np.where(v[:,1]>y,espalda,espalda-.075)
        if n.startswith('bota_'):
            if n=='bota_cordón':
                a0=v.reshape(-1,6,3);c=a0.mean(1,keepdims=True)
                a0[:]=c+1.25*(a0-c)
            if n=='bota_cuero' and len(v)>1000:
                J=31 if x>0 else 8
                puntera(v,z,q,J,pieza,nivel)
    for s,g in ((0,-1),(23,1)):
        rodillera(q,7+s,pieza,nivel)
    sujecion(E,pieza,nivel)
    if ficha.barba:tirantes(P,q,pieza)

def puntera(v,z,q,j,pieza,nivel):
    # Horma en coordenadas del pie. Construir los ribetes sobre la superficie de ante.
    o=q[j]*[1,1,0];d=unidad((q[j+1]-o)*[1,1,0]);l=np.array([-d[1],d[0],0])
    x=(v-o)@l;y=(v-o)@d;h=v[:,2]
    punta=y.max()-.068
    k=paso(punta-.002,punta+.003,y+.15*abs(x))*paso(.024,.043,h)
    talon=paso(-.003,-.036,y)*paso(.132,.076,h)
    collar=paso(.139,.192,h)
    v[:,2]+=.002*k+.009*collar
    v[:,:2]+=unidad(v[:,:2]-o[:2])*(.0028*talon+.003*collar+.002*np.cos(165*h)*paso(.114,.162,h))[:,None]
    z['col']=np.tile((1-.20*k-.23*talon-.14*collar)[:,None],(1,3))
    z['NV']=None
    if nivel=='LOD2':return
    s=Sup(v,z['f'])
    def ribete(puntos,r):
        a,b,_=s.cerca(np.asarray(puntos))
        pieza('bota_refuerzo',*tubo(a+b*.0012,r,6),'ante',j)
    ribete([o+l*.052*np.sin(t)+d*(punta-.007*abs(np.sin(t)))+[0,0,.033+.038*np.cos(t)] for t in np.linspace(-1.54,1.54,25)],.00165)
    for sg in (-1,1):
        a=np.array([o+l*sg*.05+d*t+[0,0,u] for t,u in [(-.06,.091),(-.038,.095),(-.019,.096),(-.004,.088),(.012,.07),(.025,.051),(.038,.033)]])
        ribete(a,.0022)
        b=np.array([[o+l*sg*.05+d*t+[0,0,u] for t in np.linspace(-.046,.026,10)] for u in np.linspace(.108,.193,12)])
        p,n,_=s.cerca(b.reshape(-1,3))
        pieza('bota_refuerzo',*lamina((p+n*.0023).reshape(b.shape),.001,False,sg),'ante',j)
    # Collarín grueso que envuelve el borde bajo del pantalón.
    t=np.linspace(0,2*np.pi,32,endpoint=False)
    C=np.stack([o+l*.048*np.cos(i)+d*(.058*np.sin(i)-.012)+[0,0,.198] for i in t])
    pieza('bota_refuerzo',*tubo(np.vstack([C,C[0]]),.006,6),'ante',j)
    ribete([o+l*.051*np.cos(t)+d*(.059*np.sin(t)-.012)+[0,0,.193] for t in np.linspace(0,2*np.pi,33)],.0036)

def rodillera(q,j,pieza,nivel):
    k=q[j];lejos=nivel=='LOD2'
    for lado in (-1,1):
        t=np.linspace(0,2*np.pi,24,endpoint=False)
        z=.057*lado
        a=np.stack([.080*np.sin(t),-.082*np.cos(t),z+.004*np.sin(t*2+.4)],1)
        Q=k+a[:,None,:]+[[0,0,-.015],[0,0,.015]]
        pieza('rodilleras',*lamina(Q,.004,True), 'cincha',j-1 if lado>0 else j)
    # Casquete abombado con labio perimetral y esquinas redondeadas.
    t=np.linspace(0,2*np.pi,32,endpoint=False)
    def tapa(an,al,fondo,mat):
        filas=[]
        for r,esp in [(.008,0),(.38,.002),(.73,.006),(.92,.010),(1,.014),(1,.021),(.89,.025)]:
            x=r*an*np.sign(np.cos(t))*abs(np.cos(t))**.93
            z=r*al*np.sign(np.sin(t))*abs(np.sin(t))**.97
            x*=1-.10*np.cos(z*31)
            y=-fondo+esp+.033*(x/an)**2
            filas.append(np.stack([x,y,z],1))
        v=np.vstack(filas)+k
        f=[(i*32+a,(i+1)*32+a,(i+1)*32+(a+1)%32,i*32+(a+1)%32) for i in range(len(filas)-1) for a in range(32)]
        f.append(tuple(range(32))[::-1])
        pieza('rodilleras',v,f,mat,j)
    tapa(.075,.085,.104,'borde')
    tapa(.070,.077,.113,'tejido')
    if not lejos:
        for x in [-.042,.042]:
            for z in [-.046,.046]:
                a=k+[x,-.097,z]
                pieza('rodilleras',*tubo([a,a+[0,-.003,0]],.0048,9),'goma',j)

def sujecion(E,pieza,nivel):
    # Cinta de cuatro anclajes, perfil continuo. La barbillera es una cazoleta.
    oz=E['oz'];c=np.array([0,0,oz-.008*bool(ficha.barba)])
    for lado in [-1,1]:
        for ruta in [[(.089,-.084,.018),(.073,-.097,-.023),(.064,-.105,-.061),(.051,-.116,-.096),(.025,-.141,-.118),(.012,-.141,-.122)],[(.094,.009,-.018),(.085,-.028,-.050),(.067,-.074,-.078),(.051,-.116,-.096)]]:
            p=np.array(ruta)*[lado,1,1]+c
            p[:,0]+=lado*.005*bool(ficha.barba)*paso(.02,.055,abs(p[:,0]))
            p[:,1]-=bool(ficha.barba)*.009*paso(.065,.024,abs(p[:,0]))
            for _ in range(2):p=np.vstack([p[0],np.stack([p[:-1]*.75+p[1:]*.25,p[:-1]*.25+p[1:]*.75],1).reshape(-1,3),p[-1]])
            t=unidad(np.gradient(p,axis=0))
            normal=unidad((p-c+[0,.050,.014])*[1,.51,.45])
            d=unidad(np.cross(t,normal))*(.004+.004*paso(.012,.030,abs(p[:,0])))[:,None]
            pieza('casco',*lamina(np.stack([p-d,p+d],1),.0025,False,-1),'tejido',5)
        v,f=bloque(.009,.018,.021,.003,2)
        pieza('casco',v+[lado*(.057+.005*bool(ficha.barba)),-.111,-.085]+c,f,'hebilla_casco',5)
    Q=np.array([[[x,-.152+.014*(x/.031)**2+.021*np.sin(t)-.009*bool(ficha.barba),-.119-.009*np.sin(t)+.006*(x/.031)**2+.003*np.cos(t)] for t in np.linspace(-.16,1.64,8)] for x in np.linspace(-.031,.031,13)])
    pieza('casco',*lamina(Q+c,.004),'tejido',5)

def nacimiento(P):
    if ficha.barba:return
    for z in P:
        if z['n']=='cejas':
            # Conservar folículos completos y todas sus expresiones.
            v=z['v'].reshape(-1,9,3)
            f=z['f']
            # Afinar el extremo durante los últimos milímetros.
            centro=v.reshape(-1,3,3,3).mean(2,keepdims=True)
            a=v.reshape(-1,3,3,3)
            a[:]=centro+(a-centro)*(.23+.77*paso(-.052,-.044,centro[:,:,:,0:1]))
            m=(v.mean(1)[:,0]>-.052)[np.array([a[0]//9 for a in f])]
            z['f']=[a for a,t in zip(f,m) if t]
            for k in ('uv','nor'):
                if z.get(k) is not None:z[k]=z[k][np.repeat(m,list(map(len,f)))]
        if z['n'] in ('pelo_recogido','pelo_partido'):
            v=z['v'].reshape(-1,16,2,3)
            centro=v.mean(2,keepdims=True)
            frente=paso(-.05,-.10,centro[:,0:1,:,1:2])
            t=np.linspace(0,1,16)[None,:,None,None]
            v[:]=centro+(v-centro)*(1-frente*.72*paso(.17,0,t))
        if z['n']=='pelo_hebras' and len(z['v'])==5432:
            v=z['v'].reshape(-1,7,2,3)
            centro=v.mean(2,keepdims=True)
            v[:]=centro+(v-centro)*.50

def casco_lejano(z):
    """Reducir anillos completos para que el vivo siempre apoye en la cúpula."""
    from uniforme import rejilla
    if z['mat']=='boscoso':
        anillos=z['v'][:-1].reshape(64,17,3)[::2,[0,3,6,9,12,15]]
        v=np.vstack([anillos.reshape(-1,3),z['v'][-1]])
        f=[a[::-1] for a in rejilla(32,6,True)]
        f.extend((i*6+5,((i+1)%32)*6+5,len(v)-1) for i in range(32))
    else:
        centros=z['v'].reshape(65,6,3).mean(1)[::2]
        v,f=tubo(centros,.0045,5)
    return dict(z,v=v,f=f,w=np.tile(np.eye(54)[5],(len(v),1)),uv=caja_uv(v,f,.11),NV=None,nor=None,D=None)

def tirantes(P,q,pieza):
    h=q[11,2]
    camisa=next(z for z in P if z['n']=='polo')
    s=Sup(camisa['v'],camisa['f'])
    for z in list(P):
        if z['n']!='chaleco' or z['v'][:,2].max()<h+.041:continue
        if z['mat']=='borde':
            P[:]=[p for p in P if p is not z];continue
        if z['mat']!='cincha':continue
        v=z['v']
        g=np.sign(v[:,0].mean())
        # Seguir el perfil real del trapecio en la prenda simulada.
        filas=[]
        for t in np.linspace(-1.57,1.57,17):
            d=np.array([0,np.sin(t),np.cos(t)])
            bases=np.array([[g*x,-.012,h-.070] for x in [.081,.109,.137]])
            distancias=[]
            for o in bases:
                p=s.rayo(o+d*.34,-d)[0]
                distancias.append(np.linalg.norm(p-o) if p is not None else .142)
            filas.append(bases+(np.maximum(distancias,.12)[:,None]+.004)*d)
        a=np.array(filas)
        for _ in range(2):a[1:-1]=a[1:-1]*.6+.2*(a[:-2]+a[2:])
        a[0,:,1]=v[:,1].min()+.018
        a[-1,:,1]=v[:,1].max()-.022
        a=np.concatenate([a[:1]+[0,.012,-.025],a,a[-1:]-[0,.012,.025]])
        P[:]=[p for p in P if p is not z]
        pieza('chaleco',*lamina(a,.009,False,-g),'cincha',3)
