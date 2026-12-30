"""Comparación sin invertir las vistas. Centros de las fotos en fracciones del ancho."""
from PIL import Image,ImageDraw,ImageFont
from fichero import carpeta,ficha
ruta=carpeta+'/laminas/'
antes,despues=[Image.open(ruta+k+'.jpg') for k in ('torso-antes','torso')]
hoja=Image.new('RGB',(1806,1866),'#20252a')
d=ImageDraw.Draw(hoja)
fuente=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',29)
for i,n in enumerate(['Foto · '+carpeta.split('/')[-1],'Antes','Después']):
    d.text((300+603*i,30),n,'white',font=fuente,anchor='mm')
for i,c in enumerate(ficha.centros_torso):
    foto=Image.open(carpeta+'/fotos/'+('02-cuerpo-34' if i==1 else '01-cuerpo')+'.png')
    x=c*foto.width
    y=.275*foto.height
    r=.2*foto.height
    fila=60+i*603
    hoja.paste(foto.crop((x-r,y-r,x+r,y+r)).resize((600,600),Image.Resampling.LANCZOS),(0,fila))
    for j,img in enumerate([antes,despues]):
        hoja.paste(img.crop((i*602,0,i*602+600,600)),(603*(j+1),fila))
hoja.save(ruta+'comparativa-torso.jpg',quality=96,subsampling=0)
