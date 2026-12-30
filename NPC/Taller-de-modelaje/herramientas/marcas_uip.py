"""Inscripciones de tela y vinilo con margen de costura."""
from PIL import Image,ImageDraw,ImageFont
from fichero import SAL,ficha
for k,t in [('policia','POLICÍA'),("unidad","GEO" if ficha.oficio=="GEO" else "UIP"),('estrellas','')]:
    im=Image.new('RGB',(1024,320),(31,32,39))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((5,5,1018,314),12,outline=(68,70,76),width=5)
    if t:
        f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',207 if k=='policia' else 300)
        b=d.textbbox((0,0),t,font=f)
        d.text(((1024-b[2]-b[0])/2,(320-b[3]-b[1])/2),t,font=f,fill=(239,240,240))
    else:
        import math
        for x in [206,512,818]:
            d.polygon([(x+r*math.sin(i*math.pi/5),160-r*math.cos(i*math.pi/5)) for i,r in enumerate([138,61]*5)],fill=(246,189,60))
    for n in (512,1024,2048,4096):
        w=min(1024,n//2)
        im.resize((w,w*5//16),Image.Resampling.LANCZOS).save(f'{SAL}tex_{n}/{k}.png')

# Acabados físicos con grano común y desgaste irregular solo en los cantos.
import numpy as np
rng=np.random.default_rng(358)
def guarda(im,nombre):
    for n in (512,1024,2048,4096):
        w=min(1024,n)
        im.resize((w,w),Image.Resampling.LANCZOS).save(f'{SAL}tex_{n}/{nombre}.png')
y,x=np.indices((1024,1024),dtype=np.float32)
def mono(v):return Image.fromarray(np.clip(v,0,255).astype('uint8'),'L').convert('RGB')
def ruido(n):
    return np.asarray(Image.fromarray(rng.normal(size=(n,n)).astype('f')).resize((1024,1024),Image.Resampling.BICUBIC))
grano=ruido(1024)
onda=np.sin((x+y)*np.pi/2)*np.cos((x-y)*np.pi/4)
guarda(mono(188+12*grano+27*onda+8*ruido(128)+6*ruido(20)),'trama_uip')
guarda(mono(180+24*grano+13*ruido(286)+9*ruido(22)),'molde_uip')
d=np.minimum.reduce([x,y,1023-x,1023-y])
marca=np.maximum(0,1-d/17)*(48+26*ruido(45)+14*grano)
costura=(abs(d-32)<3)*np.where((x+y)%23>8,54,-38)
guarda(mono(141+marca+costura+14*grano+10*ruido(148)+6*ruido(26)+10*onda),'faja_uip')
im=Image.new('RGBA',(768,2048),(194,213,225,17))
dib=ImageDraw.Draw(im)
for i in range(1070):
    u,v=rng.integers([768,2048])
    du,dv=rng.normal(size=2)*[6,12]
    dib.line((u,v,u+du,v+dv),fill=(215,228,235,int(rng.integers(21,58))),width=1)
for n in (512,1024,2048,4096):
    h=min(n,2048)
    im.resize((h*3//8,h),Image.Resampling.LANCZOS).save(f'{SAL}tex_{n}/policarbonato.png')
