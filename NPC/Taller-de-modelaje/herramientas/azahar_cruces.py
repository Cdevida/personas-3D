"""Reproduce las matrices de deformación de las tomas reales del visor sobre el LOD0."""
import os,sys,glob,json
sys.path.insert(0,os.path.dirname(__file__))
from fichero import SAL,carpeta
sys.argv=sys.argv[:1]
from comprueba import lee,dat,np
from mathutils.bvhtree import BVHTree
g,b=lee(glob.glob(carpeta+'/modelo/*_LOD0.glb')[0])
def dato(i):return dat(g,b,i)
def superficie(p,m,pesos):
    a=p['attributes']
    v=dato(a['POSITION']).astype(float)
    for peso,t in zip(pesos,p['targets']):
        if peso and 'POSITION' in t:v+=peso*dato(t['POSITION'])
    w=dato(a['WEIGHTS_0'])
    if w.dtype.kind=='u':w=w/np.iinfo(w.dtype).max
    M=np.einsum('ij,ijkl->ikl',w,m[dato(a['JOINTS_0'])])
    v=np.einsum('ijk,ik->ij',M[:,:3],np.c_[v,np.ones(len(v))])
    f=dato(p['indices']).reshape(-1,3)
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True),v[f].mean(1)
poses={}
for n in ('cuerpo','pasos','gestos'):
    with open(SAL+'visor-'+n+'.log') as archivo:
        for l in archivo:
            if l.startswith('["'):poses.update(json.loads(l)[3])
assert len(poses)==13 and 'reposo' in poses
for nombre,(matrices,pesos) in poses.items():
    m=np.array(matrices).reshape(-1,4,4).transpose(0,2,1)
    objetos={g['materials'][p['material']]['name']:p for p in g['meshes'][0]['primitives']}
    tejidos=['punto','canalé','oro']
    pelo,centros=superficie(objetos['mechon'],m,pesos)
    if nombre=='reposo':base_pelo=centros.copy()
    for n in tejidos:
        s,_=superficie(objetos[n],m,pesos)
        cortes=pelo.overlap(s)
        a=np.array([base_pelo[i] for i,j in cortes])
        print(nombre,n,len(a),np.round([a.min(0),a.max(0)],3).tolist() if len(a) else '')
    camiseta,cara=superficie(objetos['punto'],m,pesos)
    vaquero,caras_v=superficie(objetos['sarga'],m,pesos)
    cruces=camiseta.overlap(vaquero)
    if nombre=='reposo':base_cara=cara.copy();base_v=caras_v.copy()
    print(nombre,'cintura',len(cruces),np.mean([base_cara[i] for i,j in cruces],0) if cruces else '',np.mean([base_v[j] for i,j in cruces],0) if cruces else '')
    joya,c=superficie(objetos['oro'],m,pesos)
    if nombre=='reposo':
        base=c.copy();collar=(c[:,1]>1.24)&(c[:,1]<1.516)
    for material in ['punto','canalé','cuerpo']:
        soporte,_=superficie(objetos[material],m,pesos)
        cortes=[(i,j) for i,j in joya.overlap(soporte) if collar[i]]
        print(nombre,'oro y '+material,len(cortes))
        if cortes:
            puntos=np.array([base[i] for i,j in cortes]);print(material,np.round([puntos.min(0),puntos.max(0)],3))
