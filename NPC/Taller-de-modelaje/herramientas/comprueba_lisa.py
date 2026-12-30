"""Verifica que la pieza independiente se abre con rig y textura en Blender."""
import bpy,sys
from pathlib import Path
sys.path.extend([str(Path('herramientas').resolve()),str(Path('herramientas').resolve())])
import gpu_blender
from escena import escena,luces,foto
r=Path('Registro/melena-miriam')
s=escena(750,750,14)
print(gpu_blender.activa())
luces(s)
bpy.ops.import_scene.gltf(filepath=str((r/'Melena_Miriam.glb').resolve()))
arm=next(o for o in s.objects if o.type=='ARMATURE')
assert len(arm.data.bones)==54
print('Mallas',[(o.name,len(o.data.polygons)) for o in s.objects if o.type=='MESH'])
assert any(len(o.data.polygons)==17928 for o in s.objects if o.type=='MESH')
foto(s,str((r/'pieza.png').resolve()),(0,-.045,1.505),(-.58,-1,.026),.313)
