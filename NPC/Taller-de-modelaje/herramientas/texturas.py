"""Texturas de cada nivel: JPEG salvo las que llevan transparencia. python3 texturas.py (usa Pillow de Taller/py)."""
import sys,os;AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ+'/../../py')
from PIL import Image,ImageEnhance,ImageFilter
from concurrent.futures import ThreadPoolExecutor as H
Image.MAX_IMAGE_PIXELS=None
U=os.path.expanduser('~/.config/blender/5.3/extensions/.user/user_default/mpfb/data/');from fichero import SAL as D
L=[D+n+'.png' for n in 'bordado bordado_n cuero_n mechon_c mechon_f mechon_n nailon_n iris piel_cabeza piel_cabeza_n piel_cuerpo piel_cuerpo_n pique_c pique_n sarga_c sarga_n'.split()]+[U+'eyelashes/eyelashes02/eyelashes02.png',U+'teeth/teeth_base/teeth.png',U+'tongue/tongue01/tongue01_diffuse.png']
def hace(a):
    f,t=a;n=os.path.basename(f)[:-4];im=Image.open(f);al=n in('bordado','mechon_c','iris','eyelashes02');im=im.convert('RGBA' if al else 'RGB');lim={4096:4096,2048:2048,1024:1024,512:512}[t]
    if n in('pique_c','pique_n','sarga_c','sarga_n','cuero_n','nailon_n','teeth','tongue01_diffuse','iris'):lim=min(lim,1024)//(1 if t>=1024 else 2)
    if n in('piel_cuerpo','piel_cuerpo_n') and t==2048:lim=2048
    
    if n=='teeth':      # marfil claro; las encías se quedan como están
        import numpy as np;a=np.asarray(im).astype(float);w=np.clip((a.min(2)/np.maximum(a.max(2),1)-.74)/.12,0,1)[...,None];im=Image.fromarray(np.clip(a*(1-w)+a*[1.46,1.42,1.33]*w,0,250).astype('uint8'))
    if n in ("piel_cabeza","piel_cuerpo"):
        from fichero import ficha
        if getattr(ficha,"peinado",None) in ("afro","platino"):
            from matices_barrio import juego
            im=juego(im,n,D,ficha)
    k=min(1,lim/max(im.size)) if t<4096 else 1
    if k<1:im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    if n in ('piel_cabeza','piel_cuerpo'):
        from fichero import ficha
        im=ImageEnhance.Color(im).enhance(.76 if ficha.sexo=='M' else .82)
        if ficha.sexo=='M' and n=='piel_cabeza':
            im=Image.blend(im,im.filter(ImageFilter.GaussianBlur(max(1,im.width/730))),.31)
    o=f'{D}tex_{t}/{n}.'+('png' if al else 'jpg');im.save(o,**({} if al else dict(quality=92 if t>=2048 else 88,subsampling=0)));return os.path.getsize(o)
for t in(4096,2048,1024,512):os.makedirs(f'{D}tex_{t}',exist_ok=True)
with H(2) as h:r=list(h.map(hace,[(f,t) for t in(4096,2048,1024,512) for f in L]))
print('MB por nivel',[round(sum(r[i*len(L):(i+1)*len(L)])/1e6,1) for i in range(4)])
