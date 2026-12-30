from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
import json,sys
D=Path('Registro/cara-yeray')
P=Path('Personajes/Yeray/fotos')
def foto(n):return Image.open(next(P.glob(f'0{n}*')))
for j in [0,1]:
    i=foto(j+3).convert('RGB')
    t=ImageDraw.Draw(i)
    for s,k,v,x,y,a,b,e in json.load(open(D/'despues.json')):
        if j==s:
            t.line((x,y,a,b),'white',2)
            for u,h,c in [(a,b,'#42efe3'),(x,y,'#ffa10a')]:t.ellipse((u-4,h-4,u+4,h+4),c,'black')
    i.save(D/f'marcas-0{j+3}.png')
for modo in sys.argv[1:]:
    gris=modo=='gris'
    ancho,alto=(850,1024) if gris else (960,960)
    salida=Image.new('RGB',(ancho*3,alto*3+80),'#20242a')
    t=ImageDraw.Draw(salida)
    for j,k in enumerate(['Referencia','Antes','Después']):t.text((ancho*(j+.5),40),k,'white',ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',34),anchor='mm')
    for j,a in enumerate([0,36,90]):
        original=foto(3 if not j else 4)
        cx,cy,r=[(551,549,3.10),(411,339,1.9),(1279,334,1.82)][j]
        h=r*(320 if gris else 280)
        w=h*ancho/alto
        ref=original.crop((cx-w/2,cy-h/2,cx+w/2,cy+h/2)).resize((ancho,alto))
        for m,n in enumerate(['foto','antes','despues']):
            if not m:i=ref
            elif gris:i=Image.open(D/f'{n}-{a}.png')
            else:i=Image.open(D/f'{n}.jpg').crop((1440*j,0,1440*j+960,960))
            salida.paste(ImageOps.grayscale(i) if gris else i,(ancho*m,80+alto*j))
    salida.save(D/(modo+'.jpg'),quality=96,subsampling=0)
