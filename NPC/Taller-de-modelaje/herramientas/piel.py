"""Piel propia: la cabeza va en su textura ampliada (raíz del pelo, cejas, rubor, pecas, poro); el tronco se tapa con tono liso."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from melena import *
import glob
CAJA=(.632,.998,.136,.834);AN,AL=2048,3904
def remuestra(a,x,y):
    x0=np.clip(np.floor(x).astype(int),0,a.shape[1]-2);y0=np.clip(np.floor(y).astype(int),0,a.shape[0]-2);fx,fy=(x-x0)[...,None],(y-y0)[...,None];fx,fy=fx*fx*(3-2*fx)*.5+fx*.5,fy*fy*(3-2*fy)*.5+fy*.5
    return (a[y0,x0]*(1-fx)+a[y0,x0+1]*fx)*(1-fy)+(a[y0+1,x0]*(1-fx)+a[y0+1,x0+1]*fx)*fy
def suave(h,s):
    f=np.fft.rfft2(h);a=np.fft.fftfreq(h.shape[0])[:,None];b=np.fft.rfftfreq(h.shape[1])[None];return np.fft.irfft2(f*np.exp(-2*(pi*s)**2*(a*a+b*b)),s=h.shape)
def guarda(n,a,dato=False):
    im=bpy.data.images.new(n,a.shape[1],a.shape[0],is_data=dato);im.pixels.foreach_set(np.dstack([a,np.ones(a.shape[:2])]).astype('f').ravel());im.filepath_raw=SAL+n+'.png';im.file_format='PNG';im.save()
def posiciones(x,FTc):
    """Qué punto de la cabeza pinta cada píxel."""
    P=np.full((AL,AN,3),np.nan,'f');u0,u1,v0,v1=CAJA
    for f,t in zip(fs,FTc):
        q=VT[t]
        if q[:,0].min()<u0:continue
        U_=np.stack([(q[:,0]-u0)/(u1-u0)*AN,(q[:,1]-v0)/(v1-v0)*AL],1)
        for tr in((0,1,2),(0,2,3)):
            a,b,c=U_[list(tr)];A=x[[f[k] for k in tr]];lo=np.maximum(np.floor(np.min([a,b,c],0)-1.5),0).astype(int);hi=np.minimum(np.ceil(np.max([a,b,c],0)+2.5),[AN,AL]).astype(int)
            if (hi<=lo).any():continue
            X,Y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5);D=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if abs(D)<1e-9:continue
            s=((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/D;w=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/D;m=(s>-.12)&(w>-.12)&(s+w<1.12);yy,xx=np.nonzero(m);P[yy+lo[1],xx+lo[0]]=A[0]+s[m][:,None]*(A[1]-A[0])+w[m][:,None]*(A[2]-A[0])
    return P
def pinta(x,ojo_z,boca_z):
    r=np.random.default_rng(4);im=bpy.data.images.load(U+'skins/young_caucasian_female2/young_lightskinned_female_diffuse2.png');T=np.empty(2048*2048*4,'f');im.pixels.foreach_get(T);T=T.reshape(2048,2048,4)[...,:3].astype('f')
    FTc=[FT[i] for i in np.where(G=='body')[0]];P=posiciones(x,FTc);u0,u1,v0,v1=CAJA
    X,Y=np.meshgrid((u0+(np.arange(AN)+.5)/AN*(u1-u0))*2048-.5,(v0+(np.arange(AL)+.5)/AL*(v1-v0))*2048-.5);C=remuestra(T,X,Y);hay=np.isfinite(P[...,0]);P=np.where(hay[...,None],P,0)
    N1=suave(r.normal(0,1,(AL,AN)),1.1);N1/=N1.std();N2=suave(r.normal(0,1,(AL,AN)),3.2);N2/=N2.std();N3=suave(r.normal(0,1,(AL,AN)),30);N3/=N3.std()
    lum=C@[.3,.59,.11];C=C+(lum[...,None]-C)*.10;C=C*np.array([1.05,1.045,1.03])
    a=np.abs(P[...,0]);z=P[...,2]-ojo_z;y=P[...,1];cara=paso(-.045,-.075,y)*hay;b=lambda d:np.exp(-d*d)
    # Raíz del pelo del color de la melena
    import melena as ML_;d=P-ML_.CP;az=np.degrees(np.arctan2(d[...,0],-d[...,1]));el=np.degrees(np.arctan2(d[...,2],np.hypot(d[...,0],d[...,1])));cu=paso(.8,6.5,el-linea(az)+N3*.8+N1*.7)*hay
    # La piel de debajo traía pelo castaño corto: se sustituye por tono limpio en toda la zona.
    zona=paso(-14,-3,el-linea(az))*hay*paso(.02,-.02,y*0+np.where((np.abs(az)>82)&(np.abs(az)<106)&(el<8),1,0));liso=np.array([.80,.62,.52]);osc=np.clip((.66-lum)/.12,0,1)*zona;C=C*(1-osc[...,None])+liso*osc[...,None]
    pel=np.array([.60,.45,.29])*(1+.10*N1[...,None]+.07*N3[...,None]);C=C*(1-.88*cu[...,None])+pel*.88*cu[...,None]
    ru=(b(np.hypot((a-.044)/.017,(z+.040)/.014))*.9+.45*b(np.hypot(a/.011,(z+.040)/.010))+.25*b(np.hypot(a/.02,(z+.105)/.012)))*cara;C=C*(1-ru[...,None]*np.array([.00,.13,.11]))
    ce=b(((z-np.interp(a,[.012,.02,.03,.04,.0475,.053],[.0215,.0245,.0272,.0272,.0230,.0180]))/.0034))*paso(.009,.014,a)*paso(.056,.046,a)*cara;C=C*(1-ce[...,None]*np.array([.26,.33,.40]))
    # Aclara la sombra marrón de párpados y nariz que traía la base
    so=np.clip((.70-C@[.3,.59,.11])/.2,0,1)*b(np.hypot((a-.020)/.026,(z+.004)/.030))*cara*np.clip((C@[.3,.59,.11]-.34)/.12,0,1);C=C+(np.array([.84,.66,.57])-C)*(.42*so*(1-ce))[...,None]
    # Labios con su color, sin carmín
    la=np.clip((C[...,0]-C[...,1]-.27)/.10,0,1)*b((z-(boca_z-ojo_z))/.016)*(a<.034)*cara;C=C*(1-la[...,None]*np.array([.04,.09,.05]))
    # Pecas muy leves en nariz y pómulos
    pe=np.zeros((AL,AN));yy,xx=np.nonzero((cara>.5)&(b(np.hypot((a-.022)/.024,(z+.030)/.014))>r.random((AL,AN))));k=r.integers(0,len(yy),240)
    for i in k:
        s=r.uniform(1.6,3.6);R=int(s*3)+1;Y0,X0=yy[i],xx[i]
        if R<Y0<AL-R and R<X0<AN-R:g=np.mgrid[-R:R+1,-R:R+1];pe[Y0-R:Y0+R+1,X0-R:X0+R+1]+=np.exp(-(g[0]**2+g[1]**2)/(2*s*s))*r.uniform(.25,.8)
    C=C*(1-np.clip(pe,0,1)[...,None]*np.array([.12,.20,.24]));C=C*(1+(.020*N1+.016*N2+.012*N3)[...,None]*[.7,1,1.05]);guarda('piel_cabeza',np.clip(C,0,1)[...,:3])
    # Relieve: poro, más marcado en nariz y mejillas, estrías en los labios y raíz del pelo
    po=-np.clip(N2-.55,0,3)*(.45+.8*ru+.5*b(np.hypot(a/.016,(z+.03)/.02)))*(1-la)+.20*N1;h=po*.55+suave(lum,1.2)*9*(1-cu);gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2;gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2;n=np.stack([-gx*.34,-gy*.34,np.ones_like(h)],2);n/=np.linalg.norm(n,axis=2,keepdims=True);guarda('piel_cabeza_n',n*.5+.5,True)
    # Resto del cuerpo: solo se ven brazos y manos; el tronco va tapado con tono liso.
    X,Y=np.meshgrid(np.arange(2048)/2048,np.arange(2048)/2048);t=paso(.13,.17,X)*paso(.64,.60,X)*paso(.40,.44,Y)*paso(1.,.93,Y);t=np.maximum(t,paso(.955,.965,X)*(Y<.2))[...,None];B=T+(((T@[.3,.59,.11])[...,None])-T)*.10;B=B*np.array([1.05,1.045,1.03]);tapa=((X>.17)&(X<.60)&(Y>.42)&(Y<.97))|((X>.955)&(Y<.2));B[tapa]=[.80,.62,.52];np.save(SAL+'piel_base.npy',B.astype('f'))
def uv_cabeza(t):u0,u1,v0,v1=CAJA;q=np.asarray(t,float).copy();return np.stack([(q[:,0]-u0)/(u1-u0),(q[:,1]-v0)/(v1-v0)],1)

def raster(A,FTc,sel,N):
    """Lleva un dato por vértice (n x k) a la textura del cuerpo."""
    P=np.full((N,N,A.shape[1]),np.nan,'f')
    for i in sel:
        f,t=fs[i],FTc[i];U_=VT[t]*N
        for tr in((0,1,2),(0,2,3)):
            a,b,c=U_[list(tr)];V=A[[f[k] for k in tr]];lo=np.maximum(np.floor(np.min([a,b,c],0)-2),0).astype(int);hi=np.minimum(np.ceil(np.max([a,b,c],0)+3),N).astype(int);D=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if (hi<=lo).any() or abs(D)<1e-9:continue
            X,Y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5);s=((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/D;w=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/D;m=(s>-.2)&(w>-.2)&(s+w<1.2);yy,xx=np.nonzero(m);P[yy+lo[1],xx+lo[0]]=V[0]+s[m][:,None]*(V[1]-V[0])+w[m][:,None]*(V[2]-V[0])
    return P
def pinta_brazos(x):
    """Luces y sombras de músculo, rojeces de codo y nudillo, lunares y poro en brazos y manos."""
    import anat;N=2048;r=np.random.default_rng(8);B=np.load(SAL+'piel_base.npy');FTc=[FT[i] for i in np.where(G=='body')[0]];br=[i for i,a in enumerate(fs) if W[a][:,[*range(11,29),*range(34,52)]].sum()>1.4]
    e=vecinos([fs[i] for i in br],len(x));mu=alisa(np.stack([anat.MUSCULO,0*anat.MUSCULO,0*anat.MUSCULO],1),e,1,.5)[:,:1];no=normales(x,FC)
    # Hundimiento: cuánto queda cada punto por debajo de su entorno
    hu=((alisa(x,e,5,.6)-x)*no).sum(1,keepdims=True);nud=W[:,[15,18,21,24,27,38,41,44,47,50]].sum(1,keepdims=True)*W[:,[14,17,20,23,26,37,40,43,46,49]].sum(1,keepdims=True)*4;cod=(W[:,[11]]*W[:,[12]]+W[:,[34]]*W[:,[35]])*4*(no[:,1:2]>.2)
    # Venas finas desde el antebrazo hasta la muñeca, en coordenadas anatómicas.
    vena=np.zeros(len(x))
    for lado in (0,23):
        a,b=(x[juntas[k+n]].mean(0) for k,n in [(("l-" if lado else "r-"),j) for j in ("elbow","hand")])
        eje=u(b-a);t=(x-a)@eje/np.linalg.norm(b-a);d=(x-a)@u(np.cross(eje,[0,1,0]))
        vena+=np.exp(-((d-.004*np.sin(10*t)-.003)/.0019)**2)*paso(.18,.5,t)*paso(1.2,.93,t)*W[:,12+lado]
    if ficha:
        # Coordenadas del dorso en la pose de la foto, independientes del giro de reposo.
        from esq import articulaciones,relajada,posar,deforma
        v=np.load(SAL+"anatomia.npz")["v"];p,_=articulaciones(v);Q=relajada(p,.22);j=posar(p,Q);a=deforma(v,W,p,Q,j)
        eje=u(j[12]-j[13]);lat=j[17]-j[26];lat=u(lat-eje*(eje@lat))
        a[:,0]=-abs(a[:,0]);a=(a-j[13])@np.stack([lat,np.cross(eje,lat),eje],1)
        np.save(SAL+"brazo.npy",raster(a,FTc,br,N))
    P=raster(np.c_[mu,hu,nud,cod,vena],FTc,br,N);hay=np.isfinite(P[...,0]);P=np.where(hay[...,None],P,0);X,Y=np.meshgrid((np.arange(N)+.5)*(2048/N)-.5,(np.arange(N)+.5)*(2048/N)-.5);C=remuestra(B,X,Y)
    n1=suave(r.normal(0,1,(N,N)),1.2);n1/=n1.std();n2=suave(r.normal(0,1,(N,N)),3.4);n2/=n2.std();n3=suave(r.normal(0,1,(N,N)),46);n3/=n3.std()
    m=np.clip(P[...,0]/.0045,-1,1);h=np.clip(P[...,1]/.0022,-1,1);luz=.085*np.clip(m,0,1)+.05*np.clip(-h,0,1);som=.26*np.clip(-m,0,1)+.17*np.clip(h,0,1);C=C*(1+luz[...,None]*[1,1,.95])*(1-som[...,None]*[.72,1.,1.05])
    C*=1-P[...,4:5]*[.12,.025,.02]
    ro=np.clip(P[...,2]*.8+P[...,3]*.9,0,1)*.6;C=C*(1-ro[...,None]*[.02,.15,.15]);C=C*(1+((.016*n1+.018*n2+.026*n3)*hay)[...,None]*[.6,1.1,1.1])
    yy,xx=np.nonzero(hay)
    for i in r.integers(0,len(yy),150):
        s=r.uniform(1.5,3.2);R=int(3*s)+1;a,b=yy[i],xx[i]
        if R<a<N-R and R<b<N-R:g=np.mgrid[-R:R+1,-R:R+1];C[a-R:a+R+1,b-R:b+R+1]*=1-(np.exp(-(g[0]**2+g[1]**2)/(2*s*s))*r.uniform(.2,.7))[...,None]*[.22,.34,.38]
    sa=(C.max(2)-C.min(2))/np.maximum(C.max(2),1e-3);un=np.clip((.17-sa)/.08,0,1)*hay;C=C*(1-un[...,None])+(C@[.3,.59,.11])[...,None]*np.array([1.22,.99,.93])*un[...,None]
    guarda('piel_cuerpo',np.clip(C,0,1))
    al=(-np.clip(n2-.45,0,3)*.55+.22*n1+suave(r.normal(0,1,(N,N)),8)*0)*hay;gx=(np.roll(al,-1,1)-np.roll(al,1,1))/2;gy=(np.roll(al,-1,0)-np.roll(al,1,0))/2;q=np.stack([-gx*.30,-gy*.30,np.ones_like(al)],2);q/=np.linalg.norm(q,axis=2,keepdims=True);guarda('piel_cuerpo_n',q*.5+.5,True)
