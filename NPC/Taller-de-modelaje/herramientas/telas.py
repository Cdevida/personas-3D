"""Texturas propias: punto piqué, sarga, cuero, bordados y emblema (diseño propio, no el escudo oficial)."""
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from math import pi,sin,cos
S=sys.argv[1];F='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def normal(h,k):
    dy=(np.roll(h,-1,0)-np.roll(h,1,0))/2;dx=(np.roll(h,-1,1)-np.roll(h,1,1))/2;n=np.stack([-dx*k,dy*k,np.ones_like(h)],2);n/=np.linalg.norm(n,axis=2,keepdims=True);return Image.fromarray(((n*.5+.5)*255).round().astype('u1'))
def suave(h,s):
    f=np.fft.fft2(h);a=np.fft.fftfreq(h.shape[0])[:,None];b=np.fft.fftfreq(h.shape[1])[None];return np.real(np.fft.ifft2(f*np.exp(-2*(pi*s)**2*(a*a+b*b))))
r=np.random.default_rng(5);N=1024;y,x=np.mgrid[:N,:N]
def ruido(s):h=suave(r.normal(0,1,(N,N)),s);return h/h.std()
# Piqué: celdillas de punto en damero. Una repetición, 5 cm.
from fichero import base
import shutil
for n in ("pique_c","pique_n","sarga_c","sarga_n","cuero_n","nailon_n"):shutil.copyfile(base+"/datos/"+n+".png",S+n+".png")
# --- Bordados, 2048 x 2048. Rejilla: pecho, espalda, escudo de manga, placa.
Z=Image.new('RGBA',(2048,2048),(0,0,0,0));d=ImageDraw.Draw(Z);oro=(214,164,62,255);oro2=(150,103,30,255);bl=(236,237,235,255);ro=(186,20,28,255);am=(246,186,20,255);ne=(13,17,30,255)
def letras(t,cx,cy,w,h,col,esp=0):
    f=ImageFont.truetype(F,300);b=f.getbbox(t);m=Image.new('L',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(m).text((10-b[0],10-b[1]),t,font=f,fill=255);m=m.crop(m.getbbox()).resize((w,h),Image.LANCZOS);Z.paste(Image.new('RGBA',(w,h),col),(cx-w//2,cy-h//2),m)
def bandera(x0,y0,w,h):d.rectangle((x0,y0,x0+w,y0+h),ro);d.rectangle((x0,y0+h//4,x0+w,y0+h-h//4),am)
oro=(255,209,59,255)
for cx,cy,w,h in [(333,142,630,99),(575,527,1080,174)]:
    letras('GUARDIA',cx,cy-int(h*.60),w,h,oro)
    letras('CIVIL',cx,cy+int(h*.60),int(w*.61),h,oro)
bandera(70,915,680,440)
for i in range(8):
    a=pi*i/4
    def radio(t,r):return (1650+r*sin(t),460-r*cos(t))
    for signo,color in [(1,oro),(-1,(214,154,38,255))]:
        d.polygon([(1650,460),radio(a,257),radio(a+signo*pi/8,97)],color)
d.ellipse((1618,428,1682,492),fill=(255,230,142,255))
from fichero import ficha
if getattr(ficha,'suap',False):
    Z=Image.new('RGBA',(2048,2048))
    d=ImageDraw.Draw(Z)
    azul=(20,38,78,255)
    letras('SUAP',400,150,740,241,azul)
    letras('SUAP',1442,800,964,275,azul)
    letras('URGENCIAS',1442,1065,1140,181,azul)
    for ang in (0,pi/3,-pi/3):
        d.polygon([(1442+x*cos(ang)-y*sin(ang),340+y*cos(ang)+x*sin(ang)) for x,y in [(-104,-292),(104,-292),(104,292),(-104,292)]],azul)
    d.line((1442,104,1442,579),bl,15)
    d.ellipse((1427,93,1457,123),bl)
    d.line([(1442+(56-i*.09)*sin(i*.042),163+i) for i in range(368)],bl,14)
    d.ellipse((1429,151,1467,172),bl)
    d.rectangle((10,410,770,920),ro)
    for y,n in [(564,4),(767,3)]:
        for i in range(n):
            x=390+(i-(n-1)/2)*176
            d.polygon([(x+sin(j*pi/5)*[77,32][j%2],y-cos(j*pi/5)*[77,32][j%2]) for j in range(10)],bl)
A=np.asarray(Z).astype(float);al=A[...,3]/255;yy,xx=np.mgrid[:2048,:2048];L=A[...,:3].mean(2)/255
hi=.5+.5*np.sin(2*pi*(xx*.9+yy*.35)/7.);co=A[...,:3]*(.86+.16*hi[...,None])*(1+.03*r.normal(0,1,(2048,2048,1)));co[al<.02]=[13,17,30]
# Los bordes transparentes heredan el color vecino para que no salga cerco.
im=Image.fromarray(np.dstack([np.clip(co,0,255),A[...,3]]).astype('u1'),'RGBA');base=im.copy()
for s in(3,9,27):
    b=im.convert('RGBa').filter(ImageFilter.GaussianBlur(s)).convert('RGBA');q=np.asarray(base).copy();bb=np.asarray(b);m=(q[...,3]<8)&(bb[...,3]>0)&(np.abs(q[...,:3].astype(int)-[13,17,30]).sum(2)<3);q[m,:3]=bb[m,:3];base=Image.fromarray(q,'RGBA')
base.save(S+'bordado.png');h=suave(al,2.)*2.2+.35*suave(hi*al,.6)+.6*suave(L*al,1.6);normal(h,3.).save(S+'bordado_n.png')
