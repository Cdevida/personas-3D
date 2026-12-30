"""Muestras fijas antes y después. Coordenadas relativas al ancho de cada vista."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np,sys
from pathlib import Path
raiz=Path('Registro/remate-fila')
def muestras(n,etapa):
    a=n=='Almudena'
    pos=[[(213,159),(137,243),(173,404)],[(205,106),(145,176),(178,276)],[(119,57),(83,103),(104,162)]] if a else [[(188,140),(137,242),(171,414)],[(184,97),(145,172),(175,289)],[(107,56),(84,101),(102,169)]]
    imgs=[Image.open('Personajes/'+n+'/fotos/03-cara-frente.png'),Image.open(raiz/(n+'-'+etapa+'.png')),Image.open(raiz/(n+'-'+etapa+'.jpg')).crop((0,618,600,1218))]
    rgb=[];puntos=[]
    for im,p,w,k in zip(imgs,pos,[360,360,210],[7,5,3]):
        cajas=[tuple(round(t*im.width/w) for t in (x-k,y-k,x+k,y+k)) for x,y in p]
        rgb.append([np.array(im.crop(c).convert('RGB')).mean((0,1)) for c in cajas]);puntos.append(cajas)
    return np.array(rgb),imgs,puntos
if __name__=='__main__':
    for n in sys.argv[2:]:
        v,_,_=muestras(n,sys.argv[1])
        print(n,v.round(1), 'errores', (v[1:]-v[0]).round(1))
