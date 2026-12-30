"""Intersecciones en LOD0 con la pose capturada y con el pelo recogido."""
import sys,os,json
sys.path.insert(0,os.path.dirname(__file__))
from fichero import SAL,carpeta
sys.argv=sys.argv[:1]
from comprueba import lee,dat,np
from pathlib import Path
from mathutils.bvhtree import BVHTree
g,b=lee(next(Path(carpeta,'modelo').glob('*_LOD0.glb')))
def dato(i):return dat(g,b,i)
def malla(p,v):
    t=dato(p['indices']).reshape(-1,3)
    return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True),v[t].mean(1)
def piel(p,m,pesos):
    a=p['attributes']
    v=dato(a['POSITION']).astype(float)
    for peso,t in zip(pesos,p['targets']):
        if peso:v+=peso*dato(t['POSITION'])
    w=dato(a['WEIGHTS_0'])
    if w.dtype.kind=='u':w=w/np.iinfo(w.dtype).max
    M=np.einsum('ij,ijkl->ikl',w,m[dato(a['JOINTS_0'])])
    return malla(p,np.einsum('ijk,ik->ij',M[:,:3],np.c_[v,np.ones(len(v))]))
def material(p):return g['materials'][p['material']]['name']
def piezas(n):return next(m for m in g['meshes'] if m['name']==n)['primitives']
for p in piezas('casco'):
    if material(p)!='casquete':continue
    casco,_=malla(p,dato(p['attributes']['POSITION']))
    for q in piezas('cabello'):
        v=dato(q['attributes']['POSITION'])+dato(q['targets'][0]['POSITION'])
        pelo,c=malla(q,v)
        print('Casquete y',material(q),len(pelo.overlap(casco)),'pares de triángulos')
poses=next(json.loads(l)[3] for l in open(SAL+'control-sisa.log') if l.startswith('["'))
for nombre,(matrices,pesos) in poses.items():
    m=np.array(matrices).reshape(-1,4,4).transpose(0,2,1)
    partes=g['meshes'][0]['primitives']
    polo,_=piel(next(p for p in partes if p['extras']['nombre']=='camisola'),m,pesos)
    for p in partes:
        if p['extras']['nombre']!='piel':continue
        cuerpo,c=piel(p,m,pesos)
        cortes=cuerpo.overlap(polo)
        puntos=np.array([c[i] for i,j in cortes])
        print(nombre,material(p),len(cortes),np.round([puntos.min(0),puntos.max(0)],3) if cortes else '')
