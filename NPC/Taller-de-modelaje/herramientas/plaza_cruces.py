"""Reproduce las matrices de deformación de las tomas reales del visor sobre el LOD0."""
import os,sys,glob,json
sys.path.insert(0,os.path.dirname(__file__))
from fichero import SAL,carpeta
from base_juego import comun,malla_base,enlace
import pickle
sys.argv=sys.argv[:1]
from comprueba import lee,dat,np
from mathutils.bvhtree import BVHTree
g,b=lee(glob.glob(carpeta+'/modelo/*_LOD0.glb')[0])
def dato(i):return dat(g,b,i)
def superficie(p,m,pesos):
    a=p['attributes']
    v=dato(a['POSITION']).astype(float)
    for peso,t in zip(pesos,p.get("targets",[])):
        if peso and 'POSITION' in t:v+=peso*dato(t['POSITION'])
    w=dato(a['WEIGHTS_0'])
    if w.dtype.kind=='u':w=w/np.iinfo(w.dtype).max
    M=np.einsum('ij,ijkl->ikl',w,m[dato(a['JOINTS_0'])])
    v=np.einsum('ijk,ik->ij',M[:,:3],np.c_[v,np.ones(len(v))])
    f=dato(p['indices']).reshape(-1,3)
    centro=dato(a["POSITION"])[f].mean(1)
    if not ella:
        if g["materials"][p["material"]]["name"]=="cuerpo":f=f[abs(centro[:,0])>.14]
        else:
            j=dato(a["JOINTS_0"])
            brazo=(w*np.isin(j,[11,12,34,35])).sum(1)[f].mean(1)
            f=f[brazo<.25]
    if ella:
        if p is objetos['sarga']:alturas['falda']=v[:,1].min()
        if p is objetos['napa']:alturas['sandalia']=v[:,1].min()
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True),v[f].mean(1)
poses={}
alturas={}
for n in ('cuerpo','pasos','gestos'):
    with open(SAL+'visor-'+n+'.log') as archivo:
        for l in archivo:
            if l.startswith('["'):poses.update(json.loads(l)[3])
objetos={g['materials'][p['material']]['name']:p for p in g['meshes'][0]['primitives']}
ella='piernas' in objetos and 'brazos' not in sys.argv and not os.getenv('MEDIR_BRAZO')
par=('piernas','sarga') if ella else ('cuerpo','punto')
print('Pares de triángulos que se cortan en el GLB entre',*par,'· sin contar manga y axila en el polo' if not ella else '· piernas visibles y referencia anatómica completa')
# Torso anatómico completo bajo la prenda. Contrastar el brazo con la piel además de la tela.
with open(SAL+'agente.pkl','rb') as archivo:_,E=pickle.load(archivo)
base=np.load(SAL+'anatomia.npz')
q=E['q']
R,T=comun(None,E['Q']@enlace(E['p']),q)[-2:]
caras=base['caras']
centro=E['x'][caras].mean(1)
w=base['W']
tronco=(w[:,:4].sum(1)[caras].mean(1)>.55)&(centro[:,2]>q[0,2]-.06)&(centro[:,2]<q[11,2]-.065)
if ella:tronco=(w[:,[6,7,8,29,30,31]].sum(1)[caras].mean(1)>.45)&(centro[:,2]>.075)&(centro[:,2]<q[6,2])
i,ix=np.unique(caras[tronco],return_inverse=True)
f=ix.reshape(-1,4)
j=np.argsort(-w[i])[:,:4]
pesos0=np.take_along_axis(w[i],j,1)
pesos0/=pesos0.sum(1,keepdims=True)
v=malla_base(E['x'][i],np.ones((len(i),3)),j,pesos0,R,T)[0]
v=np.c_[v[:,0],v[:,2],-v[:,1],np.ones(len(v))]
for nombre,(matrices,pesos) in poses.items():
    m=np.array(matrices).reshape(-1,4,4).transpose(0,2,1)
    (a,ca),(b0,cb)=[superficie(objetos[n],m,pesos) for n in par]
    if ella:
        superficie(objetos['napa'],m,pesos)
        print(nombre,'altura relativa del bajo en mm',round(1000*(alturas['falda']-alturas['sandalia'])))
    cruces=a.overlap(b0)
    if nombre=="reposo":ra,rb=ca,cb
    if cruces:
        pos=ra[np.array(cruces)[:,0]]
        print(nombre,"zona",np.round([pos.min(0),pos.max(0)],3).tolist())
    torso=np.einsum('nk,nkij,nj->ni',pesos0,m[j],v)[:,:3]
    piel=BVHTree.FromPolygons(torso.tolist(),f.tolist())
    print(nombre,len(cruces),'contra pierna HM08' if ella else 'contra torso HM08',len((b0 if ella else a).overlap(piel)),flush=True)
