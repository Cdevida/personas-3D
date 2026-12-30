"""Mide las superficies del GLB reabierto en reposo, ya deformadas por los huesos."""
import bpy
from mathutils.bvhtree import BVHTree
def comprueba_contacto():
    superficies={};manos=[]
    deps=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type!='MESH':continue
        obj=o.evaluated_get(deps)
        m=obj.data
        materiales={i:b.name.split('.')[0] for i,b in enumerate(m.materials) if b}
        if 'cuerpo' in materiales.values():
            for cara in m.polygons:
                if materiales.get(cara.material_index)=='cuerpo':
                    manos.extend([obj.matrix_world@m.vertices[i].co for i in cara.vertices])
        if o.name.split('.')[0] in ('funda','pistola_en_funda','porra','radio','tahalí'):
            puntos=[obj.matrix_world@v.co for v in m.vertices]
            superficies[o.name]=BVHTree.FromPolygons(puntos,[tuple(f.vertices) for f in m.polygons])
    for n,t in superficies.items():
        d=min(t.find_nearest(p)[-1] for p in manos if abs(p.x)>.15)
        print('Separación mínima de la piel',n,round(1000*d,2),'mm')
