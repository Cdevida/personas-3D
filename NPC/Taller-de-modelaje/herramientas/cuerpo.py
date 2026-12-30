"""Persona en postura A y en reposo natural, con todo lo que comparten la ropa y la exportación."""
from esq import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
fs=[F[i] for i in np.where(G=='body')[0]];FC=np.array(fs)
UVc=VT[np.concatenate([FT[i] for i in np.where(G=='body')[0]])]
def persona():
    v=construye();p,y=articulaciones(v)
    if getattr(ficha,"percha",None):
        from encaje import extremidades
        extremidades(v,p)
        if hasattr(ficha,"torax"):
            from encaje import torax
            torax(v,p,ficha)
        if getattr(ficha,"maduro",0):
            from nispero import madurez
            madurez(v,p,ficha.maduro)
        if getattr(ficha,"madura",0):
            from madurez_mujer import madura
            madura(v,p,ficha.madura)
    if getattr(ficha,"segunda",False):
        from facciones_nispero import forma
        forma(v,v[OJOS["l"],2].mean(),ficha)
    Q=relajada(p);q=posar(p,Q);x=deforma(v,W,p,Q,q)
    dz=x[cuerpo,2].min()
    x[:,2]-=dz;q[:,2]-=dz
    return v,p,y,Q,q,x,dz
def intermedia(v,p,t,dz):
    Q=relajada(p,t);q=posar(p,Q);x=deforma(v,W,p,Q,q);x[:,2]-=dz*t;return x
def tris(f):f=np.asarray(f);return f[:,[0,1,2,0,2,3]].reshape(-1,3) if f.shape[1]==4 else f
class Sup:
    """Superficie de consulta: punto más cercano, normal hacia fuera y distancia con signo."""
    def __init__(s,v,f):s.v=np.asarray(v);s.f=[list(map(int,a)) for a in f];s.b=BVHTree.FromPolygons([Vector(a) for a in s.v],s.f)
    def cerca(s,q):
        h=np.empty_like(q);n=np.empty_like(q);k=np.empty(len(q),int)
        for i,a in enumerate(q):r=s.b.find_nearest(Vector(a));h[i],n[i],k[i]=r[0],r[1],r[2]
        return h,n,k
    def dist(s,q):h,n,_=s.cerca(q);w=q-h;L=np.linalg.norm(w,axis=1);return np.where((w*n).sum(1)<0,-L,L),h,n
    def rayo(s,o,d):
        r=s.b.ray_cast(Vector(o),Vector(d));return (np.array(r[0]),np.array(r[1]),r[2]) if r[0] else (None,None,None)
def vecinos(f,n):
    f=np.asarray(f);k=f.shape[1];e=np.concatenate([f[:,[i,(i+1)%k]] for i in range(k)]);e=np.unique(np.sort(e,1),axis=0);return e
def alisa(v,e,k=1,w=.5,fijo=None):
    n=len(v);c=np.bincount(e.ravel(),minlength=n)[:,None].astype(float);solo=c[:,0]==0;c[c==0]=1
    for _ in range(k):
        s=np.zeros_like(v);np.add.at(s,e[:,0],v[e[:,1]]);np.add.at(s,e[:,1],v[e[:,0]]);d=(s/c-v)*w
        d[solo]=0
        if fijo is not None:d[fijo]=0
        v=v+d
    return v
def normales(v,f):
    t=tris(f);n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);s=np.zeros_like(v)
    for i in range(3):np.add.at(s,t[:,i],n)
    return u(s)
def recorta(f):
    """Reindexa una selección de caras."""
    i,j=np.unique(np.asarray(f),return_inverse=True);return i,j.reshape(np.asarray(f).shape)
def nueva_malla(v,f):
    m=bpy.data.meshes.new('x');m.from_pydata(np.asarray(v).tolist(),[],[list(map(int,a)) for a in f]);m.update();return m
def subdivide(v,f,k,catmull=True):
    m=nueva_malla(v,f);o=bpy.data.objects.new('x',m);bpy.context.scene.collection.objects.link(o)
    d=o.modifiers.new('s','SUBSURF');d.levels=k;d.subdivision_type='CATMULL_CLARK' if catmull else 'SIMPLE';d.boundary_smooth='PRESERVE_CORNERS'
    r=evalua(o);bpy.data.objects.remove(o);return r
def evalua(o):
    g=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(g);m=e.to_mesh();v=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',v);f=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return v.reshape(-1,3),f
def corta(v,f,punto,normal):
    """Quita lo que queda del lado de la normal; corte recto."""
    import bmesh
    b=bmesh.new();b.from_mesh(nueva_malla(v,f));bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=Vector(punto),plane_no=Vector(normal),clear_outer=True);m=bpy.data.meshes.new('y');b.to_mesh(m);b.free()
    q=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',q);return q.reshape(-1,3),[tuple(p.vertices) for p in m.polygons]
def bordes(f):
    from collections import Counter
    c=Counter();[c.update([tuple(sorted((a[i],a[(i+1)%len(a)])))]) for a in f for i in range(len(a))];return np.array([k for k,n in c.items() if n==1])
