"""Pigmentación irregular entre las hebras cortas de Genaro."""
import numpy as np
def rapado(f,res,x,y,z,paso,r):
    a=abs(x)
    az=np.abs(np.degrees(np.arctan2(x,f.craneo-y)))
    el=np.degrees(np.arctan2(z-.012,np.hypot(x,y-f.craneo)))
    borde=np.interp(az,[0,20,36,49,60,67,76,88,102,115,130,155,180],f.linea)
    patilla=paso(.057,.065,a)*paso(-.065,-.076,y)*paso(-.103,-.088,y)*paso(-.043,-.021,z)*paso(.025,.003,z)
    peso=paso(-4,7,el-borde+r.normal(0,2,z.shape))*paso(-.088,-.051,z)
    peso=np.maximum(peso,patilla*.84)
    luz=paso(-.14,-.066,z)*paso(.085,.056,z)
    res*=1+luz[...,None]*np.array([.055,.084,.047])
    base=np.array([80,61,49])+r.normal(0,23,z.shape)[...,None]
    res+=(base-res)*(.78*peso[...,None])
