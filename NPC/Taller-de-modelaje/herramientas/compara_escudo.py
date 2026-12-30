"""Contraste de forma entre usuarios y verificación de los límites del canto real."""
from comprueba import lee,dat
import numpy as np
from pathlib import Path
for v in ['LOD0','LOD1','LOD2','cine']:
    base={}
    for n in ('Asier','Maialen','Genaro'):
        g,b=lee(Path('Personajes',n,'modelo',f'UIP_{n}_{v}.glb'))
        m=next(m for m in g['meshes'] if m['name']=='escudo')
        for p in m['primitives']:
            k=g['materials'][p['material']]['name']
            for canal,i in dict(indices=p['indices'],**p['attributes']).items():
                a=dat(g,b,i)
                assert np.array_equal(a,base.setdefault((k,canal),a.copy())),(n,v,k,canal)
        x=base['canto','POSITION']
        h,w=np.ptp(x,axis=0)[1:]
        assert abs(h-1.070)<1e-6 and abs(w-.310)<1e-6
    print(v,round(h*1000),round(w*1000),'mm. Posiciones, normales, UV e índices idénticos en los tres.')
