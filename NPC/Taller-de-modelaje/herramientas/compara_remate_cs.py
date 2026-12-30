"""Láminas de control con la foto aprobada y las dos tomas equivalentes del visor."""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
fuente=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25)
def recorte(im,caja):
    return im.crop(tuple(round(a*b) for a,b in zip(caja,im.size*2)))
for nombre in ('Sebastian','Covadonga'):
    p=Path('Personajes',nombre)
    d=p/'laminas'
    def foto(numero):return Image.open(next((p/'fotos').glob(numero+'-*.png')))
    vistas=[Image.open(d/('remate-'+s+'.jpg')) for s in ('antes','despues')]
    filas=[(foto('03'),2,0),(recorte(foto('03'),(.11,.38,.89,1)),1,0)]
    if nombre=='Sebastian':
        filas+=[(recorte(foto('04'),(.5,0,1,1)),3,0),(recorte(foto('04'),(0,0,.5,1)),1,1)]
    else:
        filas+=[(recorte(foto('02'),(.575,0,.765,.28)),2,2)]
    hoja=Image.new('RGB',(1800,64+600*len(filas)+170),(32,35,41))
    rotulo=ImageDraw.Draw(hoja)
    for i,t in enumerate(('Foto de referencia','Antes','Después')):
        rotulo.text((600*i+24,16),t,font=fuente,fill='white')
    for j,(f,x,y) in enumerate(filas):
        alto=64+j*600
        f.thumbnail((600,596))
        hoja.paste(f,((600-f.width)//2,alto+(600-f.height)//2))
        for i,v in enumerate(vistas):
            toma=v.crop((x*600,y*622,x*600+600,y*622+596))
            hoja.paste(toma,(600+i*600,alto))
    rotulo.text((24,hoja.height-105),'Cabeza a 120 píxeles',font=fuente,fill='white')
    for i,v in enumerate(vistas):
        mini=v.crop((1320,97,1680,577)).resize((90,120),Image.Resampling.LANCZOS)
        hoja.paste(mini,(855+600*i,hoja.height-143))
    hoja.save(d/'foto-antes-despues.jpg',quality=96,subsampling=0)
