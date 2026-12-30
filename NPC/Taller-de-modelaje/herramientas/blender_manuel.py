"""Reabrir las dos exportaciones de estudio con Blender en la RTX."""
import sys
sys.path.insert(0,'herramientas')
sys.path.append('herramientas')
import gpu_blender,numpy as np
from escena import escena,luces,foto,bpy
d='Personajes/Manuel/datos/'
oz=float(np.load(d+'anatomia.npz')['oz'])
for gesto in ('cara','risa'):
    s=escena(m=24)
    print(gpu_blender.activa())
    luces(s,ambiente=.42)
    bpy.ops.import_scene.gltf(filepath=d+'control-'+gesto+'.glb')
    foto(s,d+'blender-'+gesto+'.png',(0,-.055,oz-.013),(0,-1,0),.357,160,960,1060)
    if gesto=='cara':
        foto(s,d+'blender-rodete.png',(0,.015,oz),(.68,1,.15),.364,160,960,960)
