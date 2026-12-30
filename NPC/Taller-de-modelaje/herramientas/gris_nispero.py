"""Frente y perfil a escala común, con los pies a la misma altura."""
from pathlib import Path
from PIL import Image
import runpy
raiz=Path('Personajes')
lamina=Image.new('L',(2640,1800),110)
for j,n in enumerate(('Maribel','Romulo')):
    p=raiz/n
    h=runpy.run_path(p/'ficha.py')['altura']/1.73
    for i,vista in enumerate(('cuerpo','costado')):
        a=Image.open(p/'datos'/('gris-'+vista+'.png')).convert('L')
        a=a.resize((round(a.width*h),round(a.height*h)),Image.Resampling.LANCZOS)
        lamina.paste(a,((j*2+i)*660+(660-a.width)//2,round(1770*(1-h))))
lamina.save(raiz/'Maribel-y-Romulo-gris.png')
