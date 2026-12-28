from PIL import Image
from pathlib import Path
fotos=Path('Mezclas')
salida=Image.new('RGB',(270*5,250*4))
for j,p in enumerate(sorted(fotos.glob('*_LOD0_frente.png'))):
    for i,modo in enumerate(('frente','tres','parpadeo','sonrisa','abrir')):
        f=fotos/p.name.replace('frente',modo)
        salida.paste(Image.open(f).crop((0,48,270,298)),(270*i,250*j))
salida.save('Mezclas.jpg',quality=95)
