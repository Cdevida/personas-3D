"""Reabrir el LOD0 de Registro y el definitivo a dos metros del eje corporal."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
sys.path.append('herramientas')
import gpu_blender
from escena import escena,luces,foto,bpy
from fichero import carpeta,ficha
from pathlib import Path
from mathutils import Quaternion
nombre=Path(carpeta).name
base=Path('Registro/antes-de-aligerar') if 'antes' in sys.argv else Path(carpeta)/'modelo'
s=escena(920,1210,16)
print(gpu_blender.activa())
luces(s,ambiente=.36)
bpy.ops.import_scene.gltf(filepath=str((base/f'UIP_{nombre}_LOD0.glb').resolve()))
for ob in list(bpy.data.objects)+list(bpy.data.shape_keys):
    a=ob.animation_data
    if not a:continue
    a.action=None
    for t in a.nla_tracks:
        t.mute=t.name!='reposo'
        if not t.mute:inicio=t.strips[0].frame_start
s.frame_set(round(inicio))
if 'escudo' in bpy.data.objects:
    o=bpy.data.objects['escudo']
    for p in [o,*o.children_recursive]:p.hide_render=True
v=bpy.data.objects['visera']
v.rotation_quaternion=v.rotation_quaternion@Quaternion((1,0,0),-1.67552)
for vista,signo in [('pecho',-1),('espalda',1)]:
    archivo=Path(os.environ['TMPDIR'])/(nombre+'-'+sys.argv[-1]+'-'+vista+'.png')
    foto(s,str(archivo),(0,0,1.411),(0,signo,0),.96,50,960,1280)
