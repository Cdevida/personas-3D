"""Cruces de la cola articulada con el equipo del GLB en las posturas del visor."""
import sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
from fichero import SAL,carpeta
sys.argv=sys.argv[:1]
from comprueba import lee,dat,np
from pathlib import Path
from mathutils.bvhtree import BVHTree
g,b=lee(next(Path(carpeta,'modelo').glob('*_LOD0.glb')))
def dato(i):return dat(g,b,i)
def material(p):return g['materials'][p['material']]['name']
def malla(p,m):
    a=p['attributes']
    v=dato(a['POSITION'])
    if 'WEIGHTS_0' in a:
        w=dato(a['WEIGHTS_0'])
        if w.dtype.kind=='u':w=w/np.iinfo(w.dtype).max
        m=np.einsum('ij,ijkl->ikl',w,m[dato(a['JOINTS_0'])])
    v=(m@np.c_[v,np.ones(len(v))][...,None])[:,:3,0]
    t=dato(p['indices']).reshape(-1,3)
    return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True),v[t].mean(1)
partes=g['meshes'][0]['primitives']
cola=next(p for p in partes if material(p)=='mechon')
casco=next(j for j in g['meshes'] if j['name']=='casco')['primitives']
poses=next(json.loads(l) for l in open(SAL+'coleta.log') if l.startswith('{"giro'))
for nombre,(matrices,c) in poses.items():
    m=np.array(matrices).reshape(-1,4,4).transpose(0,2,1)
    pelo,v=malla(cola,m)
    cruces={}
    for p in casco+[a for a in partes if a['extras']['nombre'] in ('camisola','chaleco','parche','polo')]:
        otro,_=malla(p,np.array(c).reshape(4,4).T if p in casco else m)
        cortes=pelo.overlap(otro)
        if cortes:cruces[material(p)]=len(cortes)
    print(nombre,cruces)
