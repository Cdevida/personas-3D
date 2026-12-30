"""Láminas de revisión a igual escala entre las dos capturas de Estudio."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from fichero import carpeta
p=Path(carpeta)
destino=p/'remate'
mujer=p.name=='Miriam'
carpetas=[destino/'antes',p/'laminas']
fuente=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25)
html=['''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<style>body{margin:4vw auto;max-width:1450px;padding:0 2vw;background:#1a1e22;color:#eae6df;font:18px system-ui}a{color:#fbcc97}img{width:100%}h2{font-size:1.15em;margin-top:2em}p{line-height:1.6}nav{display:flex;flex-wrap:wrap;gap:1em}</style>''',
f'<title>{p.name} · Remate</title><h1>{p.name}</h1>',
'<nav><a href="../laminas/calle.html">Cinco GLB y controles</a><a href="../datos/remate-pelo.txt">Comparación del peinado</a><a href="../laminas/calle-cuerpo.jpg">Cuatro vistas</a><a href="../laminas/calle-detalle.jpg">Detalles</a><a href="../laminas/calle-pasos.jpg">Pasos</a><a href="../laminas/calle-gestos.jpg">Gestos</a></nav>',
'<p>LOD0 en el visor con luz de Estudio. Abre cada lámina para verla a tamaño completo. Las fotografías originales conservan su propio encuadre.</p>']
def lamina(nombre,titulo,imagenes,rotulos,ancho,alto):
    lienzo=Image.new('RGB',(len(imagenes)*ancho,alto+59),'#292e33')
    d=ImageDraw.Draw(lienzo)
    for i,(imagen,rotulo) in enumerate(zip(imagenes,rotulos)):
        a=ImageOps.contain(imagen,(ancho,alto),Image.Resampling.LANCZOS)
        lienzo.paste(a,(ancho*i+(ancho-a.width)//2,59+(alto-a.height)//2))
        d.text((ancho*i+19,13),rotulo,font=fuente,fill='#f3eee7')
    lienzo.save(destino/(nombre+'.jpg'),quality=96,subsampling=0)
    html.append(f'<h2>{titulo}</h2><a href="{nombre}.jpg"><img src="{nombre}.jpg" alt="{titulo}"></a>')
def dos(vista,caja):
    return [Image.open(c/('calle-'+vista+'.jpg')).crop(caja) for c in carpetas]
def tres(nombre,titulo,num,caja,recorte,tam):
    foto=Image.open(next((p/'fotos').glob(num+'-*.png')))
    lamina(nombre,titulo,[foto.crop(caja)]+dos('detalle',recorte),['Foto '+num,'Antes','Después'],*tam)
tres('cara','Cejas y piel' if mujer else 'Barba y piel','03',(60,170,1026,1320) if mujer else (34,186,990,1390),(82,84,518,598),(800,945))
tres('frente','Blusa y collar' if mujer else 'Cuello y tapeta','07',(20,150,740,700) if mujer else (65,154,710,698),(0,615,600,1085),(880,716))
tres('espalda','Caída y mangas' if mujer else 'Pie de cuello y canesú','07',(800,149,1520,694),(600,615,1200,1085),(880,716))
tres('detalle','Cuentas y escote' if mujer else 'Asiento del cuello','07',(151,128,547,345) if mujer else (10,747,378,1018),(654,345,1146,599) if mujer else (80,618,520,829),(760,480))
for nombre,titulo,grupo,caja in [('andar','Andar','pasos',(0,0,1200,600)),('correr','Correr','pasos',(1200,0,2400,600)),('agacharse','Agacharse','pasos',(0,615,1200,1215)),('cruzar','Brazos cruzados','gestos',(1200,0,2400,600)),('lejos','A distancia','lejos',(0,52,1200,530))]:
    lamina(nombre,titulo,dos(grupo,caja),['Antes','Después'],1200,caja[3]-caja[1])
html.append('</html>')
(destino/'index.html').write_text('\n'.join(html))
