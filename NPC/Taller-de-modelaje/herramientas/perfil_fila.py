"""Registro lateral por el iris observado en la lámina de perfil."""
from cotas import par,transforma,destino,Image,raiz,ficha
import sys
a,b=par('perfil')
b=transforma(b,1,complex(*ficha.desplaza_perfil))
mezcla=Image.blend(a,b,.5)
mezcla.save(destino/'encima-04.png')
if 'gris' in sys.argv:
    mezcla.save(raiz/'datos/gris-04.png')
    (raiz/'datos/gris-03.png').write_bytes((destino/'encima-03.png').read_bytes())
