"""Láminas de fotos aprobadas y capturas reales a tamaño de píxel."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
r=Path('Registro/pelo-mixto')
def texto(x,y,s):
    ImageDraw.Draw(hoja).text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26),fill='white')
for nombre,toma,anterior in [('Aminata','montaje',36136),('Yeray','6',35406)]:
    f=Path('Personajes')/nombre/'fotos'
    hoja=Image.new('RGB',(3008,1950),'#1c2026')
    texto(12,7,nombre+'   /   Fotos 03, 04 y 05   ·   Frente, tres cuartos, perfil, nuca y coronilla')
    for i,(n,x,y,l) in enumerate([(3,0,0,1086),(4,0,0,887),(4,887,0,887),(5,0,0,627),(5,0,627,627)]):
        a=Image.open(next(f.glob('0'+str(n)+'*.png')))
        escala=a.width/({3:1086,4:1774,5:1254}[n])
        hoja.paste(a.crop(tuple(round(j*escala) for j in (x,y,x+l,y+l))).resize((600,600)),(602*i,50))
    v=Image.open(r/f'{nombre}-{toma}.jpg')
    for i,titulo in enumerate([f'Antes   ·   {anterior} triángulos de pelo','Después   ·   17 976 triángulos de pelo']):
        y=650+650*i
        texto(12,y+7,titulo)
        hoja.paste(v.crop((0,i*602,3008,i*602+600)),(0,y+50))
    hoja.save(r/(nombre+'.jpg'),quality=96)
    hoja=Image.new('RGB',(2008,2700),'#1c2026')
    for i,(archivo,titulo) in enumerate([('3m','3 m   ·   LOD1'),('8m','8 m   ·   LOD2   ·   Sin niebla para ver el contorno')]):
        v=Image.open(r/f'{nombre}-{archivo}.jpg')
        for j,fila in enumerate(['Antes','Después sin alphaToCoverage','Después con alphaToCoverage']):
            y=i*1350+j*450
            texto(12,y+7,titulo+'   /   '+fila)
            hoja.paste(v.crop((0,j*402,2008,j*402+400)),(0,y+50))
    hoja.save(r/(nombre+'-distancias.jpg'),quality=97)
    hoja=Image.new('RGB',(3608,1910),'#1c2026')
    for j,fila in enumerate(['antes','despues']):
        texto(j*1804+12,7,nombre+'   /   '+['Antes','Después'][j]+'   ·   Estudio, Calle y Noche')
        hoja.paste(Image.open(r/f'{nombre}-{fila}.jpg'),(j*1804,50))
    hoja.save(r/(nombre+'-movimiento.jpg'),quality=96)
