"""Atlas de fibras castañas. Mitad superior tupida y mitad inferior transparente."""
from fichero import SAL
import numpy as np
from PIL import Image
r=np.random.default_rng(7842)
alto=1024
ancho=2048
atlas=np.zeros((alto*2,ancho,4),np.uint8)
for fila in range(2):
    for i in range(8):
        y,x=np.mgrid[0:alto,0:256]
        t=y/alto
        # Cada banda combina hebras de distinto grosor con una oscilación compartida.
        u=x+(4+3*np.cos(x*.076))*np.sin(t*7+i)+1.2*np.sin(t*16+x*.032)
        ruido=r.normal(size=300)
        fino=np.interp(u+16,np.arange(300),ruido)
        haz=np.interp(u/15+2,np.arange(24),r.normal(size=24))
        tono=1+.28*fino+.15*haz+.08*np.sin(t*17+x*.027)
        color=tono[...,None]*np.array([65,48,37])*(.78+.22*np.sin(t*np.pi))[...,None]
        alfa=np.ones_like(t)
        if fila:
            borde=np.minimum(x,255-x)
            borde=np.clip((borde-4)/47,0,1)
            fibra=np.interp(u+16,np.arange(300),r.random(300))
            alfa=np.clip(2*(fibra+borde*.65-.73),0,1)
            alfa*=np.minimum(1,np.minimum(t,1-t)*16)
        m=atlas[fila*alto:(fila+1)*alto,i*256:(i+1)*256]
        m[:,:,:3]=color.clip(0,255)
        m[:,:,3]=255*alfa
Image.fromarray(atlas).save(SAL+'mechon_c.png')
