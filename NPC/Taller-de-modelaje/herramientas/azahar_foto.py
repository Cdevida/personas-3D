"""Fotografía del LOD0 de disco en reposo, con la misma cámara al quitar la prenda."""
import sys,os,glob,math
sys.path.insert(0,os.path.dirname(__file__))
sys.path.append('herramientas')
import gpu_blender
from fichero import ficha,carpeta,SAL
from escena import escena,luces,foto,bpy
s=escena(m=22)
print(gpu_blender.activa())
luces(s,ambiente=.43)
s.render.fps=60
bpy.ops.import_scene.gltf(filepath=glob.glob(carpeta+'/modelo/*_LOD0.glb')[0])
for o in list(bpy.data.objects)+list(bpy.data.shape_keys):
    if not o.animation_data:continue
    o.animation_data.action=None
    for pista in o.animation_data.nla_tracks:
        pista.mute=pista.name!='reposo'
        if not pista.mute:ini=pista.strips[0].frame_start
s.frame_set(round(ini))
ella=ficha.sexo=='M'
h=ficha.altura+(.053 if ella else .058)
def toma(n,g=0,c=None,alto=h*1.04,w=740,al=1750):
    a=math.radians(g)
    foto(s,SAL+'calle-'+n+'.png',c or (0,0,h*.5),(math.sin(a),-math.cos(a),0),alto,190,w,al)
for n,g in [('frente',0),('espalda',180),('lado',90),('tres',38)]:toma(n,g)
toma('cara',0,(0,-.045,(h-.149 if ella else h-.145)),.348 if ella else .345,960,1280)
toma('torso',0,(0,0,h-.58),.68,1050,1050)
toma('dorso',180,(0,0,h-.58),.68,1050,1050)
if getattr(ficha,'rinonera',not ella):
    for o in list(bpy.data.objects):
        if o.type!='MESH' or not any(m and m.name.split('.')[0] in ('nylon',) for m in o.data.materials):continue
        if any(m and m.name.split('.')[0] in ('punto',) for m in o.data.materials):continue
        print('Retirada',o.name,o.type)
        o.hide_render=True
    bpy.context.view_layer.update()
    toma('sin-frente')
    toma('sin-espalda',180)
