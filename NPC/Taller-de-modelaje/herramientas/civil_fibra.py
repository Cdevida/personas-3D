"""Trama a escala del patrón, repetible en ambas direcciones."""
from fichero import SAL,ficha
from PIL import Image
import numpy as np
r=np.random.default_rng(59)
y,x=np.indices((512,512))
def ruido(n):
    a=r.normal(0,1,(n,n)).astype('f')
    return np.asarray(Image.fromarray(np.tile(a,(3,3))).resize((1536,1536),Image.Resampling.BICUBIC))[512:1024,512:1024]
if ficha.sexo=='M':
    a=186+10*ruido(5)+12*ruido(27)+14*ruido(109)+r.normal(0,10,x.shape)
else:
    a=212+5*ruido(15)+8*ruido(56)+12*np.cos((x+y)*np.pi/4)+r.normal(0,19,x.shape)
for tam in [512,1024,2048,4096]:
    Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGB').save(SAL+'tex_'+str(tam)+'/fibra.jpg',quality=94)
