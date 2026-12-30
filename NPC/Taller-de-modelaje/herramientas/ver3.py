import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from escena import *;s=escena(900,700,48);luces(s)
from esq import *
v=construye();print('ALTURA',v[cuerpo,2].max())
S=sys.argv[-1]
for k in('shoes04','shoes03'):
    p,f,t=complemento(U+f'clothes/{k}/{k}.mhclo',v);print(k,len(p),len(f),p.min(0),p.max(0))
    m=bpy.data.materials.new(k);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.45
    t1=n.nodes.new('ShaderNodeTexImage');t1.image=bpy.data.images.load(U+f'clothes/{k}/{k}_diffuse.png');n.links.new(t1.outputs[0],b.inputs['Base Color']);n.links.new(t1.outputs[1],b.inputs['Alpha'])
    o=malla(k,p,f,t,m);o.modifiers.new('s','SUBSURF').render_levels=1
    foto(s,f'{S}{k}.png',(0.1,-.05,.08),(.9,-1,.5),.34)
    foto(s,f'{S}{k}b.png',(0.1,-.05,.08),(1,.1,.1),.34)
    bpy.data.objects.remove(o)
