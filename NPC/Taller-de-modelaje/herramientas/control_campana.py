"""Comprobación sobre el GLB en reposo, con pelo libre y recogido."""
from fichero import carpeta,ficha
from pathlib import Path
import numpy as np,sys
sys.argv=sys.argv[:1]
from comprueba import lee,dat,mat
for ruta in sorted(Path(carpeta,'modelo').glob('*.glb')):
    g,b=lee(ruta)
    nodos=g['nodes']
    ids={n['name']:i for i,n in enumerate(nodos)}
    if ficha.barba:assert 'gafas' in ids
    if ruta.stem.endswith('_cuerpo'):continue
    assert {'casco','guantes','cabello','radio'}<=set(ids)
    assert nodos[ids['casco']]['scale']==[0,0,0]
    assert 'skin' in nodos[ids['guantes']]
    padre={h:i for i,n in enumerate(nodos) for h in n.get('children',[])}
    reposo=next(a for a in g['animations'] if a['name']=='reposo')
    local=[[a.get('rotation',[0,0,0,1]),a.get('translation',[0,0,0])] for a in nodos]
    for c in reposo['channels']:
        d=c['target']
        if d['path']=='rotation':local[d['node']][0]=dat(g,b,reposo['samplers'][c['sampler']]['output'])[0]
    def mundo(i):
        m=mat(*local[i])
        return mundo(padre[i])@m if i in padre else m
    esqueleto=g['skins'][0]
    huesos=np.array([mundo(i) for i in esqueleto['joints']])
    matrices=huesos@dat(g,b,esqueleto['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    def vertices(n):
        for p in g['meshes'][nodos[ids[n]]['mesh']]['primitives']:
            a=p['attributes']
            v=dat(g,b,a['POSITION'])
            if n=='cabello':v=v+dat(g,b,p['targets'][0]['POSITION'])
            if 'WEIGHTS_0' in a:
                M=(matrices[dat(g,b,a['JOINTS_0'])]*dat(g,b,a['WEIGHTS_0'])[:,:,None,None]).sum(1)
                v=np.einsum('ijk,ik->ij',M[:,:3],np.c_[v,np.ones(len(v))])
            else:v=v@mundo(ids[n])[:3,:3].T+mundo(ids[n])[:3,3]
            yield p['extras']['nombre'],v
    prenda=np.concatenate([v for n,v in vertices(ruta.stem.rsplit('_',1)[0]) if n=='chaleco'])
    centro=mundo(ids['radio'])[:3,3]
    assert padre[ids['radio']]==esqueleto['joints'][3]
    print(ruta.name,'frente máximo y respecto a Spine2 (mm)',round(prenda[:,2].max()*1000),round((prenda[:,2].max()-huesos[3,2,3])*1000),'radio (mm)',(1000*centro).round().astype(int))
    if ruta.stem.endswith('LOD0'):
        pelo=np.concatenate([v for n,v in vertices('cabello')])
        casco=np.concatenate([v for n,v in vertices('casco')])
        print('Alturas recogido y casco',pelo[:,1].max(),casco[:,1].max())
        assert pelo[:,1].max()<casco[:,1].max()
