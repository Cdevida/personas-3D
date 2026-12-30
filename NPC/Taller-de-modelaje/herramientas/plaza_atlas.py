"""Texturas del recogido y de la melena. El tono viaja en el PNG."""
from pathlib import Path
from PIL import Image,ImageDraw
from fichero import SAL,ficha
import melena_lisa as l
import numpy as np
l.registro=Path(SAL)
ella=ficha.sexo=='M'
if ella:l.atlas(('#39291f','#674b3c','#92745b','#beb9af'),(.12,.42,.76))
else:l.atlas(('#1e120c','#432c20','#714831','#897568'),(0,0,.005))
a=Image.open(SAL+'liso.png')
for t in (4096,2048,1024,512):
    d=Path(SAL)/f'tex_{t}'
    m=min(2048,t)
    a.resize((m,m),Image.Resampling.LANCZOS).save(d/'mechon_c.png')
    if ella:
        f=Image.open(d/'fibra.jpg').convert('RGB')
        f=Image.fromarray(np.uint8(np.array(f)*[.79,.396,.285]))
        p=ImageDraw.Draw(f)
        r=np.random.default_rng(98)
        for i in range(6):
            for j in range(6):
                x,y=(np.array([i,j])+r.uniform(.28,.72,2))*512/6
                for ang in np.arange(5)*1.257+r.random():
                    u,v=x+9*np.sin(ang),y+9*np.cos(ang)
                    p.ellipse((u-5,v-5,u+5,v+5),(241,222,187))
                p.ellipse((x-3,y-3,x+3,y+3),(87,55,36))
        f.save(d/'flores.jpg',quality=95)
