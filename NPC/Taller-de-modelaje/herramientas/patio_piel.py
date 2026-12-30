"""Pigmento único. Conservar la textura fina, descartar las compensaciones de luz del estudio."""
from fichero import SAL,ficha as f
from PIL import Image,ImageFilter
import numpy as np
from pathlib import Path
d=Path(SAL)
def paso(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
oz=float(np.load(d/'anatomia.npz')['oz'])
for nombre in ['cuerpo','cabeza']:
    im=Image.open(d/('piel_'+nombre+'.png')).convert('RGB')
    base=np.array(im,dtype='f')
    detalle=base-np.asarray(im.filter(ImageFilter.GaussianBlur(12)))
    mapa=np.load(d/('mapa.npy' if nombre=='cabeza' else 'brazo.npy'),mmap_mode='r')[::-1]
    out=np.empty_like(base)
    for i in range(0,len(base),128):
        m=slice(i,i+128)
        x,y,z=np.nan_to_num(mapa[m]).transpose(2,0,1)
        c=f.pigmento+np.clip(detalle[m],-35,31)*.92
        if nombre=='cabeza':
            z-=oz
            a=abs(x)
            delante=paso(-.065,-.123,y)
            def zona(u,h,r,s):
                return np.exp(-((a-u)/r)**2-((z-h)/s)**2)*delante
            rubor=zona(.044,-.035,.037,.036)+.68*zona(0,-.038,.017,.024)+paso(.067,.084,a)*paso(-.09,-.04,y)
            c+=rubor[...,None]*[5,-3,-3]-zona(.033,-.006,.023,.013)[...,None]*[18,16,12]
            # Conservar labios, cejas y la raíz sombreada bajo las láminas.
            az=np.abs(np.degrees(np.arctan2(x,f.craneo-y)))
            el=np.degrees(np.arctan2(z-.012,np.hypot(x,y-f.craneo)))
            borde=np.interp(az,[0,20,36,49,60,67,76,88,102,115,130,155,180],f.linea)
            pelo=paso(-5,8,el-borde)*paso(-.087,-.048,z)
            if f.barba:
                nuca=paso(105,144,az)*paso(-.064,-.035,z)*paso(-.016,.015,y)
                c+=nuca[...,None]*([57,51,50]-c)
            labios=paso(.045,.026,a)*paso(.024,.009,abs(z+(.069 if f.barba else .063)))*delante
            ceja=paso(.02,.007,abs(z-.016))*paso(.066,.049,a)*delante
            peso=np.maximum(pelo,np.maximum(labios,ceja)*paso(155,74,base[m].mean(2)))
            c+=(base[m]-c)*peso[...,None]
        else:
            valido=np.isfinite(mapa[m,...,0])
            c+=(paso(.005,.023,y)*paso(.05,-.01,z)*valido)[...,None]*[16,21,19]
            c-=(np.exp(-((z+.083)/.035)**2)*valido)[...,None]*[6,11,10]
        out[m]=c
    im=Image.fromarray(out.clip(0,255).astype('uint8'))
    for t in (4096,2048,1024,512):
        copia=im.copy()
        copia.thumbnail((t,t),Image.Resampling.LANCZOS)
        copia.save(d/f'tex_{t}/piel_{nombre}.jpg',quality=95,subsampling=0)
