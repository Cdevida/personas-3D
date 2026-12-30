"""Láminas de revisión a partir de las capturas del visor sin retoque."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
raiz=Path('Registro/geo-bd/remate')
fuente=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',32)
pagina=['''<!doctype html><html lang="es"><meta charset="utf-8"><title>GEO · Revisión de rostros</title>
<style>body{background:#15181c;color:#f1eee8;font:18px system-ui;margin:3% auto;width:94%;max-width:1800px}img{width:100%}a{color:#9edfd4;margin-right:1em}section{margin-bottom:4em}p{line-height:1.75}</style>
<h1>GEO · Revisión de rostros</h1><p>Los retratos aprobados se comparan con el LOD0 en el visor con luz de Estudio. Pulsa en cada lámina para verla a tamaño completo.</p>''']
for nombre in ('Dafne','Beltran'):
    carpeta=raiz/nombre
    persona=Path('Personajes',nombre)
    titulo='Beltrán' if nombre=='Beltran' else nombre
    foto=Image.open(persona/'fotos/03-cara-frente.png').convert('RGB').resize((900,900),Image.Resampling.LANCZOS)
    pares=[Image.open(carpeta/f/'visor.jpg') for f in ('antes','despues')]
    def toma(im,k):
        x,y=k%3*900,k//3*900
        return im.crop((x,y,x+900,y+900))
    def lamina(archivo,etiquetas,filas):
        salida=Image.new('RGB',(900*len(etiquetas),70+900*len(filas)),'#191d21')
        dibujo=ImageDraw.Draw(salida)
        for i,t in enumerate(etiquetas):dibujo.text((i*900+48,15),t,font=fuente,fill='#eff6fa')
        for j,fila in enumerate(filas):
            for i,im in enumerate(fila):salida.paste(im,(i*900,70+j*900))
        salida.save(carpeta/archivo,quality=96,subsampling=0)
    lamina('frente.jpg',[titulo+' · Foto 03','Antes','Después'],[[foto,*[toma(p,0) for p in pares]]])
    for archivo,indices in [('mirada.jpg',[5,6,7]),('pelo.jpg',[1,2,4]),('equipo.jpg',[3,8])]:
        lamina(archivo,[titulo+' · Antes','Después'],[[toma(p,k) for p in pares] for k in indices])
    pagina.append(f'<section><h2>{titulo}</h2><a href="{nombre}/frente.jpg"><img src="{nombre}/frente.jpg" alt="{titulo} de frente"></a><p>')
    for archivo,txt in [('mirada.jpg','Mirada y risa'),('pelo.jpg','Perfil, nuca y hombros'),('equipo.jpg','Equipo y boca'),('despues/distancia.jpg','Distancias'),('despues/visor.jpg','Visor completo'),('antes/visor.jpg','Original')]:
        pagina.append(f'<a href="{nombre}/{archivo}">{txt}</a>')
    pagina.append(f'<a href="../../../{persona}/datos/servicio/LOD0-casco.png">Blender</a></p><p>')
    for linea in (persona/'datos/triangulos.txt').read_text().splitlines():
        _,nivel,t,pelo=linea.split()
        pagina.append(f'<a href="../../../{persona}/modelo/GEO_{nombre}_{nivel}.glb">{nivel} · {int(t):,} triángulos</a>'.replace(',','.'))
    pagina.append('</p></section>')
(raiz/'index.html').write_text(''.join(pagina)+'</html>')
