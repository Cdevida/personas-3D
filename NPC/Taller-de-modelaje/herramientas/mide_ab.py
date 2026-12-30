"""Medición independiente de las texturas. No escribe en los mapas de piel."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from fichero import ficha as f,carpeta
p=Path(carpeta)
d,l=p/'datos',p/'laminas'
v=Image.open(l/'visor-color.jpg').convert('RGB')
cara,brazo=[Image.open(next((p/'fotos').glob(n+'*.png'))).convert('RGB') for n in ('03','06')]
zonas=['Frente','Mejilla D','Mejilla I','Mandíbula D','Mandíbula I','Bajo pómulo','Cuello','Antebrazo']
def media(im,x,y,r):
    return np.array(im.crop((x-r,y-r,x+r,y+r))).mean((0,1))
def sat(c):return 1-c.min()/c.max()
def rgb(c):return ' '.join('%5.1f'%x for x in c)
lineas=['Estudio · cuerpo · medias sRGB de 38 × 38 px en las fotos y 24 × 24 px en el visor. D e I de quien posa.']
tabla=Image.new('RGB',(1410,565),'#20232a')
tr=ImageDraw.Draw(tabla)
fuente=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
def texto(x,y,s,c='white'):tr.text((x,y),s,c,font=fuente)
texto(30,18,p.name.replace('Begona','Begoña')+'   /   Luz de Estudio     ·     12 niveles por canal y 0,06 de saturación como máximo')
for x,s in zip([30,254,585,850,1020,1165],['Zona','Foto 03 o 06','Visor · cuerpo','Δ RGB máx.','Δ S','Resultado']):texto(x,75,s)
for i,(nombre,(x,y),(u,w)) in enumerate(zip(zonas,f.puntos_foto,f.puntos_visor)):
    a=media(brazo if i==7 else cara,x,y,19)
    b=media(v,u,w,12)
    dif=max(abs(a-b))
    ds=abs(sat(a)-sat(b))
    ok=dif<=12 and ds<=.06
    estado='Cumple' if ok else 'Revisar'
    lineas.append(f'{nombre} {(x,y)} {rgb(a)} S {sat(a):.3f} → {(u,w)} {rgb(b)} S {sat(b):.3f}  Δmáx {dif:.2f}  ΔS {ds:.4f}  {estado}')
    h=123+53*i
    for pos,c in [(197,a),(528,b)]:
        tr.rectangle((pos,h,pos+39,h+32),tuple(c.round().astype(int)))
        texto(pos+57,h+3,rgb(c))
    texto(30,h+3,nombre)
    texto(850,h+3,f'{dif:.2f}')
    texto(1020,h+3,f'{ds:.4f}')
    texto(1165,h+3,estado,'#94eec1' if ok else '#ffa381')
tabla.save(l/'ocho-puntos.png')
informe='\n'.join(lineas)+'\n'
print(informe)
(d/'color-Estudio.txt').write_text(informe)
