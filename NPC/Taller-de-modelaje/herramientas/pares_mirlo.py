"""Pares a escala y copia de las superposiciones tomadas antes del color."""
from cotas import *
from compara import compara
from shutil import copyfile
d=raiz/'datos'
for n,(x,y) in zip(('nuca','lado','arriba'),[(0,0),(627,0),(0,627)]):
    compara(n,'05-pelo',(x,y,x+627,y+627))
copyfile(d/'costado-par.png',destino/'costado-par.png')
for i in ('03','04'):
    copyfile(d/('gris-'+i+'.png'),destino/('encima-'+i+'.png'))
copyfile(d/'risa.png',destino/'risa.png')
# Conservar el ancho de la mano al comparar las falanges. Misma orientación que la foto.
ref=Image.open(raiz/'fotos/06-manos.png').convert('RGB').crop(ficha.recorte_mano)
modelo=Image.open(d/'mano.png').convert('RGB')
alto=round(modelo.height*.65)
seccion=modelo.crop((0,modelo.height-alto,460,modelo.height))
par=Image.new('RGB',(1250,887),modelo.getpixel((1,1)))
par.paste(ref,((625-ref.width)//2,0))
ampliada=seccion.resize((round(460*887/alto),887),Image.Resampling.LANCZOS)
par.paste(ampliada,(625+(625-ampliada.width)//2,0))
par.save(destino/'mano-par.png')
# En el PNG se conservan los tres tamaños reales de la vista frontal del visor.
Image.open(destino/'escalas.jpg').crop((0,0,1080,1660)).save(destino/'escalas.png')
