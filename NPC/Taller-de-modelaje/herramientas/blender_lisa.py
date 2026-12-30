"""Contraste de la entrega y distancias a los hombros en las copias de prueba."""
import sys,bpy
from pathlib import Path
sys.path.extend([str(Path('herramientas').resolve()),str(Path('herramientas').resolve())])
import gpu_blender
from escena import escena,luces,foto
from mathutils.bvhtree import BVHTree
r=Path('Registro/melena-miriam')
for tipo in ['cara','giro','baja']:
    s=escena(1000,1000,20)
    print(gpu_blender.activa())
    luces(s)
    ruta=Path('Personajes/Miriam/datos')/f'lisa-{tipo}.glb'
    bpy.ops.import_scene.gltf(filepath=str(ruta.resolve()))
    deps=bpy.context.evaluated_depsgraph_get()
    pelo=[];hombros=[];tri=[];caras=[]
    for o in s.objects:
        if o.type!='MESH':continue
        obj=o.evaluated_get(deps)
        m=obj.data
        v=[obj.matrix_world@x.co for x in m.vertices]
        nombres=[mat.name.split('.')[0] for mat in m.materials]
        if 'fondo_liso' in nombres:
            caras.extend([[len(pelo)+i for i in f.vertices] for f in m.polygons])
            pelo.extend(v)
        if 'cuerpo' in nombres or 'tirantes' in nombres:
            for f in m.polygons:
                if nombres[f.material_index] not in ('cuerpo','tirantes'):continue
                if max(v[i].z for i in f.vertices)<1.30:continue
                if min(abs(v[i].x) for i in f.vertices)<.072:continue
                tri.append([len(hombros)+i for i in f.vertices])
            hombros.extend(v)
    assert len(caras)==17928 and tri
    cuerpo=BVHTree.FromPolygons(hombros,tri)
    melena=BVHTree.FromPolygons(pelo,caras)
    print('CONTROL',tipo,len(caras),'triángulos',len(cuerpo.overlap(melena)),'cruces con hombros y tirantes',round(min(cuerpo.find_nearest(p)[3] for p in pelo)*1000,2),'mm de vértice a superficie')
    if tipo=='cara':
        foto(s,str((r/'blender.png').resolve()),(0,-.045,1.505),(.62,-1,.026),.313)
