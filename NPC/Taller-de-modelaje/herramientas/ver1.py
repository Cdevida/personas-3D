import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from escena import *;s=escena(560,1100,48);luces(s)
from anat import *
v=construye();print('ALTURA',v[cuerpo,2].max())
fs=[F[i] for i in np.where(G=='body')[0]];uv=VT[np.concatenate([FT[i] for i in np.where(G=='body')[0]])]
def mat(n,c=None,im=None,r=.5):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=r
    if c:b.inputs['Base Color'].default_value=(*c,1)
    if im:t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(im);m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(1,.35,.2);b.inputs['Subsurface Scale'].default_value=.008;print(t.image.size[:])
    return m
o=malla('c',v,fs,uv,mat('p',im=U+'skins/young_caucasian_female2/young_lightskinned_female_diffuse2.png'))
o.data.materials.append(mat('mono',(.05,.07,.1),r=.8))
W=pesos();w=np.array([W[f].mean(0) for f in fs]);c=np.array([v[f].mean(0) for f in fs])
tr=(w[:,[0,1,2,3,6,29,10,33]].sum(1)>.4)&(c[:,2]<v[juntas['neck'],2].mean()-.03) if 'neck' in juntas else w[:,[0,1,2,3,6,29]].sum(1)>.5
o.data.polygons.foreach_set('material_index',tr.astype(int))
o.modifiers.new('s','SUBSURF').render_levels=1
for k,q in(('ojos',U+'eyes/high-poly/high-poly.mhclo'),('pest',U+'eyelashes/eyelashes02/eyelashes02.mhclo')):
    p,f,t=complemento(q,v);im=U+('eyes/materials/blue_eye.png' if k=='ojos' else 'eyelashes/eyelashes02/eyelashes02.png');m=mat(k,im=im,r=.1)
    n=m.node_tree;tx=[x for x in n.nodes if x.type=='TEX_IMAGE'][0];n.links.new(tx.outputs[1],n.nodes['Principled BSDF'].inputs['Alpha']);malla(k,p,f,t,m)
sal=sys.argv[-1];H=v[cuerpo,2].max();e=v[np.concatenate(list(OJOS.values()))].mean(0)
if 'cuerpo' in sys.argv:
    for i,d in enumerate([(0,-1,0),(1,0,0),(0,1,0)]):foto(s,f'{sal}c{i}.png',(0,0,H/2),d,H*1.06,w=700,h=1100)
for i,d in enumerate([(0,-1,.02),(.6,-1,.05),(1,-.02,0)]):foto(s,f'{sal}f{i}.png',(0,e[1]+.06,e[2]-.015),d,.30,w=700,h=800)
print('JUNTAS',list(juntas))
