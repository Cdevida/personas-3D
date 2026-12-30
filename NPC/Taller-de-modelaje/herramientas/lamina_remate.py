"""Reunir los mismos encuadres del visor antes y después, a tamaño original."""
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
d=Path('Registro/remate')
l=Image.new('RGB',(2220,2340),'#151c25')
p=ImageDraw.Draw(l)
def texto(x,y,t,k,c='white'):
    p.text((x,y),t,c,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',k))
for i,(n,planos) in enumerate([('Maialen',[(0,0),(2,0),(1,2),(3,3)]),('Genaro',[(3,0),(3,1),(3,2),(3,3)])]):
    y=1170*i
    texto(32,y+13,n+'    /    '+('Cubrenuca, giro, saludo y solapas' if not i else 'Rapado, patillas y barba sin casco'),33)
    for j,estado in enumerate(['antes','despues']):
        im=Image.open(d/(n+'-'+estado+'.jpg'))
        t=y+63+548*j
        texto(32,t+4,['ANTES','DESPUÉS'][j],23,'#b3c5cd' if not j else '#7ee5c9')
        for k,(fila,col) in enumerate(planos):
            x=640*col+60
            a=655*fila+133
            l.paste(im.crop((x,a,x+520,a+498)),(32+545*k,t+40))
l.save(d/'antes-despues.jpg',quality=96,subsampling=0)
