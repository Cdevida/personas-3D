"""Contraste en Cycles de la pista propia del archivo de juego."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
sys.path.append('herramientas')
import gpu_blender
from escena import bpy,escena,luces,foto,Vector
for nombre in sys.argv[sys.argv.index('--')+1:]:
    p=Path(__file__).resolve().parents[1]/'Personajes'/nombre
    s=escena(840,840,24)
    print(gpu_blender.activa())
    luces(s)
    s.render.fps=60
    bpy.ops.import_scene.gltf(filepath=str(next((p/'modelo').glob('*_LOD0.glb'))))
    for ob in list(bpy.data.objects)+list(bpy.data.shape_keys):
        ad=ob.animation_data
        if not ad:continue
        ad.action=None
        for pista in ad.nla_tracks:
            pista.mute=pista.name!='reir'
            if not pista.mute:inicio=pista.strips[0].frame_start
    s.frame_set(round(inicio+60))
    for n in ('escudo','visera','casco'):
        o=bpy.data.objects.get(n)
        if o:
            for a in [o,*o.children_recursive]:a.hide_render=True
    arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
    centro=arm.matrix_world@arm.pose.bones['Bip01 Head'].head+Vector((0,-.116,.016))
    for vista,d in [('frente',(0,-1,0)),('oblicua',(.68,-.76,0))]:
        foto(s,str(p/'laminas'/('risa-blender-'+vista+'.png')),centro,d,.225,94)
