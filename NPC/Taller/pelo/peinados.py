from pelo import *
ABAJO=np.array([0,0,-1.])
def ruido_(R,r):return sum(np.sin(R@r.normal(0,120,3)+r.uniform(0,6.28)) for _ in range(5))/1.6

def cuero_hombre(P,U,ore,mujer=False):
    """Nacimiento del pelo masculino, medido en milímetros: frente, sien, patilla, oreja y nuca."""
    x,y,z=P.T*1000;a=np.abs(x);m=1.3*np.sin(x*.55)+1.1*np.sin(z*.5+y*.3)
    al=62-(a/60)**2*16+5*bell((a-36)/12)+m                      # línea de la frente con entradas suaves
    sien=np.interp(z,[-20,0,25,40,60],[57,53,43,32,1])+m       # borde delantero de la sien
    bajo=np.interp(y,[30,60,78,105,117,131,150],[3,-12,18,19,-2,-46,-60] if mujer else [-15,-14,19,20,-2,-44,-58])+m*.6
    if mujer:sien=sien+5;al=al-2
    b=6 if mujer else 2.5;w=paso(-b,3,z-al)*(y<60)+(y>=60);w=np.where(a>46,np.maximum(w*(y>=60),paso(-b,3,y-sien)*(z<62)+(z>=62)*w),w)
    return np.clip(w,0,1)*paso(-3,4,z-bajo)*(1-np.where(z<22,paso(.70,.84,ore),paso(.90,.97,ore)*(z<34))*(y>54))
# Medidas en metros. capas: (separación entre mechones, ancho, grosor) de los grandes a los pequeños.
CORTES={'rapado':dict(arriba=.0045,lados=.0035,alza=1.2,peina=[0,.6,0],n=15000),
 'degradado':dict(arriba=.020,lados=.0035,alza=.80,peina=[0,.75,0],n=9000,capas=[(.0085,.0105,.0050),(.0065,.0065,.0036)],desde=.35),
 'cepillo':dict(arriba=.027,lados=.0045,alza=1.45,peina=[0,.35,0],n=8000,capas=[(.0085,.0095,.0052),(.0065,.0058,.0036)],desde=.30),
 'atras':dict(pega=.011,arriba=.062,lados=.016,alza=.12,peina=[0,1,0],n=6000,capas=[(.0120,.0165,.0060),(.0085,.0100,.0044),(.0075,.0056,.0030)],desde=0),
 'ladeado':dict(pega=.013,arriba=.054,lados=.016,alza=.22,peina=[-1,.55,0],n=6000,raya=.034,capas=[(.0120,.0170,.0062),(.0085,.0105,.0045),(.0075,.0058,.0030)],desde=0),
 'flequillo':dict(arriba=.046,lados=.016,alza=.34,peina=[-.28,-1,0],n=6000,capas=[(.0115,.0150,.0058),(.0085,.0095,.0042),(.0075,.0055,.0030)],desde=0)}
alto_=lambda R:paso(.036,.064,R[:,2])*paso(.165,.125,R[:,1])
def guias(ch,RG,NG,k,r,pasos=7,extra=0.):
    if k.get('pega'):
        # Peinado sobre la cabeza: ningún punto se levanta más de la cuenta.
        G=guias(ch,RG,NG,{**k,'pega':0},r,pasos,extra);h,nn=ch.cerca(G.reshape(-1,3));q=G.reshape(-1,3)-h;d=np.linalg.norm(q,axis=1);s=np.tile(np.linspace(0,1,pasos),len(G));mx=k['pega']*paso(0,.45,s)*(.8+.4*np.repeat(r.random(len(G)),pasos))+extra+.0012;return (h+nn*np.minimum(d,mx)[:,None]).reshape(G.shape)
    a=alto_(RG);nu=paso(.03,-.05,RG[:,2]);m=ruido_(RG,r);L=(k['lados']*(1-.45*nu)*(1-a)+k['arriba']*a)*(1+.16*m)*r.uniform(.82,1.12,len(RG));x0=k.get('raya')
    def campo(p,s,R,NN):
        q=alto_(R)[:,None];l=np.where(R[:,0]>x0,-.8,1.) if x0 else np.ones(len(R));u=np.stack([k['peina'][0]*l+.17*m,k['peina'][1]+.14*m,0*l],1);c=np.stack([0*l,np.where(R[:,1]>.02,.7,.35),-np.ones(len(R))],1)
        d=c*(1-q)+u*q;d=norma(d-NN*(d*NN).sum(1,keepdims=True));return d+NN*(k['alza']*q+.20)*(1-.80*s)+ABAJO*.34*s*q,.5
    cap_=.0010+extra+(.35*k['arriba'] if k['alza']>.7 else .0085)*a*r.uniform(.4,1.,len(RG));return peina(ch,RG,NG,campo,pasos,L,lambda s,d:np.minimum(.8*d,cap_)+.0004+extra*min(1,3*s),1,r)
def separados(P,T,U,N,w,dist,r,n=5000):
    """Raíces repartidas sin amontonarse: ninguna a menos de `dist` de otra."""
    from mathutils.kdtree import KDTree
    R,M_=siembra(P,T,U,N,w,n,r);k=KDTree(n);[k.insert(p,i) for i,p in enumerate(R)];k.balance();vivo=np.ones(n,bool);si=[]
    for i in range(n):
        if vivo[i]:
            si.append(i)
            for _,j,_ in k.find_range(R[i],dist):vivo[j]=False
    return R[si],M_[si]
def corte_hombre(P,T,U,N,ch,w,k,r):
    """Hebras finas de un corte masculino corto: costados pegados y pelusa sobre los mechones."""
    RG,NG=siembra(P,T,U,N,w,1800,r);G=guias(ch,RG,NG,k,r);R,_=siembra(P,T,U,N,w,k['n'],r);return hijas(G,R,RG,0,.0004,.35,r,.0004)
def mechones(P,T,U,N,ch,w,k,r,pasos=11):
    """Mechones cerrados de tres tamaños y a distinta altura, para que el corte no parezca mecánico."""
    from melenas import lazo,junta
    L=[]
    for c,(dist,ancho,grosor) in enumerate(k['capas']):
        W=w*(paso(k['desde']-.1,k['desde']+.25,alto_(P)) if k['desde'] else 1);R,NN=separados(P,T,U,N,np.where(W>.5,W,0),dist,r)
        L.append(lazo(guias(ch,R,NN,k,r,pasos,.0012*c),ch,ancho,grosor,r,.50+.50*alto_(R),2.4,.30))
    return [(d,pasos) for d in L]
