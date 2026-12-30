"""Reabre la escena guardada y comprueba materiales y presupuesto de pelo."""
import bpy,sys,os
sys.path.append('herramientas')
import gpu_blender
s=bpy.context.scene
print('GPU',gpu_blender.activa())
faltan=[a.filepath for a in bpy.data.images if a.source=='FILE' and a.filepath and not os.path.isfile(bpy.path.abspath(a.filepath))]
assert not faltan,faltan
assert all(s.objects[n].visible_get() and not s.objects[n].hide_render for n in ('tirantes','corto','piel','ojos'))
n=0
for o in s.objects:
    if o.type=='MESH' and o.active_material.name in ('mechon','mechon_f','ceja','brillo','cana'):
        o.data.calc_loop_triangles()
        n+=len(o.data.loop_triangles)
print('triángulos',n)
recogido=[o for o in s.objects if o.type=='MESH' and o.data.shape_keys and 'Casco' in o.data.shape_keys.key_blocks]
if recogido:
    assert all(o.data.shape_keys.key_blocks['Casco'].value==0 for o in recogido)
    print('Mallas con variante de casco',len(recogido))
print('Uñas de la escena',sum(o.name.startswith('uña') for o in s.objects))
superior=80000 if s.get("melena_barrio",False) else 60000
assert 0<n<=superior
s.render.resolution_y=500;s.render.resolution_x=184;s.cycles.samples=24
s.render.filepath=os.path.join(os.path.dirname(bpy.data.filepath),'control.png')
bpy.ops.render.render(write_still=True)
