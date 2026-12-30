"""Media sRGB sobre tres zonas equivalentes de la nuca de la foto 05 y de Estudio."""
from pathlib import Path
from PIL import Image
import numpy as np
r=Path('Registro/ajuste-pelo')
for caso in ['foto','antes','1','2']:
    ruta=next(Path('Personajes/Aminata/fotos').glob('05*')) if caso=='foto' else r/f'Aminata-{caso}.jpg'
    if not ruta.exists():continue
    imagen=Image.open(ruta)
    print(caso)
    for zona,x,y in [('coronilla',.5,.20),('lateral',.25,.44),('nuca',.56,.69)]:
        u,v,k=(96+x*431,16+y*395,37) if caso=='foto' else (2880+55+x*850,39+y*775,73)
        recorte=imagen.crop((u-k,v-k,u+k,v+k)).convert('RGB')
        print(zona,np.asarray(recorte).mean((0,1)).round(1))
