"""Gorra de servicio con visera, bordado frontal y ajuste posterior. Conserva todo el peinado."""
import numpy as np
from uniforme import *;import uniforme as UN
from cuerpo import Sup
# Gorra de béisbol. Gajos con caída progresiva y visera en arco.
O=np.array([0,-.050,1.6585]);AL=np.radians(-6.5);RX=np.array([[1,0,0],[0,np.cos(AL),np.sin(AL)],[0,-np.sin(AL),np.cos(AL)]])   # filas: ejes de la gorra
A,B,CY,H=.0762,.1035,.0050,.0765;AP,ARCO=27.,.041;VI=62.;CIMA=.0100;PIEL=None      # PIEL: vértices de la cabeza, para que el pelo ceñido no se hunda en ella
HUECO=np.array([0,CY+B,.0268])
def al(q):return (np.asarray(q)-O)@RX.T
def del_(q):return np.asarray(q)@RX+O
def techo(y):return H+.042*(y-CY)
def casco(f,r,z):
    """Punto de la gorra: giro, fracción de radio y altura."""
    f,r,z=np.broadcast_arrays(f,r,z);co=np.cos(f);return np.stack([A*r*np.sin(f)*(1+.13*np.clip(co,0,1)*np.sin(f)**2),CY-B*r*np.sign(co)*np.abs(co)**np.where(co>0,.76,.90),z],-1)
def borde(f):return .0035*np.clip(1-(np.degrees(np.abs(f))/VI)**2,0,1)
def pared(z):return 1-.030*np.clip(z/H,0,1)**1.6      # se cierra un poco hacia arriba
_f=np.linspace(-np.pi,np.pi,721);_q=casco(_f,1.,0.);_a=np.arctan2(_q[:,0]/A,-(_q[:,1]-CY)/B);_o=np.argsort(_a);_a,_r=_a[_o],np.hypot(_q[:,0]/A,(_q[:,1]-CY)/B)[_o]
def fuera(q):f=np.arctan2(q[...,0]/A,-(q[...,1]-CY)/B);return f,np.hypot(q[...,0]/A,(q[...,1]-CY)/B)/np.interp(f,_a,_r)
def tabla():
    """Cuánto ocupa la cabeza (sin orejas) en cada giro y altura."""
    q=al(PIEL);f,x=fuera(q);G=np.zeros((37,16));i=np.round(np.degrees(np.abs(f))/5).astype(int);k=np.round((q[:,2]+.06)/.01).astype(int);m=(k>=0)&(k<16)&(x<1.02);np.maximum.at(G,(i[m],k[m]),x[m])
    for _ in range(3):n=np.max([np.roll(G,a,0)*((np.arange(37)+0>=abs(a))[:,None]) for a in(-1,0,1)]+[np.roll(G,a,1) for a in(-1,1)],0)*.985;G=np.where(G>0,G,n)
    return G
def cabeza_en(f,z):
    G=tabla.g;a=np.clip(np.degrees(np.abs(f))/5,0,35.99);b=np.clip((z+.06)/.01,0,14.99);i,k=a.astype(int),b.astype(int);s,t=a-i,b-k;return (G[i,k]*(1-s)+G[i+1,k]*s)*(1-t)+(G[i,k+1]*(1-s)+G[i+1,k+1]*s)*t
def aplasta(V):
    """El pelo que cae dentro se ciñe entre la cabeza y la gorra; por debajo del borde se va soltando y por el hueco sale libre."""
    if PIEL is not None and not hasattr(tabla,'g'):tabla.g=tabla()
    q=al(V);te=techo(q[:,1]);f,x=fuera(q);c=cabeza_en(f,q[:,2])+.006 if PIEL is not None else .80;tope=np.maximum(.955*pared(q[:,2]),c+.006);ini=np.minimum(c,tope-.006);an=tope-ini;n=np.where(x>ini,ini+an*(1-np.exp(-(x-ini)/an)),x);k=paso(-.045,.000,q[:,2])*(1-paso(.80,.95,(q[:,1]-CY)/B)*paso(.034,.026,np.abs(q[:,0]))*paso(.006,.013,q[:,2])*paso(.050,.042,q[:,2]))
    e=1+(n/np.maximum(x,1e-6)-1)*k;q[:,0]*=e;q[:,1]=CY+(q[:,1]-CY)*e;q[:,2]=np.minimum(q[:,2],te+CIMA*np.clip(1-x*x,0,1)-.003);return del_(q)
def tapado(V):
    q=al(V);f=np.degrees(np.abs(fuera(q)[0]));return (q[:,2]>.014+borde(np.radians(f)))&~((f>180-AP-14)&(q[:,2]<ARCO+.012))
def pela(z,pelo=True):
    """Quita las caras de pelo (o de cuero cabelludo) que nunca se ven bajo la gorra."""
    v=aplasta(z['v']) if pelo else z['v'];o=tapado(v);ok=np.array([not o[list(a)].all() for a in z['f']]);l=[len(a) for a in z['f']];q=np.repeat(ok,l);f=[a for a,k in zip(z['f'],ok) if k]
    if not f:return None
    us=np.unique(np.concatenate([np.array(a) for a in f]));nu=-np.ones(len(v),int);nu[us]=np.arange(len(us));z=dict(z,v=v[us],f=[tuple(int(nu[i]) for i in a) for a in f],uv=np.asarray(z['uv'])[q] if z['uv'] is not None else None)
    for k in('w','D','NV','col'):
        if z.get(k) is not None:z[k]=np.asarray(z[k])[us]
    if z.get('nor') is not None:z['nor']=np.asarray(z['nor'])[q]
    return z
def gorra():
    UN.piezas.clear();g=np.radians;COS=(-118,-62,62,118);fs=set(np.arange(-180,180,5.).round(2))
    for s in COS:fs|={round(s+d,2) for d in(-3,-1.4,-.6,0,.6,1.4,3)}
    for d in(AP,AP-.25,AP-1,AP-2.5,AP-5,AP+1.5):fs|={round(180-d,2),round(-180+d,2)}
    f=g(np.array(sorted(fs)));gr=np.degrees(f);de=np.abs(np.abs(gr)-180);zt=techo(casco(f,1.,0.)[:,1]);z0=ARCO*np.sqrt(np.clip(1-(de/AP)**2,0,1))+borde(f)
    s=np.linspace(0,1,12);Z=z0[:,None]+(zt-.0105-z0)[:,None]*s[None];R_=pared(Z)
    canto=[(.962,-.0068),(.951,-.0036),(.937,-.0014),(.9285,-.0002),(.919,.0004),(.908,-.0001)]+[(k,CIMA*(1-(k/.908)**2)**.85) for k in(.885,.83,.74,.62,.50,.37,.25,.12,.003)]            # canto blando, ribete y techo apenas abombado
    Z=np.c_[Z,np.stack([zt+b for a,b in canto],1)];R_=np.c_[R_,np.tile([a for a,b in canto],(len(f),1))];F=np.repeat(f[:,None],Z.shape[1],1)
    dm=np.min([np.abs((gr-c+180)%360-180) for c in COS],0)[:,None]*np.pi/180*.085*1000;rec=(np.arange(Z.shape[1])<12)[None]
    R_=R_+rec*(-.0105*np.exp(-(dm/.8)**2)+.004*np.exp(-((dm-2.4)/1.2)**2)+np.sin(np.pi*np.clip(Z/H,0,1)**.8)*(.007*np.sin(3*F+45*Z+.6)*np.sin(5*F+1.)+.0045*np.sin(9*F-70*Z)*np.sin(2*F+.4)))      # costuras hundidas y tela blanda, con sus arrugas
    Q=casco(F,R_,Z);Q[:,12:,2]=techo(Q[:,12:,1])+np.array([b for a,b in canto])[None];Q[...,2]+=np.where(R_<.97,.0014*np.sin(3*F+1.)*np.sin(np.pi*np.clip(R_/.95,0,1))*np.clip(R_/.5,0,1)**2+.0007*np.sin(7*F)*np.clip(R_/.95,0,1)**3,0)
    W_=del_(Q);du=np.roll(W_,-1,0)-np.roll(W_,1,0);sg=np.sign((np.cross(du,np.gradient(W_,axis=1))*(W_-del_([0,CY,H*.5]))).sum());V,fa=lamina(W_,.0013,True,int(sg));pon('gorra',V,fa,'sarga',caja_uv(V,fa,.05),hueso=5);Sg=Sup(V,fa)
    def linea(gs,r,z):return del_(casco(g(np.asarray(gs,float)),r,z))
    vu=np.arange(-180+AP+1,180-AP,2.);tod=np.arange(-180,181,2.);zt_=lambda gs:techo(casco(g(gs),1.,0.)[:,1])
    L=[linea(np.full(12,c+d),1.,np.linspace(.004,H-.013,12)) for c in COS for d in(-2.4,2.4)]+[linea(vu,1.006,.0195),linea(vu,1.004,.0030+borde(g(vu))),linea(tod,.965,zt_(tod)-.0085),linea(tod,.89,zt_(tod)+.004)]
    a=np.linspace(-1,1,40);L.append(linea(180+a*(AP+1.8),1.006,(ARCO+.0026)*np.sqrt(np.clip(1-a*a,0,1))+.002));costura('pespunte_gorra',Sg,L,'hilo',.0036)
    for c in(-97,-83,83,97):
        P=linea([c],1.,.055)[0];h=Sg.cerca(P[None])[0][0];m=u(P-del_([0,CY,.055]));a=u(np.cross(m,[0,0,1.]));b=np.cross(m,a);w=np.linspace(0,2*np.pi,15);V,fa=tubo(h+m*.0008+.0025*(np.cos(w)[:,None]*a+np.sin(w)[:,None]*b),.0007,5);pon('gorra_ojal',V,fa,'hilo',None,hueso=5)
    # Badana interior y tira trasera con hebilla a un lado
    w=g(np.linspace(-180+AP+1,180-AP-1,72));V,fa=lamina(del_(np.stack([casco(w,.972,borde(w)+a) for a in(0,.008,.016,.024)],1)),.0012,False,1);pon('gorra_badana',V,fa,'hilo2',None,hueso=5)
    w=np.pi+g(np.linspace(-AP-5,AP+5,30));R=del_(np.stack([casco(w,k_,z_) for z_,k_ in((0,1.006),(.0045,1.012),(.0090,1.011),(.0130,1.004))],1));nn=np.cross(np.gradient(R,axis=0),np.gradient(R,axis=1))[15,1];V,fa=lamina(R,.0018,False,1 if nn[1]>0 else -1);pon('gorra_tira',V,fa,'sarga',caja_uv(V,fa,.05),hueso=5);costura('pespunte_gorra',Sup(V,fa),[R[1:-1,1]+[0,.002,-.002],R[1:-1,2]+[0,.002,.002]],'hilo',.0036)
    a=np.pi+g(17.);V,fa=bloque(.0105,.0175,.0034,.002);ro=np.array([[np.cos(a-np.pi),np.sin(a-np.pi),0],[-np.sin(a-np.pi),np.cos(a-np.pi),0],[0,0,1]]);pon('gorra_hebilla',del_(V@ro+casco(a,1.028,.0066)),fa,'plastico',None,hueso=5)
    # Visera: arranca en el borde, sale 82 mm, baja un poco y se curva hacia los lados
    n_u,n_v=45,11;U=np.linspace(-1,1,n_u);fi=U*g(VI);P0=casco(fi,1.,borde(fi));v=np.linspace(0,1,n_v);lar=.082*(1-np.abs(U)**2.4)**.75;Q=np.zeros((n_u,n_v,3))
    for j,k in enumerate(v):Q[:,j]=P0+np.stack([0*U,-lar*k,0*U],1);Q[:,j,2]+=-.176*lar*k-.023*(Q[:,j,0]/.070)**2*np.minimum(1,lar*k/.040)+.0010
    Q[:,0,1]+=.006;R=del_(Q);nn=np.cross(np.gradient(R,axis=0),np.gradient(R,axis=1));sg=1 if nn[22,5,2]>0 else -1;V,fa=lamina(R,.0028,False,sg);pon('gorra_visera',V,fa,'sarga',caja_uv(V,fa,.05),hueso=5);E_=R+u(nn)*sg*.0028
    costura('pespunte_visera',Sup(V,fa),[E_[2:-2,j] for j in(3,5,7,9)],'hilo',.0036)
    # Escudo delante y rótulo sobre el hueco
    def pega(n,gi,z,w,h,nx,ny,caja,sale):
        c,c1=linea([gi],1.01,z)[0],linea([gi],1.01,z+.01)[0];e1=u(c1-c);d=u(np.cross(e1,[1.,0,0]));d=d*np.sign(-d[1]*np.cos(g(gi))*-1);X=proyecta(Sg,c,d,(0,0,1),w,h,nx,ny,sale,k=5);fa=rejilla(nx,ny);a=np.cross(X[1,0]-X[0,0],X[0,1]-X[0,0])@d;fa=fa if a<0 else [t[::-1] for t in fa];pon(n,X.reshape(-1,3),fa,'bordado',uvr(nx,ny,caja,fa),hueso=5)
    pega('gorra_escudo',0.,.036,.035,.042,16,18,(1370,110,1930,810),.0018)
    R=[]
    for z in UN.piezas:w=np.zeros((len(z['v']),54));w[:,5]=1;R.append(dict(z,w=w,D=None,NV=None))
    UN.piezas.clear();return R

def redondea(v):
    """Recoge los gajos hacia la corona manteniendo la visera y la banda de ajuste."""
    p=al(v)
    r=fuera(p)[1]
    k=np.clip((p[:,2]-.009)/max(H-.009,.01),0,1)
    # La corona conserva aire sobre la cabeza y cae más hacia la nuca.
    radio=np.clip(r,0,1.05)
    p[:,2]+=k*(.011-.023*radio**3*k+.004*np.clip((CY-p[:,1])/B,-1,1))
    p[:,0]*=1-.192*k**2.25
    p[:,1]=CY+(p[:,1]-CY)*(1-.158*k**2.2)
    return del_(p)
