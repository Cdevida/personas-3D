"""Recorte del vello de dos días. Preserva las raíces y las expresiones salvo en la mucosa."""
from exporta_laminas import lee,dat
from exporta_lisa import guarda
from pathlib import Path
import numpy as np
def recorta(ruta):
    g,b=lee(ruta)
    cambios={}
    def cambia(i,v):
        ac=g['accessors'][i]
        ac['count']=len(v)
        if 'min' in ac:ac.update(min=v.min(0).tolist(),max=v.max(0).tolist())
        cambios[ac['bufferView']]=v.tobytes()
    for p in g['meshes'][0]['primitives']:
        m=g['materials'][p['material']]['name']
        if m not in ('barba_uip','cana'):continue
        i=p['attributes']['POSITION']
        v=dat(g,b,i).copy()
        t=dat(g,b,p['indices']).reshape(-1,3)
        assert np.unique(t).size==t.size
        raiz=v[t[:,:2]].mean(1)
        x,y,z=raiz.T
        # Los pelos del labio y la comisura invadían el hueco al abrir la boca.
        labio=(abs(x)<.036)&(y>1.611)&(y<1.639)&(z>.157)
        largo=v[t[:,2]]-raiz
        largo*=np.minimum(1,.0026/np.maximum(np.linalg.norm(largo,axis=1),1e-8))[:,None]
        v[t[:,2]]=raiz+largo
        cambia(i,v)
        cambia(p['indices'],t[~labio].reshape(-1))
        print(ruta.name,m,'folículos en el labio retirados',labio.sum())
    guarda(g,b,cambios,ruta)
if __name__=='__main__':
    for ruta in Path('Personajes/Beltran/modelo').glob('GEO_*.glb'):recorta(ruta)
