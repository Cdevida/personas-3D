"""Ajustar el encuadre del retrato al de las cámaras del taller, sin modificar la foto."""
from PIL import ImageOps
import retrato
original=retrato.foto
def foto(n):
    im=original(n)
    return ImageOps.fit(im,(1086,1448)) if n=='03-cara-frente' else im
retrato.foto=foto
import piel_geo,numpy as np
from PIL import Image
union_comun=piel_geo.union
def union(res,original,mapa,oz,paso,barba):
    # Muestrear exactamente el mismo atlas que lleva el cuerpo en la unión de cuello y cara.
    im=Image.open(retrato.SAL+"piel_cuerpo.png")
    base=np.array(im.crop((1294,340,2044,1770)).resize((res.shape[1],res.shape[0])),float)[::-1]
    union_comun(res,base,mapa,oz,paso,barba)
piel_geo.union=union
retrato.piel()
retrato.atlas()
retrato.dorso()
