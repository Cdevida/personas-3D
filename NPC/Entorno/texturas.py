"""Mapas periódicos en sRGB y datos lineales de superficie."""
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos
azar=np.random.default_rng(128)
def ruido(k,j=None):
    return map_coordinates(azar.normal(size=(k,j or k)),[v*k,u*(j or k)],mode='grid-wrap',order=1)
def guardar(nombre,a):
    im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    im.save('Temporal/'+nombre,quality=95,subsampling=0)
for tipo,base in [('Baldosa',[185,171,150]),('Revoco',[241,230,206]),('Asfalto',[77,76,77]),('Hierro',[198,200,196]),('Madera',[163,101,58]),('Corteza',[105,87,68]),('Piedra',[191,178,154]),('Hoja',[94,139,49])]:
    n=1024 if tipo=='Baldosa' else 512
    v,u=np.indices((n,n))/n
    grano=azar.normal(size=u.shape)
    manchas=ruido(5)*.6+ruido(17)*.4+ruido(65)*.3
    tono=manchas*10+grano*6
    h=tono*.016
    r=186+tono
    if tipo=='Baldosa':
        x,y=u*12,v*12
        a,b=abs(x%1-.5),abs(y%1-.5)
        junta=np.clip((np.maximum(a,b)-.474)*44,0,1)
        dibujo=np.clip((.012-abs(np.hypot(a-.25,b-.25)-.25))*120,0,1)
        tono+=azar.normal(size=(12,12))[y.astype(int),x.astype(int)]*9-junta*72-dibujo*16
        h+=-junta*1.6-dibujo*.42
    if tipo=='Revoco':
        roto=(ruido(9)+ruido(43)*.45+grano*.19>1.92)
        tono-=roto*63+np.maximum(0,ruido(4,48))*8
        h-=roto*1.3
    if tipo=='Asfalto':
        tono+=grano*13+ruido(260)*12
        h=tono*.018
    if tipo=='Hierro':
        picado=(manchas+grano*.4>1.65)
        tono+=picado*42
        h=h*.4-picado*.45
        r=115+manchas*27+picado*70
    if tipo in ('Madera','Corteza'):
        fibra=ruido(140,5)+.6*ruido(380,9)+np.sin(v*314+ruido(10,4)*2)
        if tipo=='Corteza': fibra=fibra.T
        tono+=fibra*13
        h+=fibra*(.11 if tipo=='Madera' else .45)
    color=base+tono[...,None]
    if tipo=='Hoja':
        # Ramillete calado con nervios y hojas lanceoladas
        alfa=u*0
        h=u*0
        for i in range(13):
            ang=1.57 if i==12 else (.43+i*.045 if i%2 else 2.71-i*.045)
            x=u-.5
            y=1-v-(.03+.056*i)
            l=x*cos(ang)+y*sin(ang)
            t=x*sin(ang)-y*cos(ang)
            ancho=.078*np.sin(np.pi*np.clip(l/(.43-.012*i),0,1))**.84
            dentro=abs(t)<ancho
            nervio=(abs(t)<.003)|(abs((l-abs(t)*.65)%.047-.023)<.0015)
            tono[dentro]=(grano*4+azar.normal()*15+33*nervio-abs(t)*285+l*74)[dentro]
            h[dentro]=(ancho*35-abs(t)*25+nervio*.45)[dentro]
            alfa[dentro]=255
        alfa[(abs(u-.5)<.007)&(v>.27)]=255
        color=np.dstack((base+tono[...,None],alfa))
    guardar(tipo+('.png' if tipo=='Hoja' else '.jpg'),color)
    dy,dx=np.gradient(gaussian_filter(h,.58))
    normal=np.dstack((-dx,dy,np.ones_like(h)))
    guardar(tipo+'N.jpg',128+127*normal/np.linalg.norm(normal,axis=2,keepdims=True))
    guardar(tipo+'R.jpg',r)
def cartel(nombre,w,h,fondo):
    global im,d
    im=Image.new('RGB',(w,h),fondo)
    d=ImageDraw.Draw(im)
def letra(x,y,t,k,c='ivory',fuente='Serif-Bold'):
    d.text((x,y),t,c,ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+fuente+'.ttf',k),anchor='mm')
def fin(n): im.save('Temporal/'+n+'.png')
for i,(t,c) in enumerate([('CAFÉ   DEL   AZAHAR','#20433f'),('L I B R E R Í A','#762e24'),('P R E N S A','#164241'),('  7    ·    Plaza del Sol','#20394a')]):
    cartel('',1024,136,c)
    d.rectangle((6,6,1017,129),outline='#dfbf81',width=3)
    letra(512,68,t,77,'#ffe7b0')
    fin('Rótulo'+str(i))
cartel('',512,512,'#154b9c')
d.rectangle((6,6,506,506),outline='white',width=10)
d.polygon([(256,38),(43,442),(469,442)],fill='white')
for x in range(107,405,63): d.polygon([(x,425),(x+40,425),(x+40,390),(x+15,390)],fill='black')
d.ellipse((246,151,284,190),fill='black')
for p in [[(264,194),(240,276),(203,371)],[(241,275),(295,318),(306,371)],[(259,208),(213,236),(198,280)],[(258,208),(282,255),(321,270)]]: d.line(p,'black',23)
fin('Paso')
cartel('',840,640,'#ddd4b8')
for j in range(4):
    for i in range(7):
        x,y=i*120,j*160
        c=azar.choice(['#ac3725','#125a69','#e59a32','#353538','#4b7657'])
        d.rectangle((x,y,x+115,y+155),fill=azar.choice(['#fff9de',c,'#dbccc3']))
        d.rectangle((x,y,x+115,y+34),fill=c)
        letra(x+58,y+16,azar.choice(['DÍA','Viaje','Arte','Sur','HOY']),23)
        d.rectangle((x+8,y+40,x+107,y+107),fill='#8abacc')
        d.ellipse((x+64,y+45,x+89,y+70),fill='#ffe3ac')
        d.polygon([(x+8,y+107),(x+44,y+57),(x+107,y+107)],fill=c)
        if (j*7+i)%3==1:
            d.rectangle((x+8,y+40,x+107,y+107),fill='#e8a855')
            d.ellipse((x+25,y+47,x+87,y+104),fill=c)
            letra(x+56,y+77,'24',26)
        if (j*7+i)%3==2:
            d.rectangle((x+8,y+40,x+107,y+107),fill=c)
            for k in range(6):
                d.rectangle((x+15+14*k,y+int(azar.integers(48,88)),x+25+14*k,y+102),fill='#ded7bd')
        for k in range(5): d.line((x+8,y+116+k*7,x+99,y+116+k*7),'#423939',2)
fin('Revistas')
