"""Transición de pesos en la sisa. Conservar el paño simulado en reposo."""
import sys
nombre=sys.argv[1]
from exporta_laminas import lee,dat
from exporta_lisa import guarda
import remate_yeray as modelo
from pathlib import Path
import numpy as np
from pigmento_bd import paso
def ajusta(n):
    base=Path('Personajes',nombre)
    modelo.R=base/'datos'
    modelo.carga(n)
    g,b=modelo.g,modelo.b
    cambios={}
    def cambia(i,x):
        ac=g['accessors'][i]
        x=np.asarray(x,dtype=dat(g,b,i).dtype)
        cambios[ac['bufferView']]=x.tobytes()
        if 'min' in ac:ac.update(min=x.min(0).tolist(),max=x.max(0).tolist())
    for m in g['meshes']:
        for p in m['primitives']:
            pieza=p['extras']['nombre']
            if pieza not in ('camisola','pasamontañas'):continue
            a=p['attributes']
            v=dat(g,b,a['POSITION']).copy()
            if pieza=='pasamontañas':
                if nombre=='Dafne':
                    x,y,z=v.T
                    oreja=paso(.052,.073,abs(x))*paso(1.553,1.598,y)*paso(1.677,1.643,y)
                    x+=np.sign(x)*.007*oreja
                    z-=.010*paso(.005,-.037,z)*paso(1.54,1.58,y)*paso(1.717,1.675,y)
                    cambia(a['POSITION'],v)
                continue
            j=dat(g,b,a['JOINTS_0']).copy()
            w=dat(g,b,a['WEIGHTS_0']).copy()
            def liga():return (modelo.matrices[j]*w[:,:,None,None]).sum(1)
            mat=liga()
            pos=(mat[:,:3,:3]@v[:,:,None])[:,:,0]+mat[:,:3,3]
            x,y,z=pos.T
            h=1.393 if nombre=='Dafne' else 1.48
            if nombre=='Dafne':
                # Solapar los bordes de la abertura con la base del cuello.
                k=paso(h+.034,h+.089,y)*paso(.112,.071,abs(x))
                x*=1-.29*k
                y+=.012*k
            zona=paso(.067,.12,abs(x))*paso(.27,.185,abs(x))*paso(h-.245,h-.125,y)*paso(h+.052,h-.024,y)
            t=dat(g,b,p['indices']).reshape(-1,3)
            _,rev=np.unique(v.round(5),axis=0,return_inverse=True)
            aristas=rev[t]
            u=aristas.ravel();q=np.roll(aristas,1,1).ravel()
            u,q=np.r_[u,q],np.r_[q,u]
            ids=np.unique(j)
            densidad=np.zeros((len(v),len(ids)))
            np.add.at(densidad,(np.arange(len(v))[:,None],np.searchsorted(ids,j)),w)
            # Adyacencia topológica, sin confundir los pliegues cercanos.
            coef=np.maximum(1,np.bincount(u))[:,None]
            for _ in range(dict(LOD0=16,LOD1=8,LOD2=4,cine=28)[n]):
                media=np.zeros((len(coef),len(ids)))
                np.add.at(media,u,densidad[np.unique(rev,return_index=True)[1][q]])
                densidad+=.8*zona[:,None]*((media/coef)[rev]-densidad)
            k=zona>.001
            orden=np.argsort(-densidad[k],axis=1)[:,:4]
            j[k]=ids[orden]
            w[k]=np.take_along_axis(densidad[k],orden,axis=1)
            w[k]/=np.maximum(w[k].sum(1,keepdims=True),1e-10)
            nueva=liga()
            v=np.linalg.solve(nueva[:,:3,:3],(pos-nueva[:,:3,3])[:,:,None])[:,:,0]
            cambia(a['POSITION'],v)
            cambia(a['JOINTS_0'],j)
            cambia(a['WEIGHTS_0'],w)
    guarda(g,b,cambios,base/'modelo'/modelo.ruta.name)
for n in ('LOD0','LOD1','LOD2','cine'):ajusta(n)
