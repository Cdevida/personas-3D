"""Comparación de la línea frontal y los arcos, sin alterar la escala del render."""
from cotas import *
from compara import compara
import sys
compara('frente','03-cara-frente')
a,b=par('frente')
caja=(0,0,1086,700)
prueba=Image.new('RGB',(2172,700))
prueba.paste(a.crop(caja))
prueba.paste(b.crop(caja),(1086,0))
prueba.save(destino/'prueba-pelo-cejas.png')
if 'prueba' not in sys.argv:
    for i,n in enumerate(['nuca','lado','arriba']):
        if getattr(ficha,"patio",False) or ficha.peinado in ("afro","platino"):
            x,y=[(0,0),(627,0),(0,627)][i]
            caja=(x,y,x+627,y+627)
        elif ficha.barba:caja=(724*i,0,724*i+724,724)
        else:
            x,y=[(0,0),(610,0),(0,645)][i]
            caja=(x,y,x+610,y+644)
        compara(n,'05-pelo',caja)
p,q=pupilas(a),pupilas(b)
k=(p[1]-p[0])/(q[1]-q[0])
b=transforma(b,k,p.mean()-k*q.mean())
def linea(im):
    l=np.array(im.convert('L'),float)
    y=int(p.mean().imag)-142
    return np.array([y-np.argmax(np.median(l[y:80:-1,i-8:i+9],axis=1)<105) for i in (round(p.mean().real)+np.array([-140,-85,-40,0,40,85,140]))])
u,v=linea(a),linea(b)
texto=f'Nacimiento en siete columnas. Foto {u}, modelo {v}, diferencia {v-u}'
print(texto)
(raiz/'datos/nacimiento.txt').write_text(texto+'\n')
