"""Revisión independiente del paño reducido antes de cortar bandas y canesú."""
import json, pickle, sys
import bpy
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from exporta import SAL,nivela,escribe

def repasa(pieza,zonas):
    v=pieza['v'].copy()
    f=np.array([(a[0],a[j],a[j+1]) for a in pieza['f'] for j in range(1,len(a)-1)])
    aristas=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    i,j=np.unique(np.vstack([aristas,aristas[:,::-1]]),axis=0).T
    grado=np.bincount(i,minlength=len(v)).clip(1)
    for x,y,z,r,*modo in zonas:
        d=np.linalg.norm(1000*v-[x,y,z],axis=1)
        peso=np.clip((r-d)/(.58*r),0,1)
        peso=peso*peso*(3-2*peso)
        if modo:
            # Separar el vértice casi colineal del borde largo en la postura base.
            assert (d<r).sum()==1
            v[d.argmin(),2]+=modo[0]*.001
            continue
        def control():
            a,b,c=v[f].transpose(1,0,2)
            n=np.cross(b-a,c-a)
            centro=(a+b+c)/3
            radial=centro-[0,-.035,0]
            radial[:,2]=0
            cos=(n*radial).sum(1)/np.maximum(np.linalg.norm(n,axis=1)*np.linalg.norm(radial,axis=1),1e-16)
            return cos[np.linalg.norm(1000*centro-[x,y,z],axis=1)<r].min()
        inicial=control()
        for paso in range(9):
            media=np.zeros_like(v)
            np.add.at(media,i,v[j])
            v+=.48*peso[:,None]*(media/grado[:,None]-v)
            if paso>=2 and control()>.65:break
        print('Zona',x,y,z,'coseno mínimo',inicial,control(),'desplazamiento mm',1000*np.linalg.norm(v-pieza['v'],axis=1).max())
    pieza.update(v=v,NV=None,nor=None)

if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    nivel=sys.argv[sys.argv.index('--')+1]
    with open(SAL+'pliegues.json') as datos:zonas=json.load(datos).get(nivel,[])
    with open(SAL+'preparado.pkl','rb') as datos:piezas,ejes,agarre=pickle.load(datos)
    salida=nivela(piezas,ejes,nivel,agarre)
    if zonas:repasa(next(p for p in salida if p['n']=='polo'),zonas)
    escribe(salida,ejes,agarre,nivel)
