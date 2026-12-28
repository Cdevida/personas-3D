from PIL import Image
from pathlib import Path
fotos=Path('Distancia')
salida=Image.new('RGB',(210*8,243*4))
for j,p in enumerate(sorted(fotos.glob('*_LOD1_frente.png'))):
    for i,modo in enumerate(('1_frente','1_tres','1_nuca','1_parpadeo','1_abrir','2_frente','2_tres','2_nuca')):
        f=fotos/(p.name.split('LOD')[0]+'LOD'+modo+'.png')
        salida.paste(Image.open(f),(210*i,243*j))
salida.save('Distancia.jpg',quality=95)
