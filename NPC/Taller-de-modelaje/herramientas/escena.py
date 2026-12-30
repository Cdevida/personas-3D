import bpy,math,os
from mathutils import Vector
def escena(w=800,h=1000,m=64,hdr='city.exr',fuerza=.55):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU';s.cycles.samples=m;s.cycles.use_denoising=True;s.cycles.transparent_max_bounces=96;s.cycles.denoiser='OPTIX'
    s.render.resolution_x=w;s.render.resolution_y=h;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='PNG'
    return s
def luces(s,fondo=(.47,.48,.51),ambiente=.36):
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree;b=n.nodes['Background'];b.inputs[0].default_value=(*fondo,1);b.inputs[1].default_value=ambiente
    for nom,pos,obj,e,t,c in(('clave',(-2.3,-2.0,2.6),(0,0,1.3),118,.9,(1,.95,.89)),('relleno',(2.4,-2.2,1.6),(0,0,1.2),24,1.8,(.88,.93,1)),('contra',(1.4,2.4,2.6),(0,0,1.3),110,.9,(1,.97,.93)),('suelo',(-1.8,1.9,1.),(0,0,.8),35,1.2,(.9,.95,1))):
        l=bpy.data.lights.new(nom,'AREA');l.energy=e;l.size=t;l.color=c;o=bpy.data.objects.new(nom,l);o.location=pos;o.rotation_euler=(Vector(obj)-Vector(pos)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o)
def foto(s,ruta,centro,direc,alto,lente=85,w=None,h=None):
    c=s.camera
    if c is None:c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));s.collection.objects.link(c);s.camera=c
    if w:s.render.resolution_x=w;s.render.resolution_y=h
    c.data.sensor_fit='VERTICAL';c.data.sensor_height=24;c.data.lens=lente;c.data.clip_start=.01
    d=alto*lente/24;c.location=Vector(centro)+Vector(direc).normalized()*d;c.rotation_euler=(Vector(centro)-c.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=ruta;bpy.ops.render.render(write_still=True)
