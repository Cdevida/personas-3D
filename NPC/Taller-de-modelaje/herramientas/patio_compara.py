"""Láminas de revisión en Estudio. Sin retoque de color ni de proporciones."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from fichero import carpeta,ficha
p=Path(carpeta)
l=p/'laminas'
antes=p/'antes-remate'
letra=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',28)
def lamina(nombre,imagenes,titulos,tam):
    lienzo=Image.new('RGB',(tam[0]*len(imagenes),tam[1]+66),'#21252b')
    texto=ImageDraw.Draw(lienzo)
    for i,(im,titulo) in enumerate(zip(imagenes,titulos)):
        a=ImageOps.contain(im,tam,Image.Resampling.LANCZOS)
        lienzo.paste(a,(i*tam[0]+(tam[0]-a.width)//2,66+(tam[1]-a.height)//2))
        texto.text((i*tam[0]+20,14),titulo,fill='white',font=letra)
    lienzo.save(l/('remate-'+nombre+'.jpg'),quality=96,subsampling=0)
for i,(nombre,toma) in enumerate([('frente','03'),('tres','04'),('nuca','05')]):
    foto=Image.open(next((p/'fotos').glob(toma+'*.png')))
    if i:foto=foto.crop((0,0,foto.width//2,min(foto.height,foto.width//2)))
    imagenes=[foto]
    for d in (antes,l):
        a=Image.open(d/'calle-retrato.jpg')
        imagenes.append(a.crop((i*1100,0,i*1100+1100,1098)))
    lamina(nombre,imagenes,['Foto '+toma,'Antes','Después'],(1100,1100))
for nombre,caja in [('risa',(0,1846,2398,2446)),('flexion',(1200,1230,2398,1830)),('paso',(0,615,2398,1215)),('escala',(0,0,2398,600))]:
    im=[Image.open(d/'calle-remate.jpg').crop(caja) for d in (antes,l)]
    ancho,alto=im[0].size
    a=Image.new('RGB',(ancho,2*(alto+54)),'#21252b')
    for i,t in enumerate(('Antes','Después')):
        ImageDraw.Draw(a).text((19,i*(alto+54)+7),t,fill='white',font=letra)
        a.paste(im[i],(0,i*(alto+54)+54))
    a.save(l/('remate-'+nombre+'.jpg'),quality=96,subsampling=0)
