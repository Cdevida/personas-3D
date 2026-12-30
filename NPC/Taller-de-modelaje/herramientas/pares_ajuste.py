"""Fotografías y capturas sin escalar las vistas del visor."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path

r=Path('Registro/ajuste-pelo')
for n in ('Aminata','Yeray'):
    fotos=[]
    for i,(cx,y,l) in enumerate([(543,0,918),(432,0,608),(313,0,559)]):
        a=Image.open(next((Path('Personajes')/n/'fotos').glob(f'0{i+3}*')))
        fotos.append(a.crop((cx-l//2,y,cx+(l+1)//2,y+l)))
    modelos=[Image.open(r/f'{n}-{toma}.jpg') for toma in ['antes','2']]
    hoja=Image.new('RGB',(3*1440,3*1020),'#192027')
    dibujo=ImageDraw.Draw(hoja)
    for j,fila in enumerate(['Fotos 03, 04 y 05','Antes','Después']):
        for i,vista in enumerate(['Frente','Tres cuartos','Nuca']):
            x,y=i*1440,j*1020
            dibujo.text((x+15,y+10),f'{n}   /   {fila}   ·   {vista}',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',30),fill='white')
            for px,lado,dx,dy in [(900,960,0,0),(300,360,1000,90),(120,180,1090,585)]:
                if j==0:
                    margen=round(fotos[i].width*(lado/px-1)/2)
                    a=Image.new('RGB',(fotos[i].width+2*margen,)*2,'#192027')
                    a.paste(fotos[i],(margen,margen))
                    a=a.resize((lado,lado),Image.Resampling.LANCZOS)
                else:
                    a=modelos[j-1].crop((x+dx,dy,x+dx+lado,dy+lado))
                hoja.paste(a,(x+dx,y+60+dy))
                if px<900:
                    dibujo.text((x+dx,y+dy+lado+70),f'{px} px',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24),fill='white')
    hoja.save(r/f'{n}.jpg',quality=97,subsampling=0)
