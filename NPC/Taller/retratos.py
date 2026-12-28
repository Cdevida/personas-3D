"""Retratos de los GLB tal y como se entregan. Ejes de Blender."""
import bpy,sys,math,os
from pathlib import Path
from mathutils import Vector
import numpy as np
carpeta,tamano,*archivos=sys.argv[sys.argv.index('--')+1:]
carpeta=Path(carpeta).resolve()
carpeta.mkdir(exist_ok=True,parents=True)
tamano=int(tamano)
for archivo in archivos:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(Path(archivo).resolve()),import_shading='NORMALS')
    escena=bpy.context.scene
    escena.render.engine='CYCLES'
    escena.view_settings.exposure=-.44
    escena.cycles.device='CPU'
    escena.cycles.samples=6 if tamano<400 else 12
    escena.cycles.max_bounces=3
    escena.cycles.use_denoising=True
    escena.view_settings.view_transform='AgX'
    escena.view_settings.look='AgX - Medium High Contrast'
    mundo=bpy.data.worlds.new('Cielo')
    escena.world=mundo
    mundo.use_nodes=True
    fondo=mundo.node_tree.nodes['Background']
    fondo.inputs[0].default_value=(.51,.63,.82,1)
    fondo.inputs[1].default_value=.56
    cam=bpy.data.objects.new('Retrato',bpy.data.cameras.new('Retrato'))
    escena.collection.objects.link(cam)
    escena.camera=cam
    cam.data.lens=92
    for o in bpy.data.objects:
        o.animation_data_clear()
        if o.type=='ARMATURE':o.data.pose_position='REST'
    malla=next(o for o in bpy.data.objects if o.type=='MESH' and ('LOD2' in archivo or o.data.shape_keys is not None))
    claves=malla.data.shape_keys
    if claves is not None:claves.animation_data_clear()
    def puntos(c):
        a=np.zeros(len(c.data)*3,'f')
        c.data.foreach_get('co',a)
        return a.reshape(-1,3)
    if claves is not None:
        p=puntos(claves.key_blocks[0])
        dif=np.linalg.norm(puntos(claves.key_blocks['parpadeo'])-p,axis=1)
        ojos=malla.matrix_world@Vector(p[dif>dif.max()*.65].mean(0))
    else:
        import json
        nombre=Path(archivo).stem.split('_LOD')[0]
        filas=json.loads((Path(__file__).parent/'Salida'/nombre/'pestanas.json').read_text())
        x,y,z=np.array(filas)[:,12,0].mean(0)
        ojos=Vector((x,-z,y))
    centro=Vector((0,ojos.y+.065,ojos.z-.014))
    for nombre,pos,potencia,color,radio in [
      ('Sol',(-.75,-.82,.64),35,(1,.79,.60),.77),
      ('Ventana',(.52,-.96,.14),15,(.84,.91,1),.68),
      ('Contraluz',(.36,.58,.68),43,(1,.80,.62),.65)]:
        luz=bpy.data.lights.new(nombre,'AREA')
        luz.energy=potencia
        luz.color=color
        luz.size=radio
        o=bpy.data.objects.new(nombre,luz)
        escena.collection.objects.link(o)
        o.location=centro+Vector(pos)
        o.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    if carpeta.name.startswith('Calle'):
        # Sol de tarde rasante por la derecha y rebote cálido de la fachada.
        sol=bpy.data.objects['Sol']
        sol.location=centro+Vector((.93,-.62,.31))
        sol.rotation_euler=(centro-sol.location).to_track_quat('-Z','Y').to_euler()
        sol.data.color=(1,.61,.29)
        sol.data.size=.24
        sol.data.energy=57
        bpy.data.lights['Ventana'].energy=5
        bpy.data.lights['Contraluz'].energy=12
        fondo.inputs[0].default_value=(.82,.64,.50,1)
        fondo.inputs[1].default_value=.49
    escena.render.resolution_x=tamano
    escena.render.resolution_y=int(tamano*1.16)
    if carpeta.name.startswith('Cuerpo'):
        centro=Vector((0,0,.91))
        cam.location=Vector((.95,-5.20,1.18))
        cam.rotation_euler=(centro-cam.location).to_track_quat('-Z','Y').to_euler()
        escena.render.resolution_y=tamano*2
        escena.render.filepath=str(carpeta/(Path(archivo).stem+'.png'))
        bpy.ops.render.render(write_still=True)
        continue
    if carpeta.name=='Diagnostico':
        # El cuerpo del original comparte material con los dientes y la lengua.
        piel=next(m for m in bpy.data.materials if m.name.endswith('_head'))
        cuerpo=next(m for m in bpy.data.materials if m.name.endswith('_body'))
        def cambia(material,socket,valor):
            nodos=material.node_tree
            entrada=next(n for n in nodos.nodes if n.type=='BSDF_PRINCIPLED').inputs[socket]
            for enlace in list(entrada.links):nodos.links.remove(enlace)
            if valor is not None:entrada.default_value=valor
        objetivo=Vector((0,ojos.y-.021,ojos.z-.080))
        cam.location=objetivo+Vector((.058,-.268,.012))
        cam.rotation_euler=(objetivo-cam.location).to_track_quat('-Z','Y').to_euler()
        escena.render.resolution_y=tamano//2
        for nombre in ('original','dientes_rojos','mate','sin_relieve'):
            if nombre=='dientes_rojos':cambia(cuerpo,'Base Color',(1.,0.,0.,1.))
            if nombre=='mate':cambia(piel,'Roughness',.92)
            if nombre=='sin_relieve':cambia(piel,'Normal',None)
            escena.render.filepath=str(carpeta/(nombre+'.png'))
            bpy.ops.render.render(write_still=True)
        continue
    for vista,grados in [('frente',0),('tres',38),('perfil',90),('nuca',180),('parpadeo',0),('sonrisa',0),('abrir',0)]:
        if carpeta.name.startswith('Calle') and vista not in ('frente','tres'):continue
        if 'VISTAS' in os.environ and vista not in os.environ['VISTAS'].split(','):continue
        if 'SOLO_PERFIL' in os.environ and vista!='perfil':continue
        if 'Anteriores' in archivo and vista!='frente':continue
        if carpeta.name=='Mezclas' and vista not in ('frente','tres','parpadeo','sonrisa','abrir'):continue
        if carpeta.name=='Distancia' and vista not in ('frente','tres','nuca','parpadeo','abrir'):continue
        if claves is None and vista in ('abrir','parpadeo','sonrisa'):continue
        if claves is not None:
            mezcla={vista:1.}
            if carpeta.name=='Mezclas':
                mezcla={'frente':dict(mira_izq=.65,entornar=.26),'tres':dict(abrir=.37,labios_o=.58),
                        'parpadeo':dict(parpadeo=1.,sonrisa=.55),'sonrisa':dict(sonrisa=.75,abrir=.25),
                        'abrir':dict(abrir=.47,labio_alto=.3,labio_bajo=.25)}[vista]
            for c in claves.key_blocks[1:]:c.value=mezcla.get(c.name,0.)
        angulo=math.radians(grados)
        cam.data.shift_x=.063 if vista=='perfil' and 'Lucia' in archivo else .028 if vista=='perfil' else 0.
        cam.location=centro+Vector((math.sin(angulo),-math.cos(angulo),0))*.946
        cam.location.z=ojos.z
        cam.rotation_euler=(centro-cam.location).to_track_quat('-Z','Y').to_euler()
        escena.render.filepath=str(carpeta/(Path(archivo).stem+'_'+vista+'.png'))
        bpy.ops.render.render(write_still=True)

# En el entorno sin audio PulseAudio bloquea el cierre de Blender.
# Solo para estos lotes, tras terminar de escribir todos los archivos.
if bpy.app.background:
    import os
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)
