"""Registro ortográfico con escala única desde la planta hasta la coronilla."""
from cotas import *
d=raiz/'datos'
foto=Image.open(raiz/'fotos/01-cuerpo.png').convert('RGB')
hombre=ficha.sexo=='H'
pares=[]
for i,n in enumerate(('cuerpo','costado')):
    centro=(295,1249) if hombre else (297,1254)
    ancho=530
    a=Image.new("RGB",(530,1024),foto.getpixel((1,1)))
    a.paste(foto,(265-centro[i],0))
    b=Image.open(d/(n+'.png')).convert('RGB')
    b.save(d/('gris-'+n+'.png'))
    alto=973 if hombre else 958
    k=alto*1.045/b.height
    y=round((998 if hombre else 1004)-alto*(.505+1.045/2))
    t=Image.new('RGB',a.size,b.getpixel((1,1)))
    t.paste(b.resize((round(b.width*k),round(b.height*k))),(round(265-b.width*k/2),y))
    pares.extend([a,Image.blend(a,t,.5),t])
l=Image.new('RGB',(1590,2048))
for i,a in enumerate(pares):l.paste(a,(530*(i%3),1024*(i//3)))
l.convert("L").save(destino/'encima-01.png')
g=Image.new('L',(2406,1800),110)
for n,x,y,w in [('frente',0,0,1086),('oblicua',120,950,850),('cuerpo',1086,0,660),('costado',1746,0,660)]:
    a=Image.open(d/(n+'.png')).convert('L')
    if n=='frente':a=a.crop((0,100,1086,1050))
    g.paste(a.resize((w,round(a.height*w/a.width))),(x,y))
g.save(destino/'gris.png')
# Traslación por el saliente nasal sin reescalar el perfil.
a,b=par('perfil')
y=427 if hombre else 382
x=173 if hombre else 151
mascara=np.array(b.convert('L'))>135
izq=mascara.argmax(1)
j=y-55+izq[y-55:y+55].argmin()
m=transforma(b,1,complex(x-izq[j],y-j))
Image.blend(a,m,.5).convert('L').save(d/'gris-04.png')
Image.open(d/'gris-03.png').convert('L').save(d/'gris-03.png')
for i in ('03','04'):
    (destino/('encima-'+i+'.png')).write_bytes((d/('gris-'+i+'.png')).read_bytes())
from ancho_mirlo import mide
mide(d,hombre)
