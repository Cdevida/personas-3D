"""Estudio de Manuel con la escena común y materiales de pelo de color directo."""
from pathlib import Path
import sys,runpy
raiz=Path(__file__).resolve().parent
sys.path.insert(0,str(raiz))
sys.path.append('herramientas')
import gpu_blender
import mats,peinado
from fichero import ficha,SAL
import numpy as np
from uniforme import piezas,pon
from melena import cejas,cinta
from bpy import data

def peina(x,oz):
    r=np.random.default_rng(907)
    guias=cejas(x,r,oz+ficha.ceja_z,ficha.pelos_ceja,True)[:,::2]
    v,caras,uv=cinta(guias,lambda p:p+[0,.1,0],ficha.ancho_ceja,.00007,r)
    pon('cejas',v,caras,'ceja',uv,hueso=5)
    if 'sinpelo' not in sys.argv:
        from rodete_manuel import monta
        monta(x,oz)
    return piezas

material_base=mats.material
def material(nombre,sss=True):
    m=material_base(nombre,sss)
    t=m.node_tree
    b=t.nodes['Principled BSDF']
    if nombre in ('mechon','fondo_peinado'):
        imagen=next(n for n in t.nodes if n.type=='TEX_IMAGE' and n.image.name.startswith('mechon_c'))
        t.links.new(imagen.outputs[0],b.inputs[0])
        b.inputs['Roughness'].default_value=.69
    if nombre in ('cuerpo','cabeza'):
        b.inputs['Subsurface Weight'].default_value=.032
        b.inputs['Subsurface Radius'].default_value=(.004,.003,.0026)
        b.inputs['Roughness'].default_value=.78
    return m

mats.TAB['fondo_peinado']=((1,1,1),.68,0,'mechon_c',None,1)
mats.material=material
peinado.peina=peina
import bpy
def encuadra(escena):
    nombre=Path(escena.render.filepath).stem
    cam=escena.camera
    if nombre=='frente':cam.location.z+=.016
    if nombre in ('oblicua','perfil','arriba'):
        cam.data.ortho_scale=.399
        cam.location.y+=.051
        if nombre=='arriba':cam.location.y+=.027
bpy.app.handlers.render_pre.append(encuadra)
# estudio.py activa la RTX y utiliza la misma cámara en las tres fases.
runpy.run_path(str(raiz/'estudio.py'),run_name='__main__')
