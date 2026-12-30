"""Simulación de manga larga, con holgura propia en la pernera del vaquero."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
import ropa as R
import numpy as np

def patron():
    R.bpy.ops.wm.read_factory_settings(use_empty=True)
    pantalon=R.pantalon
    def pernera(v,p,S,bt):
        a,f,c=pantalon(v,p,S,bt)
        if R.ficha.sexo=='M':
            for j in (6,29):
                k=a[:,0]*p[j,0]>0
                z=a[k,2]
                eje=np.stack([np.interp(z,p[j:j+3,2][::-1],p[j:j+3,i][::-1]) for i in (0,1)],1)
                a[k,:2]+=(eje-a[k,:2])*(.30*R.paso(p[j,2]-.07,.19,z))[:,None]
        return a,f,c
    R.pantalon=pernera
    R.ficha.militar=True # sólo activa el corte hasta la muñeca en ropa.polo
    for tipo in ['polo','pantalon']:
        R.confecciona(tipo)
if __name__=='__main__':patron()
