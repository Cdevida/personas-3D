"""Escala de conversación de las tres vistas libres del LOD0, sin interpolar al ampliar."""
from PIL import Image
from fichero import carpeta
from pathlib import Path
import numpy as np
l=Path(carpeta)/'laminas'
origen=Image.open(l/'visor-uip-casco.jpg').convert('RGB')
im=Image.new('RGB',(3*150,164),(111,114,119))
for i in range(3):
    vista=origen.crop((600*i,1240,600*(i+1),1840))
    pix=np.asarray(vista,dtype=float)
    cerca=np.linalg.norm(pix-pix[5,5],axis=2)>28
    ys=np.where(cerca[:,180:420].sum(1)>9)[0]
    ini=int(ys[0])
    # La barbilla se estima a partir de la altura de la cabeza en la vista frontal.
    if not i:
        barbilla=np.argmin(pix[532:597,270:330].mean((1,2)))+532
        escala=120/max(1,barbilla-ini)
    fondo=Image.new("RGB",(600,760),vista.getpixel((4,4)))
    fondo.paste(vista)
    trozo=fondo.resize((round(600*escala),round(760*escala)),Image.Resampling.LANCZOS)
    im.paste(trozo.crop((trozo.width//2-75,round(ini*escala)-12,trozo.width//2+75,round(ini*escala)+152)),(150*i,0))
im.save(l/'pelo-120.png')
