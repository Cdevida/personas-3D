"""Lámina de revisión a resolución nativa del visor y con la toma de las fotos."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
for nombre in sys.argv[1:]:
    r=Path('Registro/pelo-horneado',nombre)
    hoja=Image.new('RGB',(4320,3520),'#17212b')
    texto=ImageDraw.Draw(hoja)
    fuente=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',41)
    for i,(numero,x,l,titulo) in enumerate([(3,0,1086,'Frente'),(4,0,887,'Tres cuartos'),(4,887,887,'Perfil'),(5,0,627,'Nuca')]):
        a=Image.open(next((r/'original').glob(f'0{numero}*')))
        recorte=a.crop((x,0,x+l,l)).resize((1080,1080),Image.Resampling.LANCZOS)
        hoja.paste(recorte,(1080*i,88))
        texto.text((1080*i+36,16),f'{titulo}   /   Foto 0{numero}',font=fuente,fill='#edc48d')
    for j,(ruta,titulo) in enumerate([('antes','Antes'),('final','Después del horneado')]):
        visor=Image.open(r/(ruta+'.jpg'))
        hoja.paste(visor.crop((0,0,4320,1080)),(0,1256+j*1168))
        texto.text((36,1185+j*1168),titulo+'   ·   '+nombre.replace('Rosalia','Rosalía'),font=fuente,fill='#edc48d')
    hoja.save(r/(nombre+'.jpg'),quality=96,subsampling=0)
