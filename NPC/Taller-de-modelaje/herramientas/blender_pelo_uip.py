"""Comprobación independiente del LOD0 final."""
import bpy,sys
from pathlib import Path
sys.path.extend([str(Path('herramientas').resolve()),str(Path('herramientas').resolve())])
import gpu_blender
from escena import escena,luces,foto
for nombre in sys.argv[sys.argv.index('--')+1:]:
    ruta=next((Path('Personajes')/nombre/'modelo').glob('*LOD0.glb'))
    s=escena(640,640,6)
    print(gpu_blender.activa())
    luces(s)
    bpy.ops.import_scene.gltf(filepath=str(ruta.resolve()))
    for o in [*bpy.data.objects,*bpy.data.shape_keys]:
        if o.animation_data:
            o.animation_data.action=None
            for pista in o.animation_data.nla_tracks:
                pista.mute=pista.name!='reposo'
    s.frame_set(0)
    for o in bpy.data.objects:
        if o.name.startswith(("casco","visera")):o.hide_render=True
    for claves in bpy.data.shape_keys:
        if "corr_casco" in claves.key_blocks:claves.key_blocks["corr_casco"].value=0
    foto(s,str(Path('Registro/pelo-uip',nombre+'-blender.png').resolve()),(0,-.055,float(__import__("numpy").load("Personajes/"+nombre+"/datos/anatomia.npz")["oz"])+.03),(.55,-1,.16),.36)
