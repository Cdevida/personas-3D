"""Revelado uniforme de los dos atlas a partir de sus originales, independiente de las zonas de medida."""
from fichero import SAL,ficha
from pathlib import Path
from PIL import Image,ImageEnhance,ImageFilter
d=Path(SAL)
for parte in ('cabeza','cuerpo'):
    nombre='piel_'+parte
    original=Image.open(d/(nombre+'.png')).convert('RGB')
    ganancia,saturacion=ficha.revelado[parte]
    # Una sola transformación por material, incluidos los dorsos.
    imagen=ImageEnhance.Color(original).enhance(saturacion)
    imagen=imagen.point([min(255,round(i*g)) for g in ganancia for i in range(256)])
    for tam in (4096,2048,1024,512):
        copia=imagen.copy()
        copia.thumbnail((tam,tam),Image.Resampling.LANCZOS)
        if parte=='cabeza':
            copia=Image.blend(copia,copia.filter(ImageFilter.GaussianBlur(max(1,copia.width/730))),.19)
        copia.save(d/f'tex_{tam}'/(nombre+'.jpg'),quality=95,subsampling=0)
