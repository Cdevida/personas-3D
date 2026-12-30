"""Comprobación independiente del LOD0 final."""
import bpy,sys
from pathlib import Path
sys.path.extend([str(Path('herramientas').resolve()),str(Path('herramientas').resolve())])
import gpu_blender
from escena import escena,luces,foto
for nombre in ['Aminata','Yeray']:
    ruta=next((Path('Personajes')/nombre/'modelo').glob('*LOD0.glb'))
    s=escena(900,900,20)
    print(gpu_blender.activa())
    luces(s)
    bpy.ops.import_scene.gltf(filepath=str(ruta.resolve()))
    for o in [*bpy.data.objects,*bpy.data.shape_keys]:
        if o.animation_data:
            o.animation_data.action=None
            for pista in o.animation_data.nla_tracks:
                pista.mute=pista.name!='reposo'
    s.frame_set(0)
    foto(s,str(Path('Registro/ajuste-pelo',nombre+'-blender.png').resolve()),(0,-.055,1.65 if nombre=="Aminata" else 1.682),(.55,-1,.16),.36)
