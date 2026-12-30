"""Comparación bajo una sola luz. Se invoca sin ficha para obtener la muestra original."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
sys.path.append('herramientas')
from cuerpo import *
from escena import escena,luces
import gpu_blender
from pathlib import Path
raiz=Path(__file__).resolve().parents[1]
s=escena(2160,940,48)
print('GPU',gpu_blender.activa())
luces(s,ambiente=.32)
personas=sys.argv[sys.argv.index('--')+1:]
v,p,y,Q,q,x,dz=persona()
gris=bpy.data.materials.new('arcilla')
gris.use_nodes=True
gris.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.33,.33,.33,1)
for k,n in enumerate(personas+[None]):
    a=np.load(raiz/'Personajes'/n/'datos/anatomia.npz')['x'] if n else x
    oz=a[OJOS['l'],2].mean()
    mov=np.array([.252*(k-1),0,1.58-oz])
    sel=a[FC,2].min(1)>oz-.20
    o=malla('cabeza',a+mov,FC[sel],mat=gris)
    o.modifiers.new('suave','SUBSURF').render_levels=2
    b,f,t=complemento(U+'eyes/high-poly/high-poly.mhclo',a)
    malla('ojos',b+mov,f,t,gris)
c=bpy.data.objects.new('cámara',bpy.data.cameras.new('cámara'));s.collection.objects.link(c);s.camera=c
c.data.type='ORTHO';c.data.ortho_scale=.756
c.location=(0,-3,1.56);c.rotation_euler=(np.pi/2,0,0)
s.render.filepath=str(raiz/'Personajes'/'comparacion-gris.png')
bpy.ops.render.render(write_still=True)
