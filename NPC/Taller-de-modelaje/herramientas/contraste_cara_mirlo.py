"""Contraste independiente de los dos controles estáticos."""
import bpy,sys,numpy as np
from pathlib import Path
sys.path.extend([str(Path('herramientas').resolve()),str(Path('herramientas').resolve())])
import gpu_blender
from escena import escena,luces,foto
d=Path('Personajes')/sys.argv[-1]/'datos'
oz=float(np.load(d/'anatomia.npz')['oz'])
for gesto in ('cara','risa'):
    s=escena(960,960,12)
    print(gpu_blender.activa())
    luces(s)
    bpy.ops.import_scene.gltf(filepath=str(d/'retoque'/('nuevo-'+gesto+'.glb')))
    foto(s,str(d/'retoque'/('blender-'+gesto+'.png')),(0,-.045,oz-.019),(.38,-1,.017),.345 if oz>1.6 else .415)
