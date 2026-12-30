"""Reabre el GLB en Blender. Cruces de triángulos del antebrazo y la mano con el polo."""
import sys,os,glob
sys.path.insert(0,os.path.dirname(__file__))
sys.path.append('herramientas')
import gpu_blender
from fichero import ficha,carpeta,SAL
from escena import *
from mathutils.bvhtree import BVHTree
s=escena(500,500,18)
print(gpu_blender.activa())
luces(s,ambiente=.36)
s.render.fps=60
bpy.ops.import_scene.gltf(filepath=glob.glob(carpeta+'/modelo/*_LOD0.glb')[0])
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
def pista(n):
    for ob in list(bpy.data.objects)+list(bpy.data.shape_keys):
        ad=ob.animation_data
        if not ad:continue
        ad.action=None
        for t in ad.nla_tracks:
            t.mute=t.name!=n
            if not t.mute:ini=t.strips[0].frame_start
    return round(ini)
def punto(n):return arm.matrix_world@arm.pose.bones['Bip01 '+n].head
inicio=pista('sacar_la_pistola')
obj=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
materiales=[m.name.split('.')[0] for m in obj.data.materials]
nombres=[g.name for g in obj.vertex_groups]
mano={i for i,n in enumerate(nombres) if ' R ' in n and any(x in n for x in ('Hand','Finger','Forearm'))}
indices={v.index for v in obj.data.vertices if sum(g.weight for g in v.groups if g.group in mano)>.2}
tela=[];piel=[]
for f in obj.data.polygons:
    if materiales[f.material_index] in ('pique','pino'):tela.append(tuple(f.vertices))
    if materiales[f.material_index]=='cuerpo' and any(i in indices for i in f.vertices):piel.append(tuple(f.vertices))
assert piel and tela,(len(piel),len(tela),nombres)
datos=[]
for i in range(127):
    s.frame_set(inicio+i)
    o=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v=[p.co[:] for p in o.data.vertices]
    def arbol(f):return BVHTree.FromPolygons(v,f,all_triangles=True)
    choques=arbol(tela).overlap(arbol(piel))
    if choques and i%5==0:
        puntos=[v[k] for a,b in choques for k in piel[b]]
        print('Piel',i,[(round(min(x),3),round(max(x),3)) for x in zip(*puntos)])
    c=punto('R Forearm');m=punto('R Hand');d=punto('R Finger2')
    datos.append((i,len(choques),round(math.degrees((m-c).angle(d-m)),1)))
print('Cruces',[(i,n) for i,n,g in datos if n][:16],len(piel),len(tela))
print('Muñeca',datos[::9])
with open(SAL+'trayectoria.txt','w') as f:
    print('Fotograma, cruces antebrazo y mano con polo, ángulo entre antebrazo y palma en grados',file=f)
    for fila in datos:print(*fila,sep=',',file=f)
if 'medir' not in sys.argv:
    for n,i,g in [('sacar_la_pistola',76,-56),('sonreir',90,0),('reir',90,-31)]:
        s.frame_set(pista(n)+i)
        accion=n=='sacar_la_pistola'
        centro=(punto('Pelvis')+Vector((-.155,-.07,.24))) if accion else punto('Head')+Vector((0,-.076,.002))
        a=math.radians(g)
        foto(s,carpeta+'/laminas/blender-'+n+'.png',centro,(math.sin(a),-math.cos(a),.015),.85 if accion else .238,98,680,680)
