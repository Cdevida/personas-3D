"""Láminas de estudio y registro por puntos de referencia sin deformación."""
from cotas import *
from compara import compara
from shutil import copyfile
d=raiz/'datos'
for i,n in enumerate(('nuca','lado','arriba')):
    x,y=[(0,0),(627,0),(0,627)][i]
    compara(n,'05-pelo',(x,y,x+627,y+627))
copyfile(d/'costado-par.png',destino/'costado-par.png')
for i in ('03','04'):
    copyfile(d/('gris-'+i+'.png'),destino/('encima-'+i+'.png'))
copyfile(d/'risa.png',destino/'risa.png')
foto=Image.open(d/'frente.png').convert('RGB')
l=Image.new('RGB',(1410,900),'#707070')
for x,w in [(0,900),(912,300),(1224,120)]:
    l.paste(foto.resize((w,round(w*4/3)),Image.Resampling.LANCZOS),(x,0))
l.save(destino/'escalas.png')
