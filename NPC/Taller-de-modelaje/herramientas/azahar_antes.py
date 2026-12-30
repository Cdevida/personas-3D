"""Comparación a escala nativa de capturas en Estudio. La primera columna temporal queda a la izquierda."""
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
raiz=Path(__file__).resolve().parents[1]
def fuente(n):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
for nombre in ['Yunes','Soukaina']:
    carpeta=raiz/'Personajes'/nombre/'laminas'
    antes=Image.open(carpeta/'sisa-anterior.jpg')
    despues=Image.open(carpeta/'calle-sisa.jpg')
    filas=[(4,5,'Saludo a 1,2 s   ·   Giros de 0,4 y 0,7 rad'),(6,7,'Saludo a 1,2 s   ·   Giro de 1,1 rad y lado opuesto'),(8,10,'Elevación del brazo   ·   90° y 150°')]
    if nombre=='Soukaina':filas.extend([(0,1,'Caída de la camiseta y mechones delanteros'),(2,3,'Puntas y cadena corta')])
    lamina=Image.new('RGB',(2464,130+len(filas)*680),'#192127')
    dibujo=ImageDraw.Draw(lamina)
    for x,s in [(24,nombre+'   /   Antes'),(1240,nombre+'   /   Después')]:
        dibujo.text((x,25),s,font=fuente(43),fill='white')
    for j,(a,b,leyenda) in enumerate(filas):
        y=105+j*680
        dibujo.text((24,y),leyenda,font=fuente(30),fill='#aad7d2')
        for x,img in [(24,antes),(1240,despues)]:
            for i,k in enumerate([a,b]):
                iz=600*(k%4)
                alto=615*(k//4)
                lamina.paste(img.crop((iz,alto,iz+600,alto+600)),(x+600*i,y+52))
    lamina.save(carpeta/'antes-despues.jpg',quality=96,subsampling=0)
