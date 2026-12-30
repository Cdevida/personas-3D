"""Índice portátil de las diez láminas de cada GEO y las comprobaciones."""
from pathlib import Path
import html
r=Path('Registro/geo-di')
r.mkdir(parents=True,exist_ok=True)
bloques=['''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>GEO · Isidro y Dalia</title>
<style>
*{box-sizing:border-box}body{background:#161b20;color:#e8e7e2;font:17px/1.5 system-ui;max-width:1520px;margin:auto;padding:2vw}h1{font-size:clamp(2rem,4vw,4rem);line-height:1.04;margin:.8em 0 .4em}h2{font-size:2rem;margin-bottom:.3em}nav{background:#161b20eb;padding:.8em 0;position:sticky;top:0}a{color:#abd6da;text-underline-offset:.18em;margin-right:1em}img{display:block;width:100%;height:auto}figure{margin:0}figure a{display:block;margin:0}figcaption{font-size:.92em;color:#cbcfd2;padding:.6em 0 1.4em}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(520px,100%),1fr));gap:1.25em}h2,figure{scroll-margin:5rem}pre{white-space:pre-wrap;color:#bfd0de}summary{cursor:pointer}small{color:#bdc6cc}
</style><nav><a href="#grupo">Grupo</a><a href="#gris">Gris</a><a href="#Isidro">Isidro</a><a href="#Dalia">Dalia</a></nav>
<h1>GEO · Isidro y Dalia</h1><p>Estudio de los modelos de juego. Pulsa una imagen para verla a tamaño completo.</p>''']
def figura(ruta,titulo,id=''):
    assert (r/ruta).exists(),ruta
    bloques.append(f'<figure id="{id}"><a href="{ruta}"><img loading="lazy" src="{ruta}" alt="{titulo}"></a><figcaption>{titulo}</figcaption></figure>')
figura('geo.jpg' if (r/'geo.jpg').exists() else 'cuatro.jpg','Mireya, Cosme, Dalia, Isidro, Dafne y Beltrán','grupo')
figura('gris.png','Encaje previo al color · referencia y arcilla de cada persona','gris')
for n in ('Isidro','Dalia'):
    p=f'../../Personajes/{n}/'
    l=p+'laminas/'
    titulo='Isidro' if n=='Isidro' else n
    bloques.append(f'<h2 id="{n}">{titulo}</h2><p>')
    cifras=(r/p/'datos/triangulos.txt').read_text().splitlines()
    for fila in cifras:
        nombre,v,t,c=fila.split()
        archivo=p+f'modelo/GEO_{n}_{v}.glb'
        assert (r/archivo).exists()
        bloques.append(f'<a href="{archivo}">{v} · {int(t):,}</a>'.replace(',','.'))
    bloques.append('</p><small>Triángulos por archivo, incluidas las piezas desmontables.</small><section>')
    for i,(archivo,t) in enumerate([('uniforme-01.jpg','Foto y Blender · frente, espalda y perfil'),('uniforme-02.jpg','Foto y Blender · tres cuartos'),('retrato.jpg','Frente y risa'),('perfil.jpg','Perfil'),('cabello.jpg','Recogido y nacimiento' if n=='Dalia' else 'Entradas y coronilla'),('visor-geo-uniforme.jpg','Cuatro vistas, chaleco y botas'),('visor-geo-cara.jpg','Equipo y expresión'),('visor-geo-pelo.jpg','Nuca con y sin equipo'),('visor-geo-gestos.jpg','Movimiento, radio y habla'),('axilas.jpg','Axilas a 90° y 150°')],1):
        figura(l+archivo,f'{i:02} · {t}')
    bloques.append('</section>')
    figura(l+'distancia.png','Lectura a distancia · cabeza de unos 120 píxeles al abrir el original')
    bloques.append('<section>')
    for archivo,t in [('ojos.png','Ojos · foto, modelo, pasamontañas y gafas'),('color.png','Ocho muestras · naranja fuera de tolerancia'),('gris-03.png','Frente · gris al 50 %'),('gris-04.png','Perfil · gris al 50 %'),('visor-geo-apoyo.jpg','Apoyo al agacharse · doce muestras'),('equipo.jpg','Portaplacas y casco en Blender'),('detalle.jpg','Guantes y rodilleras en Blender'),('mano-par.png','Mano sin guante · estudio previo')]:
        figura(l+archivo,t)
    bloques.append('</section><details><summary>Medidas y validación</summary>')
    for archivo in ['encaje','color-Estudio','contacto','valida']:
        bloques.append('<pre>'+html.escape((r/p/('datos/'+archivo+'.txt')).read_text())+'</pre>')
    bloques.append('</details>')
(r/'index.html').write_text('\n'.join(bloques)+'</html>')
