"""Pigmento común y detalle sin la iluminación de la referencia."""
import numpy as np
from raices import pigmento,fondo
from vello import densidad

def cuerpo(c,base):
    return base+.52*(c-np.median(c[::9,::9].reshape(-1,3),0))

def rostro(f,base,x,y,z,tono,suave,poro,peso,paso,r,rgb):
    a=abs(x)
    labios=np.exp(-(a/.025)**4-((z+f.labio)/.0075)**2)*paso(-.109,-.13,y)
    detalle=.83*(tono-poro)+.63*(poro-suave)
    sin_cejas=1-paso(.006,.011,z)*paso(.031,.024,z)
    piel=base+(detalle*(peso*sin_cejas)[...,None])
    rubor=np.exp(-((a-.042)/.028)**2-((z+.027)/.027)**2)+.55*np.exp(-(x/.017)**2-((z+.037)/.019)**2)
    piel+=rubor[...,None]*[5,-3,-3]
    piel+=labios[...,None]*[-12,-45,-23]
    if f.barba:
        sombra=densidad(x,y,z)*f.sombra_afeitado
        piel-=sombra[...,None]*[33,24,17]
    for px,py,radio in f.lunares:
        d=((x*f.escala+f.centro[0]-px)**2+(f.centro[1]-z*f.escala-py)**2)/radio**2
        piel-=np.exp(-.6*d)[...,None]*[65,52,49]*paso(-.075,-.11,y)[...,None]
    az=np.abs(np.degrees(np.arctan2(x,f.craneo-y)))
    el=np.degrees(np.arctan2(z-.012,np.hypot(x,y-f.craneo)))
    borde=np.interp(az,[0,20,36,49,60,67,76,88,102,115,130,155,180],f.linea)
    raiz=pigmento(f,az,el,borde,x,y,z,paso,r)
    piel+=(rgb(f.pelo)-piel)*raiz[...,None]
    piel+=(rgb(f.cejas)-piel)*.48*fondo(f,x,y,z,paso,r)[...,None]
    return piel
