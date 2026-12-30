"""Codifica la cobertura en el propio PNG. Cada bloque 2×2 conserva la media del nivel superior."""
import numpy as np
from PIL import Image

def reparte(alfa,padre,objetivo):
    lado=len(alfa)
    x=alfa.reshape(lado//2,2,lado//2,2).transpose(0,2,1,3).reshape(-1,4).astype('f')
    total=padre.ravel().astype('i')*4
    # Intervalo de píxeles que pueden superar el corte sin alterar la media.
    minimo=np.maximum(0,(total-4*124+130)//131)
    maximo=np.minimum(4,total//131)
    orden=np.argsort(-x,axis=1)
    filas=np.arange(len(x))[:,None]
    x=x[filas,orden]
    candidatos=(np.arange(4)>=minimo[:,None])&(np.arange(4)<maximo[:,None])
    k=np.clip(round(objetivo*x.size)-minimo.sum(),0,candidatos.sum())
    altos=np.arange(4)<minimo[:,None]
    if k:
        indices=np.flatnonzero(candidatos)
        seleccion=np.argpartition(x.ravel()[indices],-k)[-k:]
        altos.ravel()[indices[seleccion]]=True
    inferior=np.where(altos,131,0).astype('f')
    superior=inferior+124
    y=np.clip(x,inferior,superior)
    for _ in range(4):
        falta=total[:,None]-y.sum(1,keepdims=True)
        margen=np.where(falta>0,superior-y,y-inferior)
        y+=margen*falta/np.maximum(margen.sum(1,keepdims=True),1e-6)
    y=np.clip(y.round(),inferior,superior).astype('i')
    falta=total-y.sum(1)
    for j in range(4):
        delta=np.clip(falta,inferior[:,j]-y[:,j],superior[:,j]-y[:,j]).astype('i')
        y[:,j]+=delta
        falta-=delta
    assert not falta.any()
    salida=np.empty_like(y,dtype='uint8')
    salida[filas,orden]=y
    return salida.reshape(lado//2,lado//2,2,2).transpose(0,2,1,3).reshape(lado,lado)

def corrige(ruta):
    img=Image.open(str(ruta)+'-2048.png')
    a=np.asarray(img.getchannel('A'))
    objetivo=(a>=128).mean()
    piramide=[a]
    while len(a)>1:
        a=a.reshape(len(a)//2,2,len(a)//2,2).mean((1,3)).astype('f')
        piramide.append(a)
    padre=np.array([[max(131,round(float(a.item()))) if objetivo>=.5 else min(124,round(float(a.item())))]],dtype='uint8')
    with open(str(ruta)+'-cobertura.txt','w') as f:
        print('lado   original   corregida   objetivo',file=f)
        for a in piramide[::-1]:
            if len(a)>1:padre=reparte(a,padre,objetivo)
            print(len(a),*(round(v,6) for v in [(a>=128).mean(),(padre>=128).mean(),objetivo]),file=f)
            if len(a)>=1024:
                p=str(ruta)+f'-{len(a)}.png'
                mapa=Image.open(p)
                mapa.putalpha(Image.fromarray(padre))
                mapa.save(p)
