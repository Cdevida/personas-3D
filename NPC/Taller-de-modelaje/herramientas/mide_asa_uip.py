"""Distancia de cada dedo enguantado al cilindro del asa en el GLB (reposo)."""
from comprueba import lee,dat,mat
from pathlib import Path
import numpy as np

def mide(p):
    g,b=lee(p)
    nodos=g['nodes']
    padres={i:j for j,n in enumerate(nodos) for i in n.get('children',[])}
    reposo=next(a for a in g['animations'] if a['name']=='reposo')
    for ch in reposo['channels']:
        d=ch['target']
        if d['path']=='rotation':
            nodos[d['node']]['rotation']=dat(g,b,reposo['samplers'][ch['sampler']]['output'])[0]
    def mundo(i):
        n=nodos[i]
        m=mat(n.get('rotation',[0,0,0,1]),n.get('translation',[0,0,0]))
        return mundo(padres[i])@m if i in padres else m
    esk=g['skins'][0]
    inv=dat(g,b,esk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    origen=np.linalg.inv(mundo(next(i for i,n in enumerate(nodos) if n['name']=='escudo')))
    huesos=np.array([origen@mundo(i) for i in esk['joints']])
    m=huesos@inv
    guante=next(n for n in nodos if n['name']=='guantes')
    pr=g['meshes'][guante['mesh']]['primitives'][0]
    def dato(n):return dat(g,b,pr['attributes'][n])
    v=dato('POSITION')
    w,j=dato('WEIGHTS_0'),dato('JOINTS_0')
    xyz=np.einsum('nk,nkij,nj->ni',w,m[j,:3,:],np.c_[v,np.ones(len(v))])
    x,y,z=xyz.T*1000
    d=np.hypot(x,z)-16
    minimos=[]
    for a,l in [(36,1)]+[(k,3) for k in range(37,52,3)]:
        area=(j[:,0]>=a)&(j[:,0]<a+l)&(abs(y)<64)
        minimos.append(round(float(min(d[area])),1) if area.any() else None)
    print(p.name,'mm de palma, pulgar, índice, medio, anular, meñique',minimos)
    codo,mune=huesos[35:37,:3,3]
    apoyo=mune+(codo-mune)*((-.115-mune[2])/(codo[2]-mune[2]))
    print('Centro de antebrazo en abrazadera, mm', (apoyo*1000).round(1))
if __name__=='__main__':
    for p in sorted(Path('Personajes/Asier/modelo').glob('UIP_Asier*.glb')):
        if 'cuerpo' not in p.name:mide(p)
