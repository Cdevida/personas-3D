"""Contraste directo de la foto, el LOD0 de Estudio, el perfil y la risa."""
from pathlib import Path
from PIL import Image,ImageOps
from fichero import carpeta
p=Path(carpeta)
l=p/'laminas'
v=Image.open(l/'calle-detalle.jpg')
panel=Image.new('RGB',(2400,600))
foto=Image.open(p/'fotos/03-cara-frente.png')
panel.paste(ImageOps.pad(foto,(600,600),color=(145,145,145)))
for i,(x,y) in enumerate([(0,0),(1200,0),(1800,1232)],1):
    panel.paste(v.crop((x,y,x+600,y+600)),(600*i,0))
panel.save(l/'visor-cara.jpg',quality=96)
# Guardar los dos encajes originales anteriores al pigmento.
for i in ('03','04'):
    (l/('encima-'+i+'.png')).write_bytes((p/'datos'/('gris-'+i+'.png')).read_bytes())
(l/'costado-par.png').write_bytes((p/'datos/costado-par.png').read_bytes())
