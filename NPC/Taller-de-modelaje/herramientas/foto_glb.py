"""Fotos de un GLB importado tal cual: blender -b -P foto_glb.py -- modelo.glb prefijo acción:fotograma[:expresión=valor,…] vista…"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy;from escena import *
f,pre,est,*vs=sys.argv[sys.argv.index('--')+1:];s=escena(700,1100,40);luces(s);bpy.ops.import_scene.gltf(filepath=f);a,k,*ex=est.split(':');s.render.fps=30
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');me=next(o for o in bpy.data.objects if o.type=='MESH' and o.data.shape_keys);print(len(arm.data.bones),'huesos',[(x.name) for x in bpy.data.actions],len(me.data.shape_keys.key_blocks)-1,'expresiones')
for o,n in((arm,a),(me.data.shape_keys,a)):
    ad=o.animation_data
    if ad is None:continue
    for t in ad.nla_tracks:t.mute=True
    ad.action=None
    for t in ad.nla_tracks:
        if t.name==n:t.mute=False;st=t.strips[0];ini=st.frame_start
s.frame_set(int(round(ini+float(k))))
for m in bpy.data.materials:      # el color por vértice multiplica, como manda glTF
    if m.name.startswith('mechon') and m.use_nodes:
        t=m.node_tree;b=t.nodes.get('Principled BSDF') or next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');print(m.name,'color por vértice enlazado',any(n.type in('VERTEX_COLOR','ATTRIBUTE') for n in t.nodes))
if ex:
    me.data.shape_keys.animation_data_clear()
    for q in ex[0].split(','):n,v=q.split('=');me.data.shape_keys.key_blocks[n].value=float(v)
V={'frente':((0,0,.88),(0,-1,.03),1.86),'tres':((0,0,.88),(.8,-1,.05),1.86),'lado':((0,0,.88),(1,.12,.03),1.86),'detras':((0,0,.88),(-.5,1,.05),1.86),'cara':((0,-.03,1.62),(.15,-1,.02),.32,900,900),'caraz':((0,-.03,1.60),(-.8,-1,.05),.40,900,900),'pelo':((0,.03,1.45),(.25,1,.10),.55,900,900),'manos':((0,.05,1.0),(.15,1,.12),.50,900,900),'codo':((.27,.10,1.10),(.35,1,.10),.26,900,900),'codod':((-.27,.10,1.10),(-.35,1,.10),.26,900,900),'hombro':((.13,0,1.42),(.5,1,.6),.34,900,900),'hombrod':((-.13,0,1.42),(-.5,1,.6),.34,900,900),'boca':((0,-.08,1.555),(.1,-1,0),.12,900,900),'torso':((0,0,1.27),(.25,-1,.08),.62,900,900)}
hb=lambda n:tuple(arm.matrix_world@arm.pose.bones[n].head)
for n,b,x in(('codo','L Forearm',.35),('codod','R Forearm',-.35),('hombro','L UpperArm',.5),('hombrod','R UpperArm',-.5)):V[n]=(hb('Bip01 '+b),(x,1,.1 if 'codo' in n else .6),.26 if 'codo' in n else .34,900,900)
for v in vs:c,d,al,*wh=V[v];w,h=wh or(700,1100);foto(s,f'{pre}{v}.png',c,d,al,w=w,h=h)
