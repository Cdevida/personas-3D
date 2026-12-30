"""Máscara común para folículos y pigmentación de la barba."""
import numpy as np
def densidad(x,y,z):
    def paso(a,b,x):
        t=np.clip((x-a)/(b-a),0,1)
        return t*t*(3-2*t)
    a=abs(x)
    borde=np.interp(a,[0,.012,.02,.031,.048,.062,.07],[-.086,-.094,-.090,-.074,-.057,-.034,-.012])
    barba=paso(borde+.017,borde-.027,z)*paso(-.127,-.093,z)*paso(-.051,-.108,y)
    bigote=paso(-.047,-.057,z)*paso(-.068,-.061,z)*paso(.032,.016,a)*paso(-.110,-.14,y)
    labios=paso(.9,1.26,np.hypot(a/.029,(z+.069)/.009))
    return np.maximum(barba,bigote)*labios
