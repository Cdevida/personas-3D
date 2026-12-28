"""Pelo de verdad: cada hebra nace del cuero cabelludo y cae pegada a la cabeza."""
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def bell(t):return np.exp(-t*t)
def paso(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def norma(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def siembra(p,t,U,N,peso,n,r):
    """Reparte raíces por superficie según el peso de cada vértice."""
    T=np.array([[a[0],a[i],a[i+1]] for a in t for i in range(1,len(a)-1)]);w=peso[T].mean(1);T=T[w>.02];w=w[w>.02]
    A=np.linalg.norm(np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]),axis=1)*w;q=r.choice(len(T),n,p=A/A.sum())
    b=r.random((n,2));b=np.where(b.sum(1,keepdims=True)>1,1-b,b);b=np.c_[1-b.sum(1),b]
    return (p[T[q]]*b[...,None]).sum(1),norma((N[T[q]]*b[...,None]).sum(1))
class Choque:
    def __init__(s,p,t):s.b=BVHTree.FromPolygons(p.tolist(),t)
    def cerca(s,q):
        n=len(q);h=np.empty((n,3));N=np.empty((n,3))
        for i in range(n):a=s.b.find_nearest(q[i]);h[i]=a[0];N[i]=a[1]
        return h,N
def peina(ch,R,N,campo,pasos,largo,hueco,masa,r):
    """Hebras guía. campo(p,s,raiz) da el rumbo deseado; hueco(s) la capa sobre la piel."""
    n=len(R);P=np.empty((n,pasos,3));P[0:,0]=R-N*.0008;d=None
    paso_=largo[:,None]/(pasos-1)
    for k in range(1,pasos):
        s=k/(pasos-1);obj,ag=campo(P[:,k-1],s,R,N)
        d=norma(obj) if d is None else norma(d*(1-ag)+obj*ag)
        q=P[:,k-1]+d*paso_
        h,nn=ch.cerca(q);dist=((q-h)*nn).sum(1);lejos=np.linalg.norm(q-h,axis=1);dist=np.where(dist<0,-lejos,lejos)
        falta=np.maximum(0,hueco(s,k*paso_[:,0])-dist);q=q+nn*falta[:,None]
        d=norma(q-P[:,k-1]);P[:,k]=P[:,k-1]+d*paso_
    return P
def hijas(G,R,RG,n_mech,ancho,junta,r,fris=.0,vuelta=0.):
    """Cada raíz sigue a su guía; hacia la punta se junta en mechones."""
    from mathutils.kdtree import KDTree
    k=KDTree(len(RG));[k.insert(p,i) for i,p in enumerate(RG)];k.balance()
    q=np.array([[b[1] for b in k.find_n(p,3)] for p in R]);D3=np.array([[b[2] for b in k.find_n(p,3)] for p in R])
    w=1/(D3+.0015);w/=w.sum(1,keepdims=True);s=np.linspace(0,1,G.shape[1])
    L=(G[q]*w[:,:,None,None]).sum(1);suelta=L-L[:,:1]+R[:,None]
    una=G[q[:,0]]-G[q[:,0],:1]+R[:,None]
    P=suelta*.45+una*.55
    # Mechón: la hebra se acerca a su guía sin llegar a fundirse con ella.
    of=(R-RG[q[:,0]])[:,None];c=(junta*paso(.05,.75,s))[None,:,None]
    P=P-of*c
    f1=r.uniform(0,6.28,(len(R),1,3));f2=r.uniform(5,14,(len(R),1,1))
    amp=(ancho*paso(0,.5,s)*(1-.45*s))[None,:,None]
    P=P+r.normal(0,1,(len(R),1,3))*amp+np.sin(f2*s[None,:,None]+f1)*fris*s[None,:,None]
    return P
