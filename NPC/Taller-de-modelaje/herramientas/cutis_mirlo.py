"""Pigmento de barba bajo las hebras y vello del antebrazo en UV."""
import numpy as np
from fichero import SAL,ficha
def paso(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def mezcla(a,b,w):return a+(b-a)*w[...,None]
import cutis_vecinos
import vello
base_rostro=cutis_vecinos.rostro

def barba(x,y,z):
    a=abs(x)
    borde=np.interp(a,[0,.012,.02,.031,.048,.062,.07],[-.079,-.09,-.089,-.079,-.068,-.046,-.016])
    barba=paso(borde+.009,borde-.012,z)*paso(-.139,-.105,z)*paso(-.034,-.09,y)
    bigote=paso(-.046,-.055,z)*paso(-.070,-.064,z)*paso(.04,.023,a)*paso(-.108,-.14,y)
    labios=paso(.9,1.19,np.hypot(a/.029,(z+.069)/.007))
    return np.maximum(barba,bigote)*labios

def cutis(f,base,x,y,z,tono,suave,poro,peso,paso,r,rgb):
    piel=base_rostro(f,base,x,y,z,tono,suave,poro,peso,paso,r,rgb)
    if not f.barba:
        labio=np.exp(-(abs(x)/.027)**4-((z+f.labio)/.008)**2)*paso(-.098,-.128,y)
        return piel+labio[...,None]*[-9,8,2]
    k=barba(x,y,z)
    frente=paso(-.102,-.14,y)
    cana=np.maximum(paso(-.076,-.109,z),paso(.033,.049,abs(x))*.74)
    pigmento=mezcla(np.array([57,44,40]),np.array([180,172,166]),cana)
    pigmento+=r.normal(0,21,k.shape+(1,))
    rubor=(np.exp(-((abs(x)-.042)/.028)**2-((z+.025)/.024)**2)+np.exp(-(x/.019)**2-((z+.034)/.022)**2))
    piel+=(frente*rubor)[...,None]*[6,-3,-4]
    labio=np.exp(-(abs(x)/.027)**4-((z+.069)/.009)**2)*frente
    piel+=labio[...,None]*[-12,16,5]
    return mezcla(piel,pigmento,.82*k)

def antebrazo():
    from PIL import Image,ImageFilter
    # Extraer únicamente la fibra oscura de la zona sin reloj de la 06.
    ref=Image.open(SAL+'../fotos/06-manos.png').convert('L').crop((215,0,410,158))
    hebras=np.minimum(0,np.asarray(ref,float)-np.asarray(ref.filter(ImageFilter.GaussianBlur(2)),float))
    mapa=np.load(SAL+'brazo.npy')[::-1]
    x,y,z=np.nan_to_num(mapa).transpose(2,0,1)
    i=np.int32(3150*x+1300)%195
    j=np.int32(3150*z+580*y)%158
    peso=paso(.012,.065,z)*paso(.263,.216,z)*paso(.025,-.006,y)
    im=np.asarray(Image.open(SAL+'piel_cuerpo.png'),float)
    # Filtro longitudinal del vello para no reducir las fibras a motas.
    fibra=hebras[j,i]
    for k in range(1,5):
        fibra+=hebras[(j+3*k)%158,(i+k)%195]
    im+=.18*(peso*fibra)[...,None]
    Image.fromarray(im.clip(0,255).astype('uint8')).save(SAL+'piel_cuerpo.png')

if __name__=='__main__':
    import retrato
    if ficha.barba:
        vello.densidad=barba
    cutis_vecinos.rostro=cutis
    # Conservar la misma base en la unión de los dos atlas.
    import piel_geo
    union=piel_geo.union
    def continua(res,original,mapa,oz,paso,barba):
        base=retrato.rgb(ficha.piel)*[1.,1.01,1.018]
        union(res,base+np.clip(original-base,-12,12)*.27,mapa,oz,paso,barba)
    piel_geo.union=continua
    retrato.piel()
    retrato.dorso()
    if ficha.barba:antebrazo()
