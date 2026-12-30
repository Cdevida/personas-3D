"""Comparación conjunta, sin sobrescribir la gris de otros encargos."""
from pathlib import Path
from PIL import Image
from ancho_mirlo import mide
p=Path('Personajes')
lamina=Image.new('L',(4812,1800))
for i,n in enumerate(('Rosalia','Anselmo')):
    mide(p/n/'datos',bool(i))
    lamina.paste(Image.open(p/n/'laminas/gris.png'),(2406*i,0))
lamina.save(p/'gris-Rosalia-Anselmo.png')
