"""Reimportación estática del GLB que se ve en Estudio."""
from pathlib import Path
import sys,bpy,numpy as np
from mathutils.bvhtree import BVHTree
sys.path.extend([str(Path('herramientas').resolve()),str(Path('herramientas').resolve())])
import gpu_blender
from fichero import SAL,ficha
from escena import escena,luces,foto
d=Path(SAL)
s=escena(960,960,16)
print(gpu_blender.activa())
luces(s)
bpy.ops.import_scene.gltf(filepath=str(d/'control-cara.glb'))
e=np.load(d/'anatomia.npz')
oz=float(e['oz'])
def superficie(o,abajo=False):
    v=[o.matrix_world@p.co for p in o.data.vertices]
    f=[p.vertices[:] for p in o.data.polygons if not abajo or max(v[i].z for i in p.vertices)<oz-.113]
    return BVHTree.FromPolygons(v,f)
mallas=[o for o in s.objects if o.type=='MESH']
pelo=next(o for o in mallas if o.name.startswith('caida'))
arbol=superficie(pelo)
q=e['q']
texto=[f'Triángulos del peinado {len(pelo.data.polygons)}',f'Altura de ficha {ficha.altura:.3f} m',f'Hombros {np.linalg.norm(q[11]-q[34])*100/ficha.altura:.2f} %']
for i in [11,34]:
    a,b=q[i+1]-q[i],q[i+2]-q[i+1]
    texto.append('Ángulo del codo %.2f grados'%np.degrees(np.arccos(a@b/(np.linalg.norm(a)*np.linalg.norm(b)))))
for o in mallas:
    if o.name.startswith(('tirantes','piel')):
        pares=arbol.overlap(superficie(o,True))
        texto.append(f'Cruces en reposo del pelo con {o.name} por debajo de la mandíbula, {len(pares)} pares de caras')
(d/'control.txt').write_text('\n'.join(texto)+'\n')
foto(s,str(d/'blender-control.png'),(0,-.045,oz-.019),(-.38,-1,.017),.345 if ficha.barba else .415)
