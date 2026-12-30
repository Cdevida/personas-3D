"""Intersecciones de la piel del brazo con la manga en las vistas guardadas del saludo."""
import sys,os,glob,json
sys.path.insert(0,os.path.dirname(__file__))
from fichero import SAL,carpeta
sys.argv=sys.argv[:1]
from comprueba import lee,dat,np
from mathutils.bvhtree import BVHTree
g,b=lee(glob.glob(carpeta+'/modelo/*_LOD0.glb')[0])
def dato(i):return dat(g,b,i)
def malla(material,m,pesos):
    p=next(p for p in g['meshes'][0]['primitives'] if g['materials'][p['material']]['name']==material)
    a=p['attributes']
    v=dato(a['POSITION']).astype(float)
    for k,t in zip(pesos,p['targets']):
        if k:v+=k*dato(t['POSITION'])
    w=dato(a['WEIGHTS_0'])
    j=dato(a['JOINTS_0'])
    M=np.einsum('ij,ijkl->ikl',w,m[j])
    v=np.einsum('ijk,ik->ij',M[:,:3],np.c_[v,np.ones(len(v))])
    f=dato(p['indices']).reshape(-1,3)
    if material=='cuerpo':f=f[((w*(j==11)).sum(1)[f].max(1)>.38)]
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True),v[f].mean(1)
with open(SAL+'visor-sisa.log') as archivo:
    poses=next(json.loads(l)[3] for l in archivo if l.startswith('["'))
for nombre,(matrices,pesos) in poses.items():
    m=np.array(matrices).reshape(-1,4,4).transpose(0,2,1)
    piel,_=malla('cuerpo',m,pesos)
    for mat in ['punto','canalé']:
        tela,centros=malla(mat,m,pesos)
        cortes=piel.overlap(tela)
        print(nombre,mat,len(cortes),'pares de caras con intersección')
