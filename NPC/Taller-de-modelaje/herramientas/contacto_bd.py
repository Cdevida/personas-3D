"""Cruces de triángulos del cabello con las prendas en reposo, con y sin casco."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from fichero import carpeta
sys.argv=sys.argv[:1]
from comprueba import lee,dat,mat,np
from mathutils.bvhtree import BVHTree
def revisa(ruta):
    g,b=lee(ruta)
    nodos=g['nodes']
    loc=[[o.get('rotation',[0,0,0,1]),o.get('translation',[0,0,0])] for o in nodos]
    a=next(o for o in g['animations'] if o['name']=='reposo')
    for c in a['channels']:
        d=c['target']
        if d['path'] in ('rotation','translation'):
            loc[d['node']][int(d['path']=='translation')]=dat(g,b,a['samplers'][c['sampler']]['output'])[0]
    padre={h:i for i,o in enumerate(nodos) for h in o.get('children',[])}
    def mundo(i):
        m=mat(*loc[i])
        return mundo(padre[i])@m if i in padre else m
    s=g['skins'][0]
    matrices=np.array([mundo(i) for i in s['joints']])@dat(g,b,s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    def arbol(p,rigido=False,comprime=False):
        a=p['attributes']
        v=dat(g,b,a['POSITION']).copy()
        if comprime:v+=dat(g,b,p['targets'][0]['POSITION'])
        if rigido:
            m=mundo(s['joints'][5])
            v=v@m[:3,:3].T+m[:3,3]
        else:
            m=(matrices[dat(g,b,a['JOINTS_0'])]*dat(g,b,a['WEIGHTS_0'])[:,:,None,None]).sum(1)
            v=(m[:,:3,:3]@v[:,:,None])[:,:,0]+m[:,:3,3]
        return BVHTree.FromPolygons(v.tolist(),dat(g,b,p['indices']).reshape(-1,3).tolist(),all_triangles=True)
    def piezas(k):return next(m['primitives'] for m in g['meshes'] if m.get('name')==k)
    prendas=[(p['extras']['nombre'],arbol(p)) for p in g['meshes'][0]['primitives'] if p['extras']['nombre'] in ('chaleco','camisola','cuello','polo')]
    for casco in (False,True):
        arboles=prendas+([('casco',arbol(p,True)) for p in piezas('casco')] if casco else [])
        cruces={k:0 for k,_ in arboles}
        for p in piezas('cabello'):
            pelo=arbol(p,True,casco)
            for k,otro in arboles:cruces[k]+=len(otro.overlap(pelo))
        print(ruta.stem,'recogido' if casco else 'libre',cruces)
for ruta in sorted(Path(carpeta,'modelo').glob('*.glb')):
    if 'cuerpo' not in ruta.stem:revisa(ruta)
