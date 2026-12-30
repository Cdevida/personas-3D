"""Pigmento de los folículos bajo el vello. Se reserva la zona de los labios."""
from fichero import SAL
import numpy as np
from PIL import Image,ImageEnhance
a=np.load(SAL+'mapa.npy',mmap_mode='r')
oz=float(np.load(SAL+'anatomia.npz')['oz'])
im=np.array(Image.open(SAL+'piel_cabeza.png').convert('RGB'))[::-1].copy()
for i in range(0,len(im),96):
    x,y,z=np.nan_to_num(a[i:i+96]).transpose(2,0,1)
    x=abs(x)
    z-=oz
    bigote=np.exp(-(x/.029)**4-((z+.061+.007*(x/.031)**2)/.0058)**4)
    menton=np.exp(-(x/.035)**4-((z+.111)/.017)**4)
    barba=(.34*bigote+.38*menton)*np.clip((-.112-y)/.022,0,1)
    c=im[i:i+96]
    c[:]=np.clip(c+(np.array([44,31,24])-c)*barba[...,None],0,255)
for t in [4096,2048,1024,512]:
    b=Image.fromarray(im[::-1])
    b.thumbnail((t,t),Image.Resampling.LANCZOS)
    b=ImageEnhance.Color(b).enhance(.84)
    b.save(SAL+f'tex_{t}/piel_cabeza.jpg',quality=92 if t>=2048 else 88,subsampling=0)
