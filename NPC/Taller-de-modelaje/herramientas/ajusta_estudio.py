"""Registro óptico en arcilla y en la escena terminada."""
from cotas import *
from fichero import ficha
from compara import compara
import sys
if 'previo' in sys.argv:
    for nombre,foto,caja in [('frente',getattr(ficha,'frontal','03-cara-frente'),None),('perfil','04-cara-perfil',(887,0,1774,887))]:
        compara(nombre,foto,caja)
frente()
def ojo(im):
    a=np.asarray(im.convert('L'),float)
    y,x=np.mgrid[333:405,194:310]
    # El iris de canto queda entre la sombra del párpado y la esclerótica.
    l=a[y,x].copy()
    l[np.abs(y-getattr(ficha,"altura_iris",358))>21]=255
    if getattr(ficha,"gafas",False):l[(x<259)|(y<346)|(y>368)]=255
    w=np.maximum((np.percentile(l[l<255],16) if getattr(ficha,"gafas",False) else np.percentile(l,4))-l,0)*np.exp(-((y-getattr(ficha,"altura_iris",358))/11)**2)
    return complex((x*w).sum(),(y*w).sum())/w.sum()
f,m=par('perfil')
p,q=ojo(f),ojo(m)
print('Ojo lateral',p,q)
m=transforma(m,1,p-q)
Image.blend(f,m,.5).save(destino/'encima-04.png')
for im in (f,m):
    a=np.asarray(im,dtype=float)
    mascara=(a[:,:,0]-a[:,:,2]>18) if im is f or a[460,400,0]-a[460,400,2]>15 else a[:,:,0]>146
    borde=mascara.argmax(1)
    print('Perfil frente, nariz, labios y mentón',*[int(borde[i:j].min()) for i,j in [(250,315),(410,490),(510,585),(600,644)]])
