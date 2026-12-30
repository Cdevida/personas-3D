"""Promediar las normales partidas en el meridiano posterior de la calota."""
import numpy as np
def une(v,n):
    n=n.copy()
    _,grupo,cuenta=np.unique(v.round(5),axis=0,return_inverse=True,return_counts=True)
    for i in np.flatnonzero(cuenta>1):
        ids=np.flatnonzero(grupo.ravel()==i)
        media=n[ids].mean(0)
        if np.linalg.norm(media)>.85:n[ids]=media/np.linalg.norm(media)
    return n
