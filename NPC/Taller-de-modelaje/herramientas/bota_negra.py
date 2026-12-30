"""Bota de intervención UIP/GEO, con la caña y el empeine de botas.bota."""
import numpy as np
from anat import paso

def _horma(P,piezas,q,j,avance,nivel):
    # Pie en un sistema derecho con la X hacia delante y la Z vertical.
    lateral=np.array([-avance[1],avance[0],0.])
    origen=q[j]*[1,1,0]
    giro=np.stack([avance,lateral,[0,0,1]])
    lado=1 if j==31 else -1
    alta=nivel in ('cine','LOD0')
    lejos=nivel=='LOD2'
    largo=max(((p['v']-origen)@avance).max() for p in piezas)
    escala=np.clip(largo/.218,.84,1.14)
    def pon(nombre,material,local,f,canto=False):
        v=(np.asarray(local).reshape(-1,3)*[escala,escala,1])@giro+origen
        # UV desarrollada por caras en las dos direcciones de mayor superficie.
        a=np.array(f)
        caras=v[a]
        n=np.cross(caras[:,1]-caras[:,0],caras[:,2]-caras[:,0])
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
        uvs=np.array([[1,2],[0,2],[0,1]])[abs(n).argmax(1)]
        uv=np.take_along_axis(caras,uvs[:,None,:],axis=2).reshape(-1,2)/.056
        z=dict(n=nombre,v=v,f=f,mat=material,uv=uv,D=None,col=None,NV=None,hueso=None,
               nor=np.repeat(n,len(f[0]),axis=0) if canto else None)
        piezas.append(z)
        P.append(z)
    # La suela reducida de la horma inicial dejaba una punta triangular.
    # Eliminarla por completo. Conservar caña, ojales, cordones y empeine.
    for z in piezas.copy():
        if z['n']=='bota_suela':
            piezas.pop(next(i for i,p in enumerate(piezas) if p is z))
            P.pop(next(i for i,p in enumerate(P) if p is z))
            continue
        v=z['v']
        x=(v-origen)@avance/escala
        k=paso(.093,.132,x)
        v-=np.outer((v-origen)@lateral*.14*k,lateral)
        v[:,2]-=k*.012
        v-=np.outer(.007*paso(.153,.215,x)*escala,avance)
    # En planta el antepié mide 118 mm y el extremo es un óvalo truncado.
    def borde(x):
        ancho=np.interp(x,[-.073,-.03,.024,.062,.105,.138,.161,.218],
                          [.045,.045,.045,.046,.056,.059,.059,.055])
        t=np.clip(np.maximum((x-.161)/.057,(-.031-x)/.043),0,1)
        ancho*=np.sqrt(np.maximum(.0005,1-t**2.48))
        centro=lado*np.interp(x,[-.074,.042,.105,.158,.218],[.002,.004,.004,0,-.004])
        return centro,ancho
    def alza(x):
        return .006*paso(.167,.219,x)+.007*paso(.007,.032,x)*paso(.061,.042,x)
    x=np.array([-.074,-.072,-.067,-.059,-.048,-.032,-.01,.012,.029,.047,
                .062,.086,.11,.136,.161,.178,.192,.203,.211,.216,.218])
    if not alta:x=x[[0,2,4,6,8,10,12,14,16,18,20] if lejos else [0,1,3,5,7,9,10,12,14,15,16,17,18,19,20]]
    xc=np.r_[x,x[::-1]]
    c,w=borde(xc)
    t=np.r_[-np.ones(len(x)),np.ones(len(x))]
    anillos=[(.007,.002),(.012,0),(.026,0),(.028,.0014),(.029,.0014),
             (.030,0),(.034,0),(.036,.002)] if alta else [(.007,.001),(.012,0),(.033,0),(.036,.002)]
    if lejos:anillos=[(.001,0),(.035,0)]
    C=[]
    for z,m in anillos:
        C.append(np.stack([xc,c+t*np.maximum(.001,w-m),z+alza(xc)],1))
    N=len(xc)
    f=[]
    for r in range(len(C)-1):
        for i in range(N):
            a=r*N+i
            b=r*N+(i+1)%N
            f.append((a,b,b+N,a+N))
    for k in range(len(x)-1):
        i=(len(C)-1)*N
        f.extend([(k,N-1-k,N-2-k,k+1),(i+k,i+k+1,i+N-2-k,i+N-1-k)])
    pon('bota_suela','suela',C,f,True)
    # Las aristas de la vira son duras. El contorno de punta y talón comparte
    # normales en cada franja, para que no se lea como un polígono.
    bandas=piezas[-1]['nor'][:4*N*(len(C)-1)].reshape(len(C)-1,N,4,3)
    media=bandas[:,:,0]+np.roll(bandas[:,:,0],1,axis=1)
    media/=np.maximum(np.linalg.norm(media,axis=2,keepdims=True),1e-12)
    bandas[:,:,0]=bandas[:,:,3]=media
    bandas[:,:,1]=bandas[:,:,2]=np.roll(media,-1,axis=1)
    # Taco partido y oblicuo en dos bandas, con un canal bajo el arco.
    if not lejos:
        dientes=[]
        f=[]
        for i,x in enumerate([-.058,-.037,-.016,.005,.063,.084,.105,.126,.147,.168,.189,.205]):
            for s in (-1,1):
                k=len(dientes)
                for z,merma in ((.0,.0013),(.0095,0)):
                    for d,l in ((-1,-1),(1,-1),(1,1),(-1,1)):
                        exterior=l==s
                        X=x+d*((.006 if x>.20 else .008)-merma)+(.004 if exterior else -.003)*(-1 if i%2 else 1)
                        Y,W=borde(X)
                        dientes.append([X,Y+s*(W-.001-merma if exterior else .003+merma),z+alza(X)])
                f.append((k+3,k+2,k+1,k))
                for b in range(4):
                    l=(b+1)%4
                    f.append((k+b,k+l,k+l+4,k+b+4))
        pon('bota_suela','suela',dientes,f,True)
    # La puntera de cuero se construye después de reducir. Los anillos recorren
    # la misma curva redonda en los tres niveles, sin vértices en abanico.
    ang=np.linspace(-np.pi/2,np.pi/2,19 if alta else 9 if lejos else 13)
    l=np.sin(ang)
    m=np.maximum(0,np.cos(ang))**.81
    X=.171+.042*m
    forma=[(.092,.077),(.102,.079),(.115,.078),(.126,.076),(.129,.075),
           (.131,.076),(.141,.074),(.152,.072)]
    if not alta:forma=forma[::3]
    curvas=[]
    for a,h in forma:
        x=a+.005*m
        centro,ancho=borde(x)
        curvas.append(np.stack([x,centro+(ancho-.004)*l,.031+(h-.031)*m],1))
    for distancia,z,radio in [(.016,.070,.050),(.009,.067,.053),(.004,.062,.054),
                             (.001,.053,.055),(0,.042,.055),(0,.031,.054)]:
        if lejos and distancia in (.009,.001):continue
        x=X-distancia+.001*(.055-z)/.01*(1-m)
        y=-.003*lado+radio*l
        curvas.append(np.stack([x,y,.031+(z-.031)*m],1))
    n=len(ang)
    f=[(k,k+n,k+n+1,k+1) for i in range(len(curvas)-1) for k in range(i*n,i*n+n-1)]
    pon('bota_cuero','cuero',curvas,f)

def flexiona(P,q,nivel=None):
    """Con nivel, horma negra. Los civiles conservan la horma de su calzado."""
    for j in (8,31):
        avance=q[j+1]-q[j]
        avance[2]=0
        avance/=np.linalg.norm(avance)
        piezas=[z for z in P if z['n'].startswith('bota_') and z['v'][:,0].mean()*q[j,0]>0]
        if not piezas:continue
        punta=max(((p['v']-q[j])@avance).max() for p in piezas)
        if nivel is not None:_horma(P,piezas,q,j,avance,nivel)
        falange=(q[j+1]-q[j])@avance
        for z in piezas:
            v=z['v']
            x=(v-q[j])@avance
            f=paso(falange-.041,falange+.039,x)
            z['w']=np.zeros((len(v),54))
            z['w'][:,j]=1-f
            z['w'][:,j+1]=f
            if nivel is None:
                t=np.clip(1-(punta-x)/.065,0,1)
                v-=np.outer(.014*t**3, avance)
            z['NV']=None
