"""Remates del uniforme sobre polo y pantalón ya simulados: cuello, tapeta, puños, hombreras, emblemas, cinturón y equipo."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cuerpo import *
import pickle
from math import pi
from fichero import SAL
ARMAS='../Armas-realistas/Modelos/'
def u(a):a=np.asarray(a,float);return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
piezas=[]
def pon(n,v,f,mat,uv=None,ref=None,hueso=None,liso=True,nor=None,col=None):piezas.append(dict(nor=nor,col=col,n=n,v=np.asarray(v,float),f=[tuple(map(int,a)) for a in f],mat=mat,uv=uv,ref=ref,hueso=hueso,liso=liso))
def caja_uv(v,f,esc,base=None):
    """UV en metros reales: cada cara se proyecta por el eje que mira; la trama es tan fina que no se ve el cambio."""
    b=np.asarray(v if base is None else base);o=[]
    for a in f:
        q=b[list(a)];n=np.zeros(3)
        for i in range(len(q)):n+=np.cross(q[i],q[(i+1)%len(q)])
        k=np.abs(n).argmax();c={0:(1,2),1:(0,2),2:(0,1)}[k];o.append(q[:,c]/esc)
    return np.concatenate(o)
def rejilla(n,m,cierra=False):return [(i*m+j,i*m+j+1,((i+1)%n)*m+j+1,((i+1)%n)*m+j) for i in range(n if cierra else n-1) for j in range(m-1)]
def lamina(Q,g,cierra=False,sent=1):
    """Hoja con canto: rejilla n x m de puntos a dos caras, con grosor g hacia la normal."""
    n,m=Q.shape[:2];du=np.gradient(Q,axis=0) if not cierra else (np.roll(Q,-1,0)-np.roll(Q,1,0));N=u(np.cross(du,np.gradient(Q,axis=1)))*sent
    V=np.concatenate([(Q+N*g).reshape(-1,3),Q.reshape(-1,3)]);k=n*m;A=rejilla(n,m,cierra);A=A if sent>0 else [a[::-1] for a in A];f=A+[tuple(x+k for x in a[::-1]) for a in A]
    from collections import Counter
    c=Counter();[c.update([(a[i],a[(i+1)%4])]) for a in A for i in range(4)]
    f+=[(b,a,a+k,b+k) for (a,b) in c if (b,a) not in c];return V,f
def lazos(v,f):
    """Bordes abiertos, cada uno en orden."""
    from collections import Counter,defaultdict
    c=Counter();[c.update([tuple(sorted((a[i],a[(i+1)%len(a)])))]) for a in f for i in range(len(a))];g=defaultdict(list)
    for (a,b),k in c.items():
        if k==1:g[a].append(b);g[b].append(a)
    L=[];vis=set()
    for s in g:
        if s in vis:continue
        l=[s];vis.add(s)
        while True:
            q=[b for b in g[l[-1]] if b not in vis]
            if not q:break
            l.append(q[0]);vis.add(q[0])
        L.append(np.array(l))
    return L
def remuestrea(p,n,cierra=True):
    q=np.concatenate([p,p[:1]]) if cierra else p;d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];s=np.linspace(0,d[-1],n,endpoint=not cierra);return np.stack([np.interp(s,d,q[:,k]) for k in range(3)],1)
def alisa_lazo(p,k):
    for _ in range(k):p=.5*p+.25*(np.roll(p,1,0)+np.roll(p,-1,0))
    return p
def proyecta(S,c,d,arriba,w,h,nx,ny,sale=.0008,giro=0.,forma=None,k=0):
    """Pega una rejilla w x h sobre la prenda mirando en la dirección d. forma(s,t)->desfase lateral."""
    d=u(d);r=u(np.cross(d,arriba));a=u(np.cross(r,d));r,a=r*np.cos(giro)+a*np.sin(giro),a*np.cos(giro)-r*np.sin(giro);Q=np.zeros((nx,ny,3));N=np.zeros((nx,ny,3));ult=None
    for i,s in enumerate(np.linspace(-.5,.5,nx)):
        for j,t in enumerate(np.linspace(-.5,.5,ny)):
            o=np.asarray(c)+r*s*w+a*t*h;o=o if forma is None else np.asarray(c)+r*forma(s,t)[0]*w+a*forma(s,t)[1]*h;hh,nn,_=S.rayo(o-d*.25,d)
            if hh is None or abs((hh-np.asarray(c))@d)>.12:hh=ult[0] if ult else o;nn=-d
            Q[i,j]=hh;N[i,j]=nn if np.dot(nn,-d)>0 else -np.asarray(nn);ult=(hh,)
    P=Q.copy()
    for _ in range(k):
        q=P.copy();q[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4;q[:,1:-1]=(q[:,:-2]+2*q[:,1:-1]+q[:,2:])/4;P=q
    dd=((P-Q)@-d);P=P+(-d)*np.maximum(-dd,0)[...,None]     # nunca por debajo de la tela
    N=u(N);return P+N*sale if k==0 else P-d*sale
def uvr(n,m,caja,f,k=0):
    """UV por esquina de una rejilla en un recorte (x0,y0,x1,y1) de 2048 con el origen arriba."""
    x0,y0,x1,y1=caja;s=np.repeat(np.linspace(0,1,n),m);t=np.tile(np.linspace(0,1,m),n);q=np.stack([(x0+(x1-x0)*s)/2048,1-(y1+(y0-y1)*t)/2048],1);return q[np.concatenate([np.array(a) for a in f])]
def bloque(w,h,g,r=.006,n=4):
    """Caja redondeada: w ancho (x), h alto (z), g fondo (y, sale hacia -y)."""
    import bmesh
    b=bmesh.new();bmesh.ops.create_cube(b,size=1);[setattr(a,'co',Vector((a.co.x*w,a.co.y*g,a.co.z*h))) for a in b.verts];bmesh.ops.bevel(b,geom=list(b.edges),offset=min(r,g*.45),segments=n,profile=.6,affect='EDGES');v=np.array([a.co[:] for a in b.verts]);b.verts.index_update();f=[tuple(x.index for x in q.verts) for q in b.faces];b.free();return v,f
def tubo(C,r,n=8,tapa=True):
    C=np.asarray(C,float);T=u(np.gradient(C,axis=0));N=np.zeros_like(C);a=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0]);N[0]=u(np.cross(T[0],a))
    for i in range(1,len(C)):N[i]=u(N[i-1]-T[i]*(N[i-1]@T[i]))
    B=np.cross(T,N);g=np.arange(n)*2*pi/n;R=np.broadcast_to(r,(len(C),));V=(C[:,None]+(N[:,None]*np.cos(g)[None,:,None]+B[:,None]*np.sin(g)[None,:,None])*R[:,None,None]).reshape(-1,3)
    f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(C)-1) for j in range(n)];return V,f+([tuple(range(n))[::-1],tuple((len(C)-1)*n+j for j in range(n))] if tapa else [])
def disco(c,d,R,alto,n=20):
    d=u(d);a=u(np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]));b=np.cross(d,a);g=np.arange(n)*2*pi/n;V=[];pf=[(1,0),(1,.6),(.88,1),(.70,1),(.62,.72),(0.02,.72)]
    for q,h in pf:V+=[np.asarray(c)+(a*np.cos(x)+b*np.sin(x))*R*q+d*alto*h for x in g]
    f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(pf)-1) for j in range(n)];return np.array(V),f+[tuple((len(pf)-1)*n+j for j in range(n))]
def corte(v,f,p,n,filtro=None):
    """Línea en que un plano corta la prenda: sirve para costuras."""
    import bmesh
    b=bmesh.new();b.from_mesh(nueva_malla(v,f));g=bmesh.ops.bisect_plane(b,geom=list(b.verts)+list(b.edges)+list(b.faces),plane_co=Vector(p),plane_no=Vector(n))['geom_cut'];from collections import defaultdict
    G_=defaultdict(list);C={};N={}
    for e in g:
        if isinstance(e,bmesh.types.BMEdge):
            a,c=e.verts
            if filtro and not(filtro(a.co) and filtro(c.co)):continue
            a_,c_=a.index if a.index>=0 else id(a),id(c);a_=id(a);G_[a_].append(c_);G_[c_].append(a_);C[a_]=a.co[:];C[c_]=c.co[:];N[a_]=a.normal[:];N[c_]=c.normal[:]
    b.normal_update();L=[];vis=set();ini=sorted(G_,key=lambda k:len(G_[k]))
    for s in ini:
        if s in vis:continue
        l=[s];vis.add(s)
        while True:
            q=[x for x in G_[l[-1]] if x not in vis]
            if not q:break
            l.append(q[0]);vis.add(q[0])
        if len(l)>8:L.append(np.array([C[k] for k in l]))
    b.free();return L
def costura(n,S,L,mat,paso_=.0032,doble=.0):
    """Pespunte: puntadas cortas, una a una, tumbadas sobre la tela."""
    V,F_=[],[]
    for l in L:
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))];m=int(d[-1]/paso_)
        if m<3:continue
        for i in range(m):
            t=np.array([i+.12,i+.5,i+.80])*paso_;c=np.stack([np.interp(t,d,l[:,k]) for k in range(3)],1);h,nn,_=S.cerca(c);g=np.where(((c-h)*nn).sum(1)<0,1,1)[:,None];c=h+nn*np.array([[.0002],[.0006],[.0002]])*g;v,f=tubo(c,.00034,4,False);k=sum(map(len,V));V.append(v);F_+=[tuple(x+k for x in a) for a in f]
    if V:pon(n,np.concatenate(V),F_,mat,ref='tela')
def importa(ruta):
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=ruta);return [o for o in bpy.data.objects if o not in a]
