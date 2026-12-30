"""Dejar margen para todo el recogido sin cambiar la geometría del estudio."""
import sys,bpy,numpy as np
from mathutils import Vector
sys.path.append('herramientas')
import gpu_blender
from pathlib import Path
d=Path(bpy.data.filepath).parent
oz=float(np.load(d/'anatomia.npz')['oz'])
s=bpy.context.scene
print(gpu_blender.activa())
cam=s.camera
for nombre,centro,vector,alto,an,al in [
    ('frente',(-.00332,-.04,oz-200/4210+.016),(0,-1,0),1448/4210,1086,1448),
    ('perfil',(0,-.013,oz-.013),(1,0,0),.357,887,887),
    ('oblicua',(-.012,-.048,oz-.014),(.588,-.809,0),.355,887,887),
    ('arriba',(0,-.009,oz+.007),(0,-.407,.914),.364,724,724)]:
    v=Vector(vector).normalized()
    cam.location=Vector(centro)+v*3
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale=alto
    s.render.resolution_x=an
    s.render.resolution_y=al
    s.render.filepath=str(d/(nombre+'.png'))
    bpy.ops.render.render(write_still=True)
