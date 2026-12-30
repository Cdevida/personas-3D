"""Pares a escala uniforme, sin estirar la fotografía."""
from PIL import Image,ImageOps
from pathlib import Path
from fichero import ficha,carpeta
p=Path(carpeta)
def par(vista,numero,x,y=.5,h=1):
    ref=Image.open(next((p/'fotos').glob(numero+'*.png'))).convert('RGB')
    modelo=Image.open(p/'datos'/('calle-'+vista+'.png')).convert('RGB')
    alto=h*ref.height
    ancho=alto*modelo.width/modelo.height
    iz=max(0,min(ref.width-ancho,x*ref.width-ancho/2))
    ar=max(0,min(ref.height-alto,y*ref.height-alto/2))
    ref=ref.crop((round(iz),round(ar),round(iz+ancho),round(ar+alto)))
    panel=Image.new('RGB',(modelo.width*2,modelo.height))
    panel.paste(ImageOps.fit(ref,modelo.size))
    panel.paste(modelo,(modelo.width,0))
    panel.save(p/'laminas'/('calle-'+vista+'.png'))
ella=ficha.sexo=='M'
for n,x in zip(['frente','espalda','lado'],[.185,.50,.806] if ella else [.187,.50,.81]):par(n,'01',x)
par('tres','02',.25)
par('cara','03',.5)
if getattr(ficha,'rinonera',not ella):par('sin-frente','01',.187)
if getattr(ficha,'rinonera',not ella):par('sin-espalda','01',.50)
for n,x in [('torso',.25),('dorso',.75)]:par(n,'07',x,.334,.655)
