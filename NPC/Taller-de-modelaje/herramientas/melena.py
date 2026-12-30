"""Melena rubia suelta hasta la escápula, con goma a media altura. Mechones cerrados que nacen del cuero cabelludo."""
from cuerpo import *
from math import pi
from fichero import SAL
def u_(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def esf(az,el):a,e=np.radians(az),np.radians(el);return np.stack([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)],-1)
CP=np.array([0,-.041,1.639])                       # centro del cráneo
LAZ=[0,14,28,40,48,56,64,72,79,86,92,100,112,130,155,180];LEL=[18.5,19,19.5,17.5,12.5,5,-2,-8,-12,0,6,-2,-17,-27,-32,-33]   # línea de nacimiento
def linea(az):
    """Nacimiento del pelo: pico suave en el centro, entradas leves y borde desigual, distinto a cada lado."""
    a=np.abs(az);d=np.clip((75-a)/25,0,1);return np.interp(a,LAZ,LEL)+d*(-1.3*np.exp(-((az-2)/7)**2)+1.0*np.exp(-((a-30)/9)**2)+.40*np.sin(az*.23+.6)+.30*np.sin(az*.61+2.))
RAYA=np.radians(24)                                # raya un poco a su izquierda
GOMA=np.array([0,.0,1.425])
def melena(x,espalda,r,n=3000,pts=23,capa=1,borde=None,dentro=0.,alto=(.0100,.0034),onda=1.):
    """x: vértices del cuerpo en reposo; espalda(z)->y de la ropa por detrás."""
    cab=[f for f in fs if W[list(f)][:,[*range(11,29),*range(34,52)]].sum()<.4 and x[list(f),2].min()>1.1];S=Sup(x,cab)
    def craneo(d,aire):
        q=np.empty(d.shape)
        for i,a in enumerate(d.reshape(-1,3)):
            h=S.rayo(CP+a*.30,-a)[0];q.reshape(-1,3)[i]=CP+a*.1 if h is None else h
        rr=np.linalg.norm(q-CP,axis=-1,keepdims=True)
        if rr.ndim==3:
            r0=rr.copy()
            for _ in range(3):rr[:,1:-1]=np.maximum((rr[:,:-2]+rr[:,1:-1]+rr[:,2:])/3,r0[:,1:-1])
        return CP+d*(rr+aire[...,None])
    # Raíces: reparto uniforme en la esfera, con el borde irregular y más ralo.
    m=n*(8 if borde is None else 60);zz=r.uniform(-1,1,m);aa=r.uniform(-180,180,m);el=np.degrees(np.arcsin(zz));falta=el-linea(aa);ok=(falta>dentro+r.normal(.6,1.7,m) if borde is None else (falta>r.normal(-.6,1.5,m))&(falta<borde))&((np.abs(aa)<70)|(np.abs(aa)>97)|(el>3));az,el=aa[ok][:n],el[ok][:n];falta=falta[ok][:n];n=len(az)
    d0=esf(az,el);lado=np.where(d0[:,0]>np.sin(RAYA)*np.maximum(-d0[:,1],0),1.,-1.);fz=np.clip((el+32)/122,0,1);cap=r.random(n)
    # Delante manda la raya; de la coronilla hacia atrás, cada pelo cae por su sitio y la nuca queda cubierta.
    F_=np.zeros(n);lat=(1-F_)*np.clip(d0[:,0]/.80,-1,1)+F_*lado*np.clip(.40+.62*(1-fz)+.0*cap,0,1);lat=np.clip(lat+.10*paso(-.3,-.8,d0[:,1])+r.normal(0,.045,n),-1,1)
    dT=esf(180-64*lat,np.interp(np.abs(lat),[0,1],[-20.,-27.])+r.normal(0,1.5,n))
    dF=esf(lado*(98+16*r.random(n)),np.where(el>30,10+40*r.random(n),np.maximum(el*.62,0)+4+14*r.random(n)));dB=u_(d0*.5+dT*.5+np.stack([.16*np.sign(d0[:,0])*np.abs(lat),.02+0*lat,.06+.34*paso(.80,.30,np.abs(d0[:,0]))*paso(.1,-.5,d0[:,1])],1));dV=u_(dF*F_[:,None]+dB*(1-F_)[:,None])
    k1=min(15,pts-7);t=(np.linspace(0,1,k1)**1.45)[None,:,None];D=u_((1-t)**2*d0[:,None]+2*t*(1-t)*dV[:,None]*1.0+t**2*dT[:,None])
    tt=t[...,0];alza=.0008+(np.sin(np.minimum(tt*3.0,1)*pi/2)*(alto[0]+alto[1]*cap[:,None])*(.70+.45*fz[:,None]) if capa else .0088*np.sin(np.minimum(tt*3,1)*pi/2)*(.70+.45*fz[:,None])+.0012*cap[:,None])+(.0105*capa)*np.sin(pi*np.clip(tt*1.05,0,1))*paso(35,70,el)[:,None]+.010*paso(.6,1,tt)*np.abs(lat)[:,None]
    A=craneo(D,alza)
    # De la nuca a la goma y de la goma a la punta: cada mechón conserva su sitio dentro del haz.
    G=GOMA.copy();ez=lambda a:np.max([espalda(np.full(np.shape(a),X_),a) for X_ in(-.034,-.017,0.,.017,.034)],0);G[1]=float(ez(np.array(G[2])))+.0225
    sx=np.clip(lat*.95+r.normal(0,.12,n),-1,1);sy=np.clip(fz*2-1+(cap-.5)*.7,-1,1);q=np.stack([sx*np.sqrt(1-sy**2/2),sy*np.sqrt(1-sx**2/2)],1)
    k2=pts-k1;fin=np.clip(1.08-r.gamma(1.8,.23,n),.15,1.08)*(1-.25*np.abs(sx)**2);zf=G[2]-.040-.185*fin;B=[]
    for j in range(1,k2+1):
        s=j/k2;corte=.36
        if s<=corte:
            v_=s/corte;P0=A[:,-1];T0=u_(u_(A[:,-1]-A[:,-3])*.6+[0,.10,-1.])*.085;P1=G+np.stack([q[:,0]*.0165,q[:,1]*.0125,np.zeros(n)],1);T1=np.array([0,.0,-.05]);h=v_
            B.append((2*h**3-3*h*h+1)*P0+(h**3-2*h*h+h)*T0+(-2*h**3+3*h*h)*P1+(h**3-h*h)*T1)
        else:
            v_=(s-corte)/(1-corte);z=G[2]+(zf-G[2])*v_;an=np.interp(v_,[0,.10,.40,.75,1],[1,1.5,2.3,1.65,.42]);on=np.sin(v_*5.2+.5)*.013*v_
            w_=q*np.array([an*.0165,np.interp(v_,[0,.1,.4,1],[1,1.25,1.5,.6])*.0125]);B.append(np.stack([w_[:,0]+on+.004*np.sin(v_*7+cap*6.28)*v_,np.maximum(ez(z)+.0225,G[1]-.012)*v_+G[1]*(1-v_)+w_[:,1],z],1))
    P=np.concatenate([A,np.stack(B,1)],1)
    # Ondas suaves y propias, que nacen a partir de la raíz.
    s=np.linspace(0,1,pts);f1,f2=r.uniform(0,6.28,(2,n,1));grupo=np.floor((az+180)/14)+np.floor(fz*7)*40;gf=np.random.default_rng(9).uniform(0,6.28,400)[grupo.astype(int)%400][:,None]
    amp=onda*(.0024*np.sin(np.minimum(s*3,1)*pi/2))*(1+1.1*paso(.6,.85,s));P[...,0]+=amp*np.sin(s*13+gf+.5*np.sin(f1));P[...,2]+=.6*amp*np.sin(s*15+f2*.4+gf)
    # Nada entra en la cabeza, el cuello ni la ropa.
    Z=P.reshape(-1,3)
    for _ in range(2):
        g,h,nn=S.dist(Z);mal=(g<.0012)&(np.abs(g)<.05);mal.reshape(P.shape[:2])[:,0]=False;Z[mal]=(h+nn*.0016)[mal]
    P=Z.reshape(P.shape);ho=(.004+.010*cap)[:,None]
    for _ in range(4):P[:,1:-1]=P[:,1:-1]*.5+(P[:,:-2]+P[:,2:])*.25
    # La melena descansa sobre el polo y el cuello: se empuja fuera y se vuelve a suavizar.
    for _ in range(5):
        y=espalda(P[...,0],P[...,2])+ho;P[...,1]=np.where((P[...,2]<1.56)&(P[...,1]>-.01),np.maximum(P[...,1],y),P[...,1]);P[:,1:-1]=P[:,1:-1]*.5+(P[:,:-2]+P[:,2:])*.25
    # La goma aprieta el haz
    ap=1-.42*np.exp(-((P[...,2]-G[2])/.020)**2);P[...,0]*=ap;P[...,1]=G[1]+(P[...,1]-G[1])*np.where(np.abs(P[...,2]-G[2])<.07,ap,1)
    y=espalda(P[...,0],P[...,2])+.0035;P[...,1]=np.where((P[...,2]<1.55)&(P[...,1]>-.01),np.maximum(P[...,1],y),P[...,1])
    P[:,0]=P[:,0]-d0*.0009
    return P,G,falta
def sueltos(x,r):
    """Mechones que se escapan: dos por la frente y uno fino junto a cada sien. Siguen la cara a unos milímetros."""
    S=Sup(x,[f for f in fs if W[list(f)][:,4:6].sum()>1.2]);L=[];s=np.linspace(0,1,24)
    for ctrl,nm,aire,ab in(([(3,24),(16,30),(41,17),(56,-2),(63,-27)],30,.012,2.6),([(-8,24),(-20,28),(-37,17),(-50,3),(-57,-12)],18,.009,2.2),([(47,17),(60,17),(70,-8),(74,-32),(72,-50)],14,.009,3.),([(-47,17),(-60,16),(-70,-8),(-75,-30),(-74,-46)],12,.009,3.)):
        c=np.array(ctrl,float);t0=np.linspace(0,1,5);co=[np.polyfit(t0,c[:,k],4) for k in(0,1)]
        for i in range(nm):
            fin=r.uniform(.80,1.);t=s*fin;a=np.polyval(co[0],t);e=np.polyval(co[1],t);o=r.normal(0,1,2)*ab;k=np.interp(t,[0,.25,.7,1],[1.3,1.,.55,.9]);d=esf(a+o[0]*k,e+o[1]*k*.6)
            al=.0004+aire*np.sin(np.minimum(t*2.6,1)*pi/2)*(.75+.5*r.random())*np.interp(t,[0,.3,.75,1],[1,1.15,.7,.9]);P=[]
            for dd,h_ in zip(d,al):
                h=S.rayo(CP+dd*.30,-dd)[0];P.append(np.linalg.norm(h-CP) if h is not None else np.nan)
            rr=np.array(P);rr=np.where(np.isnan(rr),np.nanmean(rr),rr);r1=rr.copy()
            for _ in range(8):r1[1:-1]=np.maximum((r1[:-2]+r1[1:-1]+r1[2:])/3,rr[1:-1])
            L.append(CP+d*(r1+al)[:,None])
    return np.array(L)
def cinta(P,centro,ancho,grueso,r,punta=.25,enves=True,atlas=False):
    """Mechón cerrado de sección lenticular, tumbado sobre la cabeza. Devuelve vértices, caras y UV por esquina."""
    n,m=P.shape[:2];T=u_(np.gradient(P,axis=1));O=u_(P-centro(P));B=u_(np.cross(T,O));O=np.cross(B,T);gi=r.normal(0,.07,(n,1,1));B,O=B*np.cos(gi)+O*np.sin(gi),O*np.cos(gi)-B*np.sin(gi)
    s=np.linspace(0,1,m);pf=np.interp(s,[0,.08,.66,.86,1],[.14,1,.82,.46,punta*.22])[None,:,None];a=np.broadcast_to(ancho,(n,))[:,None,None]*pf;g=np.broadcast_to(grueso,(n,))[:,None,None]*pf
    V=np.stack([P-B*a/2,P+O*g,P+B*a/2],2).reshape(-1,3);i=np.arange(n)[:,None,None]*m*3+np.arange(m-1)[None,:,None]*3;k=np.arange(3)[None,None];k2=(k+1)%3
    F_=np.stack([i+k,i+k2,i+3+k2,i+3+k],-1).reshape(-1,4)[:,::-1]
    # Normal sedosa: manda la envolvente de la melena; el canto del mechón solo da un matiz, así el brillo corre seguido.
    NO=u_(np.stack([O*.93-B*.26,O,O*.93+B*.26],2)).reshape(-1,3);NA=np.repeat(-O[:,:,None],3,2).reshape(-1,3)      # la cara de abajo mira hacia dentro
    # Un mechón abarca dos franjas de la textura: parece un grupo de pelos, no una cinta.
    col=r.integers(0,62,n);an=np.clip(np.broadcast_to(ancho,(n,))/.0045,.25,2.);U0=np.array([.0,.5,1.]);us=(col[:,None,None]+U0*an[:,None,None])/64;us=np.broadcast_to(us,(n,m,3));us=(r.integers(0,3,n)[:,None,None]+.06+.88*np.broadcast_to(U0,(n,m,3)))/8 if atlas else us;vs=np.broadcast_to(1-s[None,:,None],(n,m,3));uv=np.stack([us,vs],-1).reshape(-1,2)
    t0=np.arange(n)*m*3;tapas=[tuple(t0[j]+np.array([0,1,2])) for j in range(n)]+[tuple(t0[j]+(m-1)*3+np.array([2,1,0])) for j in range(n)]
    # Caras hacia fuera: si miran al revés, el motor da la vuelta a la normal sedosa y el pelo sale negro.
    q_=V[F_[:4000:7]];nf=np.cross(q_[:,1]-q_[:,0],q_[:,2]-q_[:,0]);hacia=((nf*(q_.mean(1)-P.reshape(-1,3)[F_[:4000:7,0]//3])).sum(1)).mean()
    if hacia<0:F_=F_[:,::-1]
    else:tapas=[t[::-1] for t in tapas]
    aba=np.tile(np.arange(3)==2,len(F_)//3);cinta.normal=np.concatenate([np.where(aba[:,None,None],NA[F_] if enves else NO[F_],NO[F_]).reshape(-1,3),NO[np.array(tapas).ravel()]])
    f=[tuple(a) for a in F_]+tapas;return V,f,uv[np.concatenate([np.array(a) for a in f])]
def tiras(P,centro,ancho,r,mechon,G,raiz=.55,tono=1.,largo_=1.,punta=.75):
    """Tira de tres columnas, algo abombada, para las texturas de mechones.py. Nace en el cuero cabelludo y sigue la curva del pelo."""
    n,m=P.shape[:2]
    if largo_<1:       # pelillos: solo el primer tramo de la curva
        k=np.linspace(0,1,m)[None]*(largo_*r.uniform(.6,1.2,n))[:,None]*(m-1);i0=np.minimum(k.astype(int),m-2);f0=(k-i0)[...,None];j_=np.arange(n)[:,None];P=P[j_,i0]*(1-f0)+P[j_,i0+1]*f0
    T=u_(np.gradient(P,axis=1));O=u_(P-centro(P));B=u_(np.cross(T,O));O=np.cross(B,T);gi=r.normal(0,.10,(n,1,1));B,O=B*np.cos(gi)+O*np.sin(gi),O*np.cos(gi)-B*np.sin(gi)
    s=np.linspace(0,1,m);d=np.linalg.norm(np.diff(P,axis=1),axis=2);d=np.c_[np.zeros(n),np.cumsum(d,1)];largo=d[:,-1:];pf=np.interp(s,[0,.12,.60,1],[raiz,1,.90,punta])[None]*(1-.62*np.exp(-((P[...,2]-G[2])/.045)**2))*np.where(P[...,2]<G[2],.72,1);a=(np.asarray(ancho)[:,None]*pf)[...,None]
    V=np.stack([P-B*a/2-O*a*.05,P+O*a*.02,P+B*a/2-O*a*.05],2).reshape(-1,3);NO=u_(np.stack([O-B*.16,O,O+B*.16],2)).reshape(-1,3)
    i=np.arange(n)[:,None,None]*m*3+np.arange(m-1)[None,:,None]*3+np.arange(2)[None,None];F_=np.stack([i,i+1,i+4,i+3],-1).reshape(-1,4);q=V[F_[::11]]
    if ((np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])*NO[F_[::11,0]]).sum(1)).mean()<0:F_=F_[:,::-1]
    es=np.where(r.random(n)<.5,1,-1)[:,None,None];us=(np.asarray(mechon)[:,None,None]+.5+es*.485*np.array([-1,0,1.])[None,None])/8;us=np.broadcast_to(us,(n,m,3));v0=0;vs=np.broadcast_to((1-(v0+(1-v0)*(d/largo)**.92)*.985)[...,None],(n,m,3))
    # Tono propio de cada mechón: calidez y claridad distintas, y la raíz algo más oscura.
    b_=tono*(1+r.normal(0,.075,n));ca=r.normal(0,.035,n);cb=np.stack([b_*(1+ca*.3),b_,b_*(1-ca)],1)[:,None]*np.interp(s,[0,.10,.35,1],[.80,.90,1,1.03])[None,:,None];tiras.color=np.clip(np.repeat(cb[:,:,None],3,2),0,1.25).reshape(-1,3)
    return V,[tuple(f) for f in F_],np.stack([us,vs],-1).reshape(-1,2)[F_].reshape(-1,2),NO[F_].reshape(-1,3)
def textura(ruta):
    """64 mechones de rubio distinto, con hebras finas; más oscuro en la raíz."""
    r=np.random.default_rng(3);H,w=1024,2048;y=np.linspace(0,1,H)[:,None];c=np.arange(w)//32
    tono=r.random(64)[c][None];heb=r.normal(0,1,w);heb=(heb+np.roll(heb,1)*.6)[None];on=r.normal(0,1,(H//64+2,w));on=np.stack([np.interp(np.linspace(0,H//64+1,H),np.arange(H//64+2),on[:,i]) for i in range(w)],1)
    A,B,C=np.array([.43,.31,.185]),np.array([.76,.595,.385]),np.array([.965,.845,.635]);t=np.clip(.40+.16*tono+.24*np.clip(y*2.6,0,1)+.12*np.clip(y*1.2-.4,0,1)+.115*heb+.05*on,0,1)[...,None]
    col=np.where(t<.5,A+(B-A)*t*2,B+(C-B)*(t-.5)*2);im=bpy.data.images.new('pelo_c',w,H);im.pixels.foreach_set(np.dstack([col[::-1],np.ones((H,w))]).astype('f').ravel());im.filepath_raw=ruta+'pelo_c.png';im.file_format='PNG';im.save()
    dx=(np.roll(heb[0],-1)-np.roll(heb[0],1))*.34;nn=np.stack([-dx,0*dx,1+0*dx],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True);q=np.broadcast_to(np.c_[nn*.5+.5,np.ones(w)],(H,w,4));im=bpy.data.images.new('pelo_n',w,H,is_data=True);im.pixels.foreach_set(q.astype('f').ravel());im.filepath_raw=ruta+'pelo_n.png';im.file_format='PNG';im.save()

def cejas(x,r,z0,n=300,recta=None):
    """Pelo a pelo: suben por dentro y se tumban hacia la sien. Del mismo rubio, algo más oscuro."""
    S=Sup(x,[f for f in fs if W[list(f)][:,5].sum()>1.2]);K=np.array([[.0120,.0195],[.0200,.0225],[.0300,.0255],[.0400,.0258],[.0488,.0214],[.0560,.0158]]);L=[]
    if recta is not None:
        K[:,0]*=.82
        K[:,1]=[.020,.021,.022,.022,.021,.020] if recta else [.019,.022,.025,.025,.023,.021]
    from fichero import ficha
    for l in(1,-1):
        if getattr(ficha,'peinado','')=='ondulado':
            K[:,0]=[.010,.020,.030,.041,.052,.059]
            K[:,1]=getattr(ficha,'trazo_ceja',[.017,.020,.022,.023,.020,.013])
            if l>0:K[:,1]+=.0014
        if getattr(ficha,"civil",False):
            K[:,0]=[.012,.020,.030,.041,.050,.055]
            K[:,1]=[.019,.022,.023,.023,.020,.016] if recta else [.017,.021,.023,.024,.021,.016]
        if getattr(ficha,'peinado','')=='pulido':
            K[:,0]=[.011,.020,.030,.041,.051,.058]
            K[:,1]=[.018,.024,.030,.033,.031,.023] if l>0 else [.018,.022,.024,.025,.023,.019]
        if getattr(ficha,"oficio","")=="GEO":
            from cabello_geo import arco
            arco(K,l,recta)
        t=r.random(n)**.95;d=np.linspace(0,1,6);co=np.polyfit(d,K,3);C=np.stack([np.polyval(co[:,k],t) for k in(0,1)],1);T=np.stack([np.polyval(np.polyder(co[:,k]),t) for k in(0,1)],1);T/=np.linalg.norm(T,axis=1,keepdims=True);N=np.stack([-T[:,1],T[:,0]],1)
        an=(.0048 if recta else .0034)*(.60+.40*paso(0,.12,t))*(1-.72*paso(.45,1.,t));e=r.uniform(-1,1,n);q=C+N*(e*an)[:,None];g=np.interp(t,[0,.12,.45,1],[1.2,.75,.30,.05])-e*np.interp(t,[0,.3,1],[.1,.42,.25])+r.normal(0,.12,n);D=T*np.cos(g)[:,None]+N*np.sin(g)[:,None];lo=.0070*np.interp(t,[0,.2,1],[.75,1.,.75])*r.uniform(.7,1.1,n)
        if recta is not None:
            lo*=r.uniform(.56,1,n)*(1-.46*paso(.62,1,t))
            q[:,1]+=r.normal(0,.00078,n)
            if getattr(ficha,"civil",False):
                from cabello_civil import ceja_calle
                ceja_calle(q,C,D,lo,recta)
            if getattr(ficha,"peinado","")=="pulido":q[:,1]=C[:,1]+.73*(q[:,1]-C[:,1]);D[:,1]*=.72;lo*=1.22
        for i in range(n):
            P=[]
            for s in np.linspace(0,1,5):
                a=q[i]+D[i]*lo[i]*s+T[i]*lo[i]*.16*s*s;h,nn=S.rayo(np.array([a[0]*l,-.35,z0+a[1]+(.0006 if l>0 else 0)]),np.array([0,1.,0]))[:2]
                P.append(h+np.asarray(nn)*(.0001+.0009*np.sin(s*2.6)))
            L.append(P)
    return np.array(L)

def goma(P,G):
    k=np.abs(P[...,2]-G[2])<.006;q=P[k]-G;a,b=np.percentile(np.abs(q[:,0]),96)+.0015,np.percentile(np.abs(q[:,1]),96)+.0015;g=np.linspace(0,2*pi,48,endpoint=False);h=np.linspace(0,2*pi,10,endpoint=False)
    V=np.array([[np.cos(x_)*(a+.0036*np.cos(y_)),np.sin(x_)*(b+.0036*np.cos(y_)),.0065*np.sin(y_)+.0006*np.sin(x_*24)] for x_ in g for y_ in h])+G
    return V,[(i*10+j,((i+1)%48)*10+j,((i+1)%48)*10+(j+1)%10,i*10+(j+1)%10) for i in range(48) for j in range(10)]
