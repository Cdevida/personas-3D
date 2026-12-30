"""Escultura en milímetros respecto a la línea pupilar, sin alterar el esqueleto."""
import numpy as np
def paso(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def forma(v,oz,f,risa=False):
    from cuerpo import FC,W
    i=np.unique(FC)
    i=i[(v[i,2]>oz-.18)&(W[i,4:6].sum(1)>.48)]
    x,y,z=((v[i]-[0,0,oz])*1000).T
    a=abs(x)
    frente=paso(-76,-124,y)
    def zona(u,h,an,al):
        return np.exp(-((a-u)/an)**2-((z-h)/al)**2)*frente
    parpado=zona(34 if f.barba else 31,-1,15,8)
    if risa:
        v[i,2]+=.001*(6.7*zona(45,-38,24,21)+2.5*zona(33,-13,18,11)-1.72*np.tanh(z/2)*parpado)
        v[i,1]-=.0028*zona(44,-29,26,19)
        return
    if f.barba:
        # Hélix separado, mejillas convexas y transición mandibular bajo los lóbulos.
        oreja=paso(67,82,a)*paso(-85,-62,y)*paso(-20,-41,y)*paso(19,5,z)*paso(-67,-45,z)
        borde=np.interp(z,[-180,-151,-124,-108,-96,-85,-68,-55,-28,6,40,90],[0,0,-3,-5,-4,0,2,2,1,-1,3,0])
        dx=borde*paso(39,77,a)+(5-4*paso(-8,6,z))*oreja+2.9*zona(21,-40,9,8)
        dy=-5*zona(51,-54,23,26)-2.8*zona(34,-11,16,5)+1.9*zona(34,-17,16,3)
        dy+=4*zona(19,-118,37,8)-10*zona(18,-135,45,13)
        dz=2*oreja-6*zona(17,-132,41,12)-1.9*paso(33,50,a)*zona(45,0,12,9)
        dz+=6.7*zona(35,-74,15,12)-1.75*np.tanh(z/2)*parpado
    else:
        dx=2.2*zona(50,-49,17,18)-3.4*zona(41,-92,21,15)
        dy=-4*zona(42,-35,19,21)+2.7*zona(37,-60,5,6)
        dz=3.5*zona(32,-61,13,9)-.72*np.tanh(z/2)*parpado
    v[i]+=.001*np.stack([np.sign(x)*dx,dy,dz],1)*paso(-180,-153,z)[:,None]
