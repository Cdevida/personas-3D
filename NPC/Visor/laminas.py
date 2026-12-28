from PIL import Image
from pathlib import Path
import sys

def montar(nombre, rutas):
    fotos = [Image.open(ruta) for ruta in rutas]
    w, h = fotos[0].size
    assert all(foto.size == (w, h) for foto in fotos)
    hoja = Image.new('RGB', (len(fotos) * w, h))
    for i, plano in enumerate(fotos):
        hoja.paste(plano, (i * w, 0))
    hoja.save('Capturas/Objetos/' + nombre + '.jpg', quality=96)

# Para renovar solo la foto, ejecutar primero «node manos-foto.mjs 0123 1.6,2.5 550»
# y luego «python3 laminas.py foto». Se conserva el orden de las cinco vistas.
if 'foto' in sys.argv:
    for i, nombre in enumerate(['Mateo', 'Lucia', 'Ramon', 'Carmen']):
        for t, sufijo in [('1.6', '-apoyo'), ('2.5', '')]:
            montar(nombre + '-hacer_una_foto' + sufijo,
                   [f'/tmp/vertical/{i}-{t}-{vista}.jpg'
                    for vista in ['calle', 'ojos', 'lado', 'arriba', 'abajo']])
else:
    for f in Path('/tmp').glob('agarre-*-0.png'):
        if 'hacer_una_foto' in f.stem:
            continue
        if not Path(str(f)[:-5] + '2.png').exists():
            continue
        montar(f.stem[7:-2], [str(f)[:-5] + str(i) + '.png' for i in range(3)])
