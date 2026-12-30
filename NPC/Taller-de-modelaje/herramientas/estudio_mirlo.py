"""Montaje aislado. Conserva los materiales y la escena de estudio del taller."""
import sys,os,runpy
sys.path.insert(0,os.path.dirname(__file__))
from mats import *
import peinado

def peina(x,oz):
    r=np.random.default_rng(312)
    with np.load(SAL+'caida.npz') as pelo:
        caras=pelo['caras']
        peinado.pon('caida',pelo['v'],caras,'mechon',pelo['uv'][caras.ravel()],hueso=5,nor=pelo['normal'][caras.ravel()])
    mat=material('mechon')
    t=mat.node_tree
    b=t.nodes['Principled BSDF']
    im=next(a for a in t.nodes if a.type=='TEX_IMAGE' and a.image.name.startswith('mechon_c.'))
    t.links.new(im.outputs[0],b.inputs[0])
    guias=peinado.cejas(x,r,oz+ficha.ceja_z,ficha.pelos_ceja,ficha.barba)[:,::2]
    v,caras,uv=peinado.cinta(guias,lambda p:p+[0,.1,0],ficha.ancho_ceja,.00009,r)
    peinado.pon('cejas',v,caras,'ceja',uv,hueso=5)
    if ficha.barba:
        import vello
        from cutis_mirlo import barba
        vello.densidad=barba
        k=ficha.maduro
        ficha.maduro=0
        peinado.barba(x,oz,r)
        ficha.maduro=k
    return peinado.piezas
peinado.peina=peina
runpy.run_path(os.path.join(os.path.dirname(__file__),'estudio.py'),run_name='__main__')
