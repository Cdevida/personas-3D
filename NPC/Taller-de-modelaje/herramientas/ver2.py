import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from escena import *;s=escena(700,1100,48);luces(s)
from esq import *
v=construye();p,y=articulaciones(v);Q=relajada(p);q=posar(p,Q);x=deforma(v,W,p,Q,q)
print('ALTURA',v[cuerpo,2].max(),'suelo',x[cuerpo,2].min());print('hombros',np.linalg.norm(q[11]-q[34]),'cadera',np.linalg.norm(q[6]-q[29]))
A0=marcos(P0);A=marcos(q)
for n,M in(('referencia',A0),('nueva',A)):print(n,'giro antebrazo-mano',[round(float(np.degrees(np.arctan2(np.cross(M[12+k][:,1],M[13+k][:,1])@M[12+k][:,0],M[12+k][:,1]@M[13+k][:,1])))) for k in(0,23)])
fs=[F[i] for i in np.where(G=='body')[0]];uv=VT[np.concatenate([FT[i] for i in np.where(G=='body')[0]])]
def mat(n,c,r=.6):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=r;b.inputs['Base Color'].default_value=(*c,1);return m
o=malla('c',x,fs,uv,mat('p',(.62,.42,.33)));o.data.materials.append(mat('mono',(.05,.07,.1),.8))
w=np.array([W[f].mean(0) for f in fs]);c=np.array([v[f].mean(0) for f in fs]);tr=(w[:,[0,1,2,3,6,29,10,33]].sum(1)>.4)&(c[:,2]<p[4,2]-.03)
o.data.polygons.foreach_set('material_index',tr.astype(int));o.modifiers.new('s','SUBSURF').render_levels=1
S=sys.argv[-1]
for i,d in enumerate([(0,-1,0),(.7,-1,.1),(1,0,0),(0,1,0)]):foto(s,f'{S}p{i}.png',(0,0,.87),d,1.85)
