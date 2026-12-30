"""Lectura sRGB de Estudio. Este control no modifica ninguna textura."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np,sys
n=sys.argv[1]
p=Path('Personajes',n)
l=p/'laminas'
h=n=='Beltran'
referencia=[(628,321),(487,604),(762,606),(439,746),(810,747),(467,660),(615,1066),(281,221)] if h else [(630,369),(480,687),(792,694),(436,810),(833,819),(467,745),(640,1131),(279,218)]
visor=Image.open(l/'visor-color.jpg')
foto=Image.open(p/'fotos/03-cara-frente.png')
brazo=Image.open(p/'fotos/06-manos.png')
zonas=['Frente','Mejilla derecha','Mejilla izquierda','Mandíbula derecha','Mandíbula izquierda','Bajo el pómulo','Cuello','Antebrazo']
def muestra(im,pos,r):
    x,y=pos
    rec=im.crop((x-r,y-r,x+r,y+r))
    rgb=np.asarray(rec).mean((0,1))
    return rec,rgb,1-rgb.min()/rgb.max()
def mide(puntos):
    tabla=Image.new('RGB',(1410,886),'#20262c')
    dibujo=ImageDraw.Draw(tabla)
    letra=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',23)
    def escribe(x,y,t,color='#ecf1f5'):dibujo.text((x,y),t,font=letra,fill=color)
    for x,t in zip([22,314,620,930,1130],[n+' · Estudio','Foto · sRGB','Visor · sRGB','Δ máximo','Δ saturación']):escribe(x,20,t)
    informe=[]
    for i,(a,b) in enumerate(zip(referencia,puntos)):
        f,c,s=muestra(foto if i<7 else brazo,a,20)
        v,d,u=muestra(visor,b,10 if i<7 else 18)
        y=76+99*i
        escribe(22,y+21,zonas[i])
        for x,rec,rgb in [(300,f,c),(606,v,d)]:
            tabla.paste(rec.resize((77,77)),(x,y))
            escribe(x+96,y+21,'  '.join(map(str,rgb.round().astype(int))))
        error=max(abs(c-d))
        ds=abs(s-u)
        for x,num,lim,txt in [(930,error,12,f'{error:.1f}'),(1130,ds,.06,f'{ds:.3f}')]:
            escribe(x,y+21,txt,'#79d7b6' if num<=lim else '#ffae80')
        informe.append(f'{zonas[i]} {a} {c.round(1)} → {b} {d.round(1)} Δmáx {error:.2f} ΔS {ds:.4f}')
    tabla.save(l/'color.png')
    (p/'datos/color-Estudio.txt').write_text('\n'.join(informe)+'\n')
    print(*informe,sep='\n')
if h:mide([(400,288),(306,442),(487,442),(300,518),(502,518),(305,478),(397,717),(1195,369)])
else:mide([(400,288),(306,442),(487,442),(311,509),(488,509),(305,478),(397,701),(1195,369)])
