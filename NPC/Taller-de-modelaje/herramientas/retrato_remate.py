"""Fotografía del GLB reabierto, usando la pista de reposo."""
import os,sys,glob
sys.path.insert(0,os.path.dirname(__file__))
sys.path.append('herramientas')
import gpu_blender
from fichero import ficha,carpeta,SAL
from escena import *
args=sys.argv[sys.argv.index('--persona')+2:]
prueba='prueba' in args
nivel=next((x for x in args if x in ('LOD1','LOD2','cine','cuerpo')),'LOD0')
s=escena(375,500,12 if prueba else 32)
print(gpu_blender.activa())
# Estudio con el mismo operador de color y los dos soles del visor.
s.view_settings.view_transform='Khronos PBR Neutral'
s.view_settings.look='None'
luces(s,fondo=(.85,.85,.85),ambiente=.73)
for ob in list(bpy.data.objects):
    if ob.type=='LIGHT':bpy.data.objects.remove(ob,do_unlink=True)
for nombre,pos,color,intensidad in [('principal',(-2,-3,3.2),(1,.905,.791),2.1),('contra',(1.8,3,2.6),(.624,.745,1),.9)]:
    lampara=bpy.data.lights.new(nombre,'SUN');lampara.energy=intensidad;lampara.color=color;lampara.angle=.18
    ob=bpy.data.objects.new(nombre,lampara);s.collection.objects.link(ob)
    ob.rotation_euler=Vector(pos).to_track_quat('Z','Y').to_euler()
relleno=bpy.data.lights.new('ventana','AREA');relleno.energy=8.5;relleno.size=1.3
ob=bpy.data.objects.new('ventana',relleno);s.collection.objects.link(ob);ob.location=(0,-1.05,1.05);ob.rotation_euler=Vector((0,-1.1,-.49)).to_track_quat('Z','Y').to_euler()
s.render.fps=60
bpy.ops.import_scene.gltf(filepath=glob.glob(carpeta+'/modelo/*_'+nivel+'.glb')[0])
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
for ob in list(bpy.data.objects)+list(bpy.data.shape_keys):
    ad=ob.animation_data
    if not ad:continue
    ad.action=None
    for t in ad.nla_tracks:
        t.mute=t.name!='reposo'
        if not t.mute:ini=t.strips[0].frame_start
s.frame_set(round(ini))
for n in ('casco','visera','escudo'):
    o=bpy.data.objects.get(n)
    if o:
        for i in [o,*o.children_recursive]:i.hide_render=True
for c in bpy.data.shape_keys:
    if 'corr_casco' in c.key_blocks:c.key_blocks['corr_casco'].value=0
bpy.context.view_layer.update()
p=arm.matrix_world@arm.pose.bones['Bip01 Head'].head
foto(s,os.path.abspath('Registro/remate-fila/'+os.path.basename(carpeta)+'-'+sys.argv[-1]+'.png'),p,(0,-1,0),.38,70,800,800)
