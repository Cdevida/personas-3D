"""Inspección de la copia final importada en Blender."""
import sys,math,glob
sys.path.insert(0,'herramientas')
sys.path.append('herramientas')
import gpu_blender
from escena import escena,luces,foto,bpy
n=sys.argv[-1]
s=escena(m=12)
print(gpu_blender.activa())
luces(s,ambiente=.43)
s.render.fps=60
bpy.ops.import_scene.gltf(filepath=glob.glob('Personajes/'+n+'/modelo/*_LOD0.glb')[0])
for o in list(bpy.data.objects)+list(bpy.data.shape_keys):
    if not o.animation_data:continue
    o.animation_data.action=None
    for pista in o.animation_data.nla_tracks:
        pista.mute=pista.name!='reposo'
        if not pista.mute:ini=pista.strips[0].frame_start
s.frame_set(round(ini))
for a in (0,36):
    t=math.radians(a)
    foto(s,'Registro/piel-ab/'+n+'/blender-%d.png'%a,(0,-.055,1.65 if n=='Araceli' else 1.595),(math.sin(t),-math.cos(t),0),.39,175,1050,1280)
