"""Conserva el montaje de barrio, con una única geometría de cara."""
import sys
sys.path.insert(0,'herramientas')
import malla_almez as m
from exporta import piel_junta
def une(P):
    if any(z['n']=='boca' for z in P):
        a,b=[next(z for z in P if z['n']==n) for n in ('piel','boca')]
        _,i,j=m.np.intersect1d(a['idx'],b['idx'],return_indices=True)
        for k in ('v','w','D'):b[k][j]=a[k][i]
    return piel_junta(P)
m.cara=lambda *args:None
m.une=une
m.bpy.ops.wm.read_factory_settings(use_empty=True)
m.prepara_nivel(sys.argv[sys.argv.index('--')+1])
