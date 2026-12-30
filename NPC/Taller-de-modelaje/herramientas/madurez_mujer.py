"""Volúmenes blandos de mujer adulta. Intensidad entre cero y uno."""
import numpy as np

def madura(v,p,k):
    from cuerpo import W,paso
    from nispero import brazos
    from fichero import ficha
    x,y,z=v.T
    h=(z-p[0,2])/(p[11,2]-p[0,2])
    lado=paso(.03,.16,abs(x))
    delante=paso(.055,-.122,y)
    tronco=paso(.06,.91,W[:,:4].sum(1))*paso(-.18,.13,h)*paso(1.02,.72,h)
    pelvis=paso(.12,.79,W[:,:4].sum(1)+W[:,6]+W[:,29])
    def campana(c,r):return np.exp(-((h-c)/r)**2)
    abdomen=campana(.295,.285)
    costado=campana(.59,.19)-.68*campana(.535,.04)
    cadera=campana(.015,.307)*pelvis
    x+=k*np.sign(x)*lado*(tronco*(.034+.014*abdomen+.009*costado)+getattr(ficha,"extra_cadera",.014)*cadera)
    y+=k*(tronco*((1-delante)*(.030+.013*costado)-delante*(.046+.035*abdomen)*(1-.32*lado))+.006*cadera*(1-2*delante))
    z-=k*.013*delante*tronco*abdomen
    brazos(v,p,k*.53)

def proporcion(v,oz,k):
    """Descender la pelvis respecto al esternón y acortar el cuello."""
    from anat import paso
    z=v[:,2]
    h=z/(oz+.11)
    v[:,2]-=k*np.interp(h,[0,.36,.53,.70,.81,.94,1],[0,.032,.066,.049,.008,.016,0])
    v[:,1]+=k*.014*paso(.81,.914,h)
