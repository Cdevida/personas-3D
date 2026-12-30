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
luces(s,ambiente=.36)
bpy.data.objects['contra'].data.energy=31
bpy.data.objects['clave'].data.energy=93
destello=bpy.data.lights.new('reflejo','AREA');destello.energy=4;destello.size=.16
luz=bpy.data.objects.new('reflejo',destello);s.collection.objects.link(luz)
luz.location=(.22,-1.14,ficha.altura+.09)
luz.rotation_euler=(Vector((0,-.14,ficha.altura-.11))-luz.location).to_track_quat('-Z','Y').to_euler()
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
if getattr(ficha,'militar',False) and nivel!='cuerpo':
    casco=bpy.data.objects.get('casco')
    assert casco
    casco.scale=(1,1,1)
    if getattr(ficha,'capitan',False) and ficha.oficio=='UIP':
        from mathutils import Quaternion
        o=bpy.data.objects['visera']
        o.rotation_quaternion=o.rotation_quaternion@Quaternion((1,0,0),math.radians(-96))
    for claves in bpy.data.shape_keys:
        if 'corr_casco' in claves.key_blocks:claves.key_blocks['corr_casco'].value=1
    bpy.context.view_layer.update()
elif nivel=='LOD0' and not prueba:
    from holgura import comprueba_contacto
    comprueba_contacto()
def punto(n):return arm.matrix_world@arm.pose.bones['Bip01 '+n].head
h=ficha.altura+.045
b=punto('Pelvis').z;z=punto('R UpperArm').z
print(b,z,punto('Head'),punto('R Hand'))
a,b0=ficha.centro
vistas=dict(frente=((0,0,h*.5),0,h*1.04,620,1480),espalda=((0,0,h*.5),180,h*1.04,620,1480),lado=((0,0,h*.5),90,h*1.04,620,1480),tres=((0,0,h*.5),38,h*1.04,620,1480),cara=(((543-a)/ficha.escala,-.055,h-.137+(b0-724)/ficha.escala),0,1448/ficha.escala,810,1080),pelo=((0,0,h-.121),153,.34,860,860),torso=((0,0,z-.151),0,.538,1080,900),cinto=((0,0,b+.013),-21,.428,1080,740),dorso=((0,0,z-.17),180,.59,1020,920),mano=(punto('R Hand')+Vector((0,0,-.045)),-79,.315,620,870),calle=((0,0,h*.658),-1,h*.748,800,1200))
if getattr(ficha,'militar',False):
    vistas.update(posterior=((0,0,h*.50),218,h*1.04,620,1480),casco=((0,-.053,h-.115),0,.41,910,910),rodillas=((0,0,b*.43),33,.94,810,1140))
if ficha.oficio=='UIP' and nivel!='cuerpo':
    for k in ('frente','espalda','lado','tres','posterior'):
        C,a0,H,an,al=vistas[k]
        vistas[k]=((0,0,.965),a0,2.08,886,al)
    vistas['casco']=((0,-.053,h-.085),0,.477,910,910)
if nivel=='cuerpo':vistas['pelo']=((0,-.045,h-.15),180,.32,860,860)
d=SAL+'servicio/';os.makedirs(d,exist_ok=True)
for nombre,(centro,g,alto,w,hh) in vistas.items():
    if nombre not in args and 'todo' not in args:continue
    if ficha.oficio=='UIP' and nivel!='cuerpo' and getattr(ficha,'escudo',False):
        tablero=bpy.data.objects.get('escudo')
        if tablero:
            for pieza in [tablero,*tablero.children_recursive]:pieza.hide_render=nombre in ('torso','dorso','mano','rodillas')
    if nombre=='cara' and getattr(ficha,'suap',False):
        import numpy as np
        oz=float(np.load(SAL+'anatomia.npz')['oz'])+.020
        centro=((543-a)/ficha.escala,-.04,oz+(b0-724)/ficha.escala)
        w,hh=1086,1448
        cam=bpy.data.objects.new('frontal',bpy.data.cameras.new('frontal'))
        s.collection.objects.link(cam)
        anterior=s.camera
        s.camera=cam
        cam.data.type='ORTHO'
        cam.data.ortho_scale=alto
        foto(s,d+nivel+'-cara.png',centro,(0,-1,0),alto,95,w,hh)
        s.camera=anterior
        continue
    if prueba:w,hh=round(w*500/max(w,hh)),round(hh*500/max(w,hh))
    if nombre=='calle':
        from calle import calle
        calle(s,arm)
        if not s.camera:
            cam=bpy.data.objects.new('calle',bpy.data.cameras.new('calle'));s.collection.objects.link(cam);s.camera=cam
        dof=s.camera.data.dof;dof.use_dof=True;dof.focus_distance=alto*95/24-.105;dof.aperture_fstop=4.2
        bpy.data.objects['clave'].data.energy=136
    ang=math.radians(g)
    foto(s,d+nivel+'-'+nombre+'.png',centro,(math.sin(ang),-math.cos(ang),.015),alto,155 if alto>1.5 else 95,w,hh)
