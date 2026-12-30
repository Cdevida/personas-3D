"""Traslación pura por la punta de la nariz. El ancho se mide sobre la arcilla."""
from cotas import *
d=raiz/'datos'
a,b=par('perfil')
def punta(im):
    x=limites(im,True)[0] if im is a else (np.array(im.convert('L'))>138).argmax(1)
    y=405+np.argmin(x[405:485])
    return complex(x[y],np.mean(np.where((x<=x[y]+1)&(abs(np.arange(len(x))-y)<13))[0]))
p,q=punta(a),punta(b)
print('Nariz de perfil en foto y arcilla',p,q)
m=transforma(b,1,p-q)
mezcla=Image.blend(a,m,.5)
mezcla.save(d/'gris-04.png')
mezcla.save(destino/'encima-04.png')
for i,n in enumerate(('frente','oblicua','perfil')):
    a,b=par(n)
    b.save(d/('gris-'+n+'.png'))
    if i!=1:
        num='03' if not i else '04'
        Image.open(d/('gris-'+num+'.png')).convert('L').save(d/('gris-'+num+'.png'))
        Image.open(d/('gris-'+num+'.png')).save(destino/('encima-'+num+'.png'))
