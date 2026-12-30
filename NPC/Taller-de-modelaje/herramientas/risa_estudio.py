"""Añade la expresión al estudio y prepara una comprobación estática en el visor."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
sys.path.append('herramientas')
import gpu_blender
from mats import *
from exporta import expresiones
import boca
from escena import foto
s=bpy.context.scene
print('GPU',gpu_blender.activa())
E=dict(np.load(SAL+'anatomia.npz'))
E['oz']=float(E['oz'])
E['Q']=relajada(E['p'])
E['alza0']=float((E['q']-posar(E['p'],E['Q']))[0,2])
X=expresiones(E)
if getattr(ficha,"segunda",False) and ficha.barba:
    from facciones_nispero import forma
    forma(X["sonrisa"],E["oz"],ficha,True)
x=E['x']
def gesto(base,calcula):
    D=np.zeros((len(base),9,3))
    for k,n in [(7,'abrir'),(8,'sonrisa'),(1,'entornar')]:
        D[:,k]=calcula(X[n])-base
    return D
def piezas_boca():
    P=[dict(n='piel',v=x,D=gesto(x,lambda v:v)),
       dict(n='esmalte',w=np.ones((1,1)),D=np.zeros((1,9,3)))]
    ruta=U+'tongue/tongue01/tongue01.mhclo'
    a,f,t=complemento(ruta,x)
    d=gesto(a,lambda v:complemento(ruta,v)[0])
    d[:,8]=[0,.004,-.010+getattr(ficha,'bajada_dental',0)]
    P.append(dict(n='lengua',v=a,f=f,uv=t,D=d))
    pestanas=U+'eyelashes/eyelashes02/eyelashes02.mhclo'
    v=complemento(pestanas,x)[0]
    P.append(dict(n='pestanas',v=v,D=gesto(v,lambda v:complemento(pestanas,v)[0])))
    boca.ajusta(P,x)
    return P
def clave(o,d):
    o.shape_key_add(name='Reposo')
    k=o.shape_key_add(name='Risa')
    coords=np.array([v.co[:] for v in o.data.vertices])
    k.data.foreach_set('co',(coords+.81*d[:,8]+.205*d[:,7]+.35*d[:,1]).astype('f').ravel())
    return k
claves=[]
piezas_gesto=piezas_boca()
for z in piezas_gesto:
    if z['n'] in ('piel','pestanas'):o=s.objects[z['n']]
    else:
        mat=material('esmalte_dental' if z['n']=='esmalte' else 'paladar')
        if z['n']=='lengua':
            mat=material('lengua')
        o=malla(z['n'],z['v'],z['f'],z.get('uv') if z['n']=='lengua' else None,mat)
        if z['n']=='esmalte':
            c=z["col"]*[.91,.865,.77]
            o.data.color_attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel())
            t=mat.node_tree;b=t.nodes['Principled BSDF']
            if not b.inputs[0].is_linked:
                a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='Col'
                t.links.new(a.outputs[0],b.inputs[0])
                t.links.new(a.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.065
                b.inputs['Roughness'].default_value=.36
    if z['D'] is not None:claves.append(clave(o,z['D']))
if getattr(ficha,'militar',False) or getattr(ficha,'civil',False):
    if ficha.barba:
        # Cada pelo sigue la misma mezcla de desplazamientos que su raíz.
        from mathutils.kdtree import KDTree
        arbol=KDTree(len(x))
        for i in np.unique(FC):
            if x[i,2]>E['oz']-.16:arbol.insert(x[i],int(i))
        arbol.balance()
        delta=next(z['D'] for z in piezas_gesto if z['n']=='piel')
        for o in s.objects:
            if not o.name.startswith('barba'):continue
            vertices=np.array([p.co[:] for p in o.data.vertices]).reshape(-1,3,3)
            if not len(vertices):continue
            vecinos=[arbol.find_n(p,4) for p in vertices[:,:2].mean(1)]
            ids=np.array([[j for _,j,_ in fila] for fila in vecinos])
            w=np.array([[1/(.0005+d)**2 for _,_,d in fila] for fila in vecinos])
            desplazamiento=np.einsum('ij,ijkl->ikl',w/w.sum(1,keepdims=True),delta[ids])
            claves.append(clave(o,desplazamiento.repeat(3,axis=0)))
    from campana import bajo_casco
    if not getattr(ficha,'civil',False):bajo_casco(s.objects,x,E['oz'])
    if getattr(ficha,'recoger',None):
        # Conservar la variante libre y la recogida para revisar el pelo sin fabricar el casco.
        recogidos=[]
        for o in s.objects:
            activo=o.type=='MESH' and o.data.shape_keys is not None and 'Casco' in o.data.shape_keys.key_blocks
            o.select_set(activo)
            if activo:
                o['recoger']=ficha.recoger
                clave_casco=o.data.shape_keys.key_blocks['Casco']
                clave_casco.value=0
                clave_casco.name='corr_casco'
                recogidos.append(clave_casco)
        bpy.ops.export_scene.gltf(filepath=SAL+'control-pelo.glb',use_selection=True,export_apply=False,export_morph=True,export_extras=True,export_animations=False,export_all_vertex_colors=True,**({"export_vertex_color":"ACTIVE"} if getattr(ficha,"segunda",False) else {}))
        for clave_casco in recogidos:clave_casco.name='Casco'
    for o in s.objects:
        if o.type=='MESH' and o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks:k.value=0
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=SAL+'prueba.blend',relative_remap=True)
for o in s.objects:
    if o.type=="MESH" and o.data.shape_keys and "Casco" in o.data.shape_keys.key_blocks:o.shape_key_clear()
for k in claves:k.value=1
s.cycles.samples=24
s.camera.data.type='PERSP'
foto(s,SAL+'risa.png',[0,-.136,E['oz']-.044],[0,-1,0],.21,105,860,860)
# Copia de inspección con las mismas texturas, sin modificar los materiales guardados.
b=bpy.data.materials['esmalte_dental'].node_tree.nodes['Principled BSDF']
b.inputs['Emission Strength'].default_value=0
for mat,nombre in [('cabeza','piel_cabeza'),('cuerpo','piel_cuerpo'),('mechon','mechon_c')]:
    t=bpy.data.materials[mat].node_tree;b=t.nodes['Principled BSDF']
    nodo=next(a for a in t.nodes if a.type=='TEX_IMAGE' and a.image.name.startswith(nombre+'.'))
    if getattr(ficha,"patio",False) and mat!="mechon":
        nodo.image=bpy.data.images.load(SAL+nombre+"_visor.png")
    t.links.new(nodo.outputs[0],b.inputs[0])
    if ficha.peinado=="degradado" and mat=="cabeza":
        b.inputs["Roughness"].default_value=.69
        b.inputs["Specular IOR Level"].default_value=.24
    for enlace in list(b.inputs['Normal'].links):t.links.remove(enlace)
    if mat=="mechon" and getattr(ficha,"segunda",False) and not ficha.barba:
        b.inputs["Anisotropic"].default_value=0
        b.inputs["Specular IOR Level"].default_value=.045
    if mat=='mechon':bpy.data.materials[mat].surface_render_method='DITHERED'
if getattr(ficha,'militar',False) or getattr(ficha,'civil',False):
    for k in claves:k.value=0
    for o in s.objects:
        o.select_set(o.type=='MESH' and not o.hide_render)
        for m in o.modifiers:
            if m.type=='SUBSURF':m.levels=1
    bpy.ops.export_scene.gltf(filepath=SAL+'control-cara.glb',use_selection=True,export_apply=True,export_animations=False,export_all_vertex_colors=True,**({"export_vertex_color":"ACTIVE"} if getattr(ficha,"segunda",False) else {}))
    for k in claves:k.value=1
for o in s.objects:
    o.select_set(o.type=='MESH' and not o.hide_render)
    if o.type=='MESH' and o.data.shape_keys:
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.shape_key_remove(all=True,apply_mix=True)
    for m in o.modifiers:
        if m.type=='SUBSURF':m.levels=1
bpy.ops.export_scene.gltf(filepath=SAL+'control-risa.glb',use_selection=True,export_apply=True,export_animations=False,export_all_vertex_colors=True,**({"export_vertex_color":"ACTIVE"} if getattr(ficha,"segunda",False) else {}))
