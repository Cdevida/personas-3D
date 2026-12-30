from PIL import Image
import sys,numpy as np
from pathlib import Path
p=Path('Personajes/Yeray')
r=Path('Registro/cara-yeray')
frente=Image.open(p/'fotos/03-cara-frente.png')
brazo=Image.open(p/'fotos/01-cuerpo.png')
vista=Image.open(r/(sys.argv[1]+'.jpg'))
cuerpo=Image.open(p/'laminas/calle-cuerpo.jpg')
def mide(im,x,y,k):
    c=np.asarray(im.crop((x-k,y-k,x+k,y+k)).convert('RGB')).mean((0,1))
    return np.r_[c,1-min(c)/max(c)]
for i,(n,x,y) in enumerate([('Frente',548,396),('Mejilla D',423,587),('Mejilla I',673,587),('Mandíbula D',399,729),('Mandíbula I',702,729),('Bajo pómulo',428,654),('Cuello',548,939),('Antebrazo',158,445)]):
    a=mide(frente,x,y,20) if i<7 else mide(brazo,x,y,9)
    u,v=round(480+(x-551)*1.12),round(497+(y-496)*1.12)
    if i==6:u,v=632,927
    if i==7:u,v=182,441
    b=mide(vista,u,v,22) if i<7 else mide(cuerpo,u,v,9)
    print(n,(x,y),(u,v),*[('%.1f %.1f %.1f %.3f'%tuple(c)) for c in (a,b,b-a)],sep=' | ')
