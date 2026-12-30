"""Gesto: manos a la espalda. La derecha recoge la muñeca izquierda y cada dedo se cierra hasta tocar, sin atravesar.
La postura final se resuelve una vez por contacto (agarra) y se reproduce con t de 0 a 1 (manos_atras)."""
from fichero import SAL
from esq import *
from cuerpo import Sup,vecinos,alisa
def slerp(A,B,t):
    R=B@A.T;c=np.clip((np.trace(R)-1)/2,-1,1);a=np.arccos(c)
    if a<1e-6:return A
    e=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]);return rot(e,np.degrees(a)*t)@A
def suav(t):t=np.clip(t,0,1);return t*t*t*(t*(6*t-15)+10)
def giro(R,e):
    """Ángulo de R alrededor de e."""
    a=np.cross(e,[1,0,0.] if abs(e[0])<.8 else [0,1.,0]);a=u(a);b=R@a;b=u(b-e*(b@e));return np.degrees(np.arctan2(np.cross(a,b)@e,a@b))
giro_={}
CODO=.952            # parte del brazo izquierdo que queda entre hombro y muñeca: codo doblado unos 35 grados; el derecho, algo más
RELAJA={0:[[6,10,8],[10,16,9],[13,20,11],[16,23,12],[18,25,13]],23:[[4,8,8],[14,24,13],[18,28,15],[22,32,17],[26,34,19]]}
def tronco(E,T):
    p,Q0,q0=E['p'],E['Q'],E['q'];Q=Q0.copy();q=q0.copy()
    for i,a in((1,1.5),(2,-3.),(3,-8.),(4,-3.),(5,.5)):Q[i]=rot([1,0,0],a*T)@Q0[i]           # recta, pecho fuera y barbilla nivelada
    for i in(1,2,3,4,5):q[i]=q[padre[i]]+Q[padre[i]]@(p[i]-p[padre[i]])
    for s,g in((0,-1),(23,1)):
        for i in(10,11):
            q[i+s]=q[padre[i+s]]+Q[padre[i+s]]@(p[i+s]-p[padre[i+s]])
            if i==10:Q[10+s]=rot([0,0,1],g*13*T)@rot([0,1,0],-g*2*T)@Q0[10+s]
    return Q,q
def brazo(E,Q,q,s,g,W,H,T,dedos,polo=None):
    """Hombro, codo, muñeca y mano: W posición de la muñeca, H giro de la mano, dedos[k][r] grados de cierre."""
    p,Q0,q0=E['p'],E['Q'],E['q'];a=q[11+s];L1,L2=np.linalg.norm(p[12+s]-p[11+s]),np.linalg.norm(p[13+s]-p[12+s])
    d=W-a;D=min(np.linalg.norm(d),(L1+L2)*.999);d=u(d);co=(L1*L1+D*D-L2*L2)/(2*L1*D);e0=u(q0[13+s]-q0[11+s]);po=u(q0[12+s]-(q0[11+s]+e0*((q0[12+s]-q0[11+s])@e0)));po=u(po*(1-T)+u(np.array([g*.66,.74,-.05]) if polo is None else polo)*T);po=u(po-d*(po@d))
    b=a+d*L1*co+po*L1*np.sqrt(max(1-co*co,0));c=a+d*D;q[12+s],q[13+s]=b,c
    Qa=lleva(q0[12+s]-q0[11+s],b-a)@Q0[11+s];cod=np.cross(b-a,c-b);F=base(b-a,cod)@base(p[12+s]-p[11+s],np.cross(p[12+s]-p[11+s],p[13+s]-p[12+s])).T;tw=giro(F@Qa.T,u(b-a));giro_[s]=round(float(tw));Q[11+s]=rot(b-a,np.clip(tw*.5,-55,55)*T)@Qa       # la mitad del giro la pone el antebrazo: la manga no se retuerce
    Qf=lleva(Q[11+s]@(p[13+s]-p[12+s]),c-b)@Q[11+s];e=u(c-b);Q[12+s]=rot(e,.55*T*giro(H@Qf.T,e)+(1-T)*giro(Q0[12+s]@Qf.T,e))@Qf;Q[13+s]=H
    mano(E,Q,q,s,g,T,dedos)
def mano(E,Q,q,s,g,T,dedos):
    p,Q0=E['p'],E['Q'];H=Q[13+s];la=u(H@(p[17+s]-p[26+s]));sf=flexion(p,s);fm=u(H@(p[20+s]-p[13+s]));n_=u(np.cross(fm,la))*g       # n_: hacia donde mira la palma
    for k_ in range(5):
        for r in range(3):
            i=14+s+3*k_+r;pa=H if r==0 else Q1;ac=dedos[k_][r]
            if k_:
                Q1=rot(la,sf*ac)@pa
                if r==0:d_=u(Q1@(p[i+1]-p[i]));Q1=lleva(d_,u(d_-la*(d_@la)*.8))@Q1
            elif r==0:
                dd=u(H@(p[i+1]-p[i]));ab=ac/60.;Q1=lleva(dd,u(dd*.55+fm*.40+n_*(ab-.12)))@H       # el pulgar se opone a la palma
            else:Q1=rot(u(np.cross(u(Q1@(p[i+1]-p[i] if r<2 else p[i]-p[i-1])),n_)),ac)@pa
            Q[i]=slerp(Q0[i],Q1,T) if T<1 else Q1;q[i]=q[padre[i]]+Q[padre[i]]@(p[i]-p[padre[i]])
def resto(E,Q,q):
    p=E['p']
    for i in(6,7,8,9,29,30,31,32,52,53):q[i]=q[padre[i]]+Q[padre[i]]@(p[i]-p[padre[i]])
def marco_mano(E,s,fd,nu):p=E['p'];return base(u(fd),nu)@base(p[20+s]-p[13+s],p[17+s]-p[26+s]).T
def agarra(P,E,ver=True):
    """Resuelve el agarre contra las mallas de verdad: ropa, brazo contrario y dedos."""
    p,Q0,q0=E['p'],E['Q'],E['q'];z=next(a for a in P if a['n']=='brazos');v0,w,f=z['v'],z['w'],[tuple(a) for a in z['f']];izq=w[:,34:52].sum(1)>.5;fI=[a for a in f if izq[list(a)].all()];fD=[a for a in f if not izq[list(a)].any()]
    def piel(Q,q,k=slice(None)):R=np.einsum('nij,nkj->nik',Q,Q0);return deforma(v0[k],w[k],q0,R,q,0.)
    Q,q=tronco(E,1.);L=sum(np.linalg.norm(p[i+1]-p[i]) for i in(11,12));R=np.einsum('nij,nkj->nik',Q,Q0);V,Fr=[],[]
    for a in P:
        if a['n'] in('polo','cinturon','pantalon','trabilla'):
            k=sum(map(len,V));vv=deforma(a['v'],a['w'],q0,R,q,0.);m=(vv[:,1]>.0)&(np.abs(vv[:,0])<.17)&(vv[:,2]<1.25)&(vv[:,2]>.7);V.append(vv);Fr+=[tuple(x+k for x in t) for t in a['f'] if m[list(t)].all()]
    Sr=Sup(np.concatenate(V),Fr)
    def holg(x):       # cuánto queda cada punto por detrás de la ropa
        o=[]
        for b in x:
            h=Sr.rayo(np.array([b[0],.6,b[2]]),np.array([0,-1.,0]))[0];o.append(b[1]-h[1] if h is not None else 1.)
        return np.array(o)
    yb=.13;C=np.array([.004,yb,0.]);a=q[34];des=CODO*L
    C[2]=a[2]-np.sqrt(des**2-(a[0]-.010)**2-(yb+.03-a[1])**2)
    fdD=np.array([.66,.0,-.76]);nuD=np.array([.76,0,.66]);ddD=[list(x) for x in RELAJA[0]];ddI=[list(x) for x in RELAJA[23]];sep=.030
    pD=(w[:,11:29].sum(1)>.5)&(w[:,[12]].sum(1)<.9);nd=lambda s,ks:w[:,[14+s+3*k+r for k in ks for r in range(3)]].sum(1)
    palma=(~izq)&(w[:,13]+w[:,14]*.9>.5);HD=marco_mano(E,0,fdD,nuD)
    def monta(dD,dI):
        Q,q=tronco(E,1.);WD=C-u(fdD)*.066;brazo(E,Q,q,0,-1,WD,HD,1.,dD)
        fdI=u(np.array([-.52,.10,-.85]));HI=marco_mano(E,23,fdI,np.array([-.85,.0,.52]));WI=C+[0,sep,0]-fdI*.012;brazo(E,Q,q,23,1,WI,HI,1.,dI);resto(E,Q,q);return Q,q
    for it in range(14):       # separa de la ropa y asienta la muñeca en la palma
        Q,q=monta([[a*.2 for a in b] for b in ddD],ddI);x=piel(Q,q);SI=Sup(x,fI);k=(~izq)&(w[:,13:29].sum(1)>.5);g1=holg(x[k]).min();g2=SI.dist(x[palma])[0].min();C[1]+=np.clip(.0035-g1,-.02,.02);sep+=np.clip(.0004-g2,-.01,.01)
        if abs(.0035-g1)<4e-4 and abs(.0004-g2)<3e-4:break
    if ver:print('ropa',g1.round(4),'palma',g2.round(4),'sep',round(sep,4),'C',C.round(3),it)
    # La mano izquierda cuelga suelta: solo se comprueba contra la ropa y la derecha. Los dedos de la derecha se cierran tramo a tramo.
    M=np.array([[62,34,26],[72,78,48],[74,82,50],[76,82,50],[78,80,48]],float);cie=np.array([[a*.2 for a in b] for b in ddD]);SI=Sup(x,fI);print('giro húmero',giro_.copy())
    hist=[]
    for k in range(5):
        libre=[True]*3
        for paso_ in range(60):
            if not any(libre):break
            nue=cie.copy()
            for r in range(3):
                if libre[r]:nue[k,r]=min(cie[k,r]+M[k,r]/40,M[k,r])
            Q,q=monta(nue,ddI);x=piel(Q,q);toca=[]
            for r in range(3):
                m=(~izq)&(w[:,14+3*k+r]>.4);d=min(SI.dist(x[m])[0].min(),1.);toca.append(d<.0004)
            if any(toca):
                r0=max(r for r in range(3) if toca[r])
                for r in range(r0+1):libre[r]=False       # lo que ya toca, y lo que lo sostiene, se queda quieto
            else:
                cie=nue
            if (cie[k]>=M[k]-1e-6).all():break
        hist.append(cie[k].round(0).tolist())
    Q,q=monta(cie,ddI);x=piel(Q,q);SI=Sup(x,fI);m=~izq&(w[:,13:29].sum(1)>.5);dm=SI.dist(x[m])[0];mi=izq&(w[:,36:52].sum(1)>.5)
    if ver:print('dedos',hist);print('mínimo mano-muñeca',dm.min().round(5),'dentro',int((dm<-.0005).sum()),'| izq-ropa',holg(x[mi]).min().round(4),'| der-ropa',holg(x[m]).min().round(4),'codo',[np.degrees(np.arccos(u(q[12+s]-q[11+s])@u(q[13+s]-q[12+s]))).round(0) for s in(0,23)])
    A=dict(WD=q[13],WI=q[36],HD=Q[13],HI=Q[36],dD=cie,dI=np.array(ddI,float));np.savez(SAL+'agarre.npz',**A);return A
def manos_atras(E,t,A):
    """Q global por hueso y posiciones, con t de 0 (reposo) a 1 (manos cogidas). La derecha llega antes; la izquierda se posa y entonces se cierran los dedos."""
    T=suav(t/.92);Q,q=tronco(E,T);q0,Q0=E['q'],E['Q']
    for s,g,W1,H1,ta,tb in((0,-1,A['WD'],A['HD'],0,.80),(23,1,A['WI'],A['HI'],.06,.90)):
        x=suav((t-ta)/(tb-ta));W0=q0[13+s];M=np.array([g*.43,.17,W0[2]+.07]);W1=W1+np.array([g*.05,.05,.0])*(1-suav((t-.55)/.35)) if x<1 else W1
        W=(1-x)**2*W0+2*x*(1-x)*M+x*x*W1;H=slerp(Q0[13+s],H1,x);d=A['dD'] if s==0 else A['dI'];c=suav((t-.80)/.20) if s==0 else 1.;ab=np.array(RELAJA[s],float)*.45;brazo(E,Q,q,s,g,W,H,x,d*c+ab*(1-c) if s==0 else d)
    resto(E,Q,q);return Q,q
def fija(P,E,Q,q,vol=.75):
    """Malla final deseada de cada pieza: conserva el volumen del hombro y alisa la axila; los remates siguen a la tela."""
    from mathutils.kdtree import KDTree
    R=np.einsum('nij,nkj->nik',Q,E['Q']);po=next(z for z in P if z['n']=='polo');a=deforma(po['v'],po['w'],E['q'],R,q,vol);ev=vecinos(po['f'],len(a));k=np.max([np.exp(-(np.linalg.norm(a-(q[11+s]-[0,0,.075]),axis=1)/.085)**4) for s in(0,23)],0)[:,None];mv=(alisa(a,ev,16,.6)-a)*k;t=KDTree(len(a));[t.insert(c,i) for i,c in enumerate(po['v'].tolist())];t.balance();o=[]
    for z in P:
        x=deforma(z['v'],z['w'],E['q'],R,q,vol if z['n']!='brazos' else 0.) if z.get('hueso') is None else deforma(z['v'],z['w'],E['q'],R,q,0.)
        if z['n']=='polo':x=a+mv
        elif z.get('ref')=='tela' and z['v'][:,2].mean()>1.1:x=x+mv[[t.find(c)[1] for c in z['v'].tolist()]]
        o.append(x)
    return o
def aplica(P,E,Q,q):
    return [dict(z,v=x) for z,x in zip(P,fija(P,E,Q,q))]
