import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ropa import *;from escena import *;import pickle
s=escena(700,1100,40);luces(s);v,p,y,Q,q,x,dz=persona()
def mat(n,c,r=.6):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=r;b.inputs['Base Color'].default_value=(*c,1);return m
o=malla('c',np.load(SAL+'maniqui.npy'),[a for a in fs if W[list(a)][:,[8,9,31,32]].sum()<.5],None,mat('p',(.62,.42,.33)))
for k,c in(('polo',(.10,.14,.24)),('pantalon',(.16,.17,.2))):z=np.load(SAL+k+'.npz');malla(k,z['v'],pickle.load(open(SAL+k+'.pkl','rb')),None,mat(k,c,.85))
for n_,v_,f_,l_ in bota(x,q):malla(n_,v_,f_,None,mat(n_,(.015,.015,.016),.45))
S=sys.argv[-1]
for i,d in enumerate([(0,-1,0),(.7,-1,.1),(1,0,0),(0,1,0)]):foto(s,f'{S}{i}.png',(0,0,.80),d,1.72)
