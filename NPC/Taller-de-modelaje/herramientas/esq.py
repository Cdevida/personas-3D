"""54 huesos de siempre: mismos nombres, jerarquía y orientaciones; las posiciones son las de esta persona."""
from anat import *
AQ=os.path.dirname(os.path.abspath(__file__))
Z=np.load(AQ+'/marcos.npz');padre=Z['padre'];nombres=[str(a) for a in Z['nombres']]
C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])            # glTF → Blender
R0=C@Z['M'][:,:3,:3];P0=(C@Z['M'][:,:3,3].T).T
W=pesos()
def u(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def articulaciones(v):
    j={k:v[i].mean(0) for k,i in juntas.items()};p=np.zeros((54,3))
    cad=(j['l-upper-leg']+j['r-upper-leg'])/2
    p[0]=cad+[0,0,.024];cu=j['neck'];sp=sorted((j[f'spine-{i}'] for i in(1,2,3,4)),key=lambda q:q[2])
    zz=np.array([p[0][2]]+[q[2] for q in sp]+[cu[2]]);yy=np.array([p[0][1]]+[q[1] for q in sp]+[cu[1]])
    for k,t in((1,.195),(2,.414),(3,.606)):z=p[0][2]+(cu[2]-p[0][2])*t;p[k]=[0,np.interp(z,zz,yy),z]
    p[4]=cu;p[5]=j['head']
    for s,l in((0,'r-'),(23,'l-')):
        p[6+s],p[7+s],p[8+s]=j[l+'upper-leg'],j[l+'knee'],j[l+'ankle'];p[9+s]=j[l+'toe-3-1'] ;p[9+s,2]=max(p[9+s,2],.022)
        p[10+s],p[11+s],p[12+s],p[13+s]=j[l+'clavicle'],j[l+'shoulder'],j[l+'elbow'],j[l+'hand']
        for d in range(5):
            for r in range(3):p[14+s+3*d+r]=j[f'{l}finger-{d+1}-{r+1}']
    p[52]=p[53]=cad
    return p,{s:np.array([j[f'{l}finger-{d+1}-4'] for d in range(5)]) for s,l in((0,'r-'),(23,'l-'))}
def base(x,g):
    x=u(x);z=u(np.cross(x,g));return np.stack([x,np.cross(z,x),z],1)
def marcos(p,yemas=None):
    """Marco anatómico de cada hueso: eje del segmento y una guía de giro."""
    A=np.tile(np.eye(3),(54,1,1))
    for s in(0,23):
        a,b,c=p[11+s],p[12+s],p[13+s];codo=np.cross(b-a,c-b);nud=p[17+s]-p[26+s]
        A[10+s]=base(a-p[10+s],[0,1,0]);A[11+s]=base(b-a,codo);A[12+s]=base(c-b,codo);A[13+s]=base(p[20+s]-c,nud)
        lat=np.cross(p[20+s]-c,nud)
        for d in range(5):
            for r in range(3):
                i=14+s+3*d+r;e=(p[i+1]-p[i]) if r<2 else (yemas[s][d]-p[i] if yemas else p[i]-p[i-1]);A[i]=base(e,nud if d else lat)
        A[6+s]=base(p[7+s]-p[6+s],[1,0,0]);A[7+s]=base(p[8+s]-p[7+s],[1,0,0]);A[8+s]=np.eye(3);A[9+s]=np.eye(3)
    for k in(1,2,3,4):A[k]=np.eye(3)
    return A
def enlace(p,yemas=None):
    A0=marcos(P0);A=marcos(p)
    return np.einsum('nij,nkj,nkl->nil',A,A0,R0)
def rot(eje,g):
    e=u(np.array(eje,float));a=np.radians(g);K=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def lleva(a,b):
    a,b=u(a),u(b);c=np.cross(a,b);s=np.linalg.norm(c);return np.eye(3) if s<1e-7 else rot(c,np.degrees(np.arctan2(s,a@b)))
def flexion(p,s):
    """Sentido de cierre de los dedos alrededor del eje de nudillos: el de la curva natural de la mano."""
    la=u(p[17+s]-p[26+s]);return np.sign(sum(np.cross(u(p[15+s+3*k]-p[14+s+3*k]),u(p[16+s+3*k]-p[15+s+3*k]))@la for k in(1,2,3,4)))
def relajada(p,t=1.):
    """Giros en mundo de cada hueso: de la postura A al reposo natural, con peso t."""
    Q=np.tile(np.eye(3),(54,1,1))
    for s,g in((0,-1),(23,1)):
        a,b,c=p[11+s],p[12+s],p[13+s]
        ob=u(np.array([g*np.sin(np.radians(getattr(ficha,"abduccion",9))),-.015,-1.]));oc=u(np.array([g*(getattr(ficha,"apertura",.155) if ficha else .045),-.30,-1.]))
        q=lleva(b-a,u(b-a)*(1-t)+ob*t);Q[10+s]=rot([0,1,0],g*3.*t)
        Q[11+s]=q;d=q@(c-b);q2=lleva(d,u(d)*(1-t)+oc*t)@q
        Q[12+s]=q2;m=q2@(p[20+s]-c);om=u(np.array([g*.0,-.20,-1.]));h=lleva(m,u(m)*(1-t)+om*t)@q2
        # Palma hacia el muslo
        nud=h@(p[17+s]-p[26+s]);e=u(h@(p[20+s]-c));n=u(nud-e*(nud@e));ob_=np.array([g*.12,-1,0.]);ob_=u(ob_-e*(ob_@e));an=np.degrees(np.arctan2(np.cross(n,ob_)@e,n@ob_));Q[13+s]=rot(e,an*t*(.24 if ficha else .62))@h;Q[12+s]=rot(u(q2@(c-b)),an*t*.40)@q2
        H=Q[13+s];la=u(H@(p[17+s]-p[26+s]))
        sf=flexion(p,s)
        for k in range(5):
            for r in range(3):
                i=14+s+3*k+r;ac=([4,4,3] if k==0 else ([6+2*k,12+2*k,8] if ficha else [13+4*k,25+3*k,15]))[r];pa=Q[13+s] if r==0 else Q[i-1]
                Q[i]=rot(la,sf*ac*t)@pa if k else pa
                if k and r==0:d_=u(Q[i]@(p[i+1]-p[i]));Q[i]=lleva(d_,u(d_-la*(d_@la)*.6*t))@Q[i]
                if i==14+s:d_=u(H@(p[i+1]-p[i]));Q[i]=lleva(d_,u(d_*(1-.55*t)+e*.55*t))@H
        x=p[7+s]-p[6+s];ox=u(np.array([g*.075,x[1]/abs(x[2]),-1]));qx=lleva(x,u(x)*(1-t)+ox*t);Q[6+s]=qx
        y=p[8+s]-p[7+s];oy=u(np.array([g*.045,y[1]/abs(y[2]),-1]));Q[7+s]=lleva(y,u(y)*(1-t)+oy*t);Q[8+s]=Q[9+s]=np.eye(3)
    return Q
def posar(p,Q):
    q=p.copy()
    for i in range(54):
        if padre[i]>=0:q[i]=q[padre[i]]+Q[padre[i]]@(p[i]-p[padre[i]])
    return q
def quat(R):
    q=np.zeros((len(R),4))
    for i,m in enumerate(R):
        t=np.trace(m)
        if t>0:s=np.sqrt(t+1)*2;q[i]=[.25*s,(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s]
        else:
            k=np.argmax(np.diag(m));a,b=(k+1)%3,(k+2)%3;s=np.sqrt(max(1+m[k,k]-m[a,a]-m[b,b],1e-12))*2;q[i,0]=(m[b,a]-m[a,b])/s;q[i,1+k]=.25*s;q[i,1+a]=(m[a,k]+m[k,a])/s;q[i,1+b]=(m[b,k]+m[k,b])/s
        if q[i,0]<0:q[i]*=-1
    return q
def qm(a,b):
    w,x,y,z=a.T;W_,X,Y,Z_=b.T;return np.stack([w*W_-x*X-y*Y-z*Z_,w*X+x*W_+y*Z_-z*Y,w*Y-x*Z_+y*W_+z*X,w*Z_+x*Y-y*X+z*W_],1)
def deforma(v,w,p,Q,q,volumen=.6):
    """Mezcla de deformación lineal y de cuaterniones duales (esta conserva el volumen del hombro)."""
    T=q-np.einsum('nij,nj->ni',Q,p)
    lin=np.einsum('vn,nij,vj->vi',w,Q,v)+w@T
    r=quat(Q);d=.5*qm(np.c_[np.zeros(54),T],r);sg=np.sign(r@r.T);sg[sg==0]=1;w_=w*sg[w.argmax(1)];R=w_@r;D=w_@d;n=np.linalg.norm(R,axis=1,keepdims=True);R/=n;D/=n
    c=R*[1,-1,-1,-1];x=qm(qm(R,np.c_[np.zeros(len(v)),v]),c)[:,1:]+2*qm(D,c)[:,1:]
    return lin*(1-volumen)+x*volumen
