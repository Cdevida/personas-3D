"""Índice de entrega local. Solo enlaza archivos de disco y calcula recuentos del binario."""
from fichero import ficha,carpeta
from pathlib import Path
import json,re,html
p=Path(carpeta)
d=p/'datos'
l=p/'laminas'
ella=ficha.sexo=='M'
nombre='Maribel' if ella else 'Rómulo'
s=['''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{max-width:1180px;margin:auto;padding:3%;background:#191f26;color:#f1ede4;font:17px/1.5 system-ui}a{color:#8ce4d9}nav{display:flex;flex-wrap:wrap;gap:22px}img{width:100%;vertical-align:middle}table{border-collapse:collapse;width:100%}td,th{padding:.5em;text-align:left;border-bottom:1px solid #475464}pre{overflow:auto;background:#11171c;padding:1em;font-size:14px}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr));gap:18px}h2{margin-top:2em}small{color:#b0bec8}</style>''',
f'<title>{nombre} · Patio del Níspero</title><small>Taller de modelaje / Patio del Níspero</small><h1>{nombre}</h1>',
'<nav><a href="#visor">Visor</a><a href="#ropa">Ropa y fotos</a><a href="#datos">Cruces y color</a><a href="#archivos">Modelos</a></nav>',
'<h2 id="visor">Visor · Estudio · LOD0</h2><p>Abre cada lámina para verla a tamaño completo.</p>']
s.insert(-1,'<h2>Remate · foto, antes y después</h2><p>Los retratos tienen algo más de margen en la última toma. En la risa el parpadeo espontáneo del visor puede coincidir con una de las muestras.</p>')
for n,t in [('frente','Frente'),('tres','Tres cuartos'),('nuca','Nuca'),('escala','Cabeza a escala de calle'),('flexion','Agacharse · giro de 2,4 radianes y espalda'),('paso','Andar y correr'),('risa','Risa')]:
    ruta='remate-'+n+'.jpg'
    assert (l/ruta).exists()
    s.insert(-1,f'<h3>{t}</h3><a href="{ruta}"><img loading="lazy" src="{ruta}" alt="{t}"></a>')
def foto(n,t,ext='jpg'):
    ruta='calle-'+n+'.'+ext
    assert (l/ruta).exists()
    s.append(f'<div><h3>{t}</h3><a href="{ruta}"><img loading="lazy" src="{ruta}" alt="{t}"></a></div>')
for n,t in [('cuerpo','Cuerpo y tres cuartos'),('detalle','Rostro, pelo, ropa, manos, pies y risa'),('lejos','Escala de calle'),('pasos','Andar, correr, agacharse y sentarse'),('gestos','Saludo, brazos cruzados, teléfono y otros gestos')]:foto(n,t)
s.append('<h2 id="ropa">Foto y GLB en Blender</h2><section>')
for n,t in [('frente','Frente'),('espalda','Espalda'),('lado','Perfil'),('tres','Tres cuartos'),('torso','Delantero'),('dorso','Trasera'),('cara','Retrato')]:foto(n,t,'png')
s.append('</section><h2 id="datos">Intersecciones de triángulos</h2>')
s.append('Se cuentan pares de triángulos en las matrices del visor, con las muestras de las láminas y once instantes por clip, incluidos los dos extremos. La columna HM08 usa '+('la pierna completa, también debajo de la falda. La columna GLB cuenta los cruces con la parte de pierna que conserva el modelo vestido.' if ella else 'el torso bajo la ropa. La columna GLB cuenta los cruces de brazo con el polo sin el puño y excluye las caras con un 25 % o más de influencia del brazo.'))
s.append('<table><tr><th>Movimiento</th><th>Muestras</th><th>Con cruce GLB</th><th>Máximo GLB</th><th>Máximo HM08</th></tr>')
datos=(d/'cruces-calle.txt').read_text().splitlines()
for n in ['reposo','andar','correr','agacharse','sentarse','brazos_cruzados']:
    filas=[a.split() for a in datos if a.startswith(n) and 'contra' in a]
    v=[int(a[1]) for a in filas]
    w=[int(a[-1]) for a in filas]
    print(n,len(v),sum(x>0 for x in v),max(v),max(w))
    s.append(f'<tr><td>{n.replace("_"," ")}</td><td>{len(v)}</td><td>{sum(x>0 for x in v)}</td><td>{max(v)}</td><td>{max(w)}</td></tr>')
s.append('</table><a href="../datos/cruces-calle.txt">Mediciones por instante</a><h2>Color · ocho puntos</h2><pre>'+html.escape((d/'color-calle.txt').read_text())+'</pre><h2 id="archivos">Modelos</h2><table><tr><th>Archivo</th><th>Triángulos</th><th>Pelo</th><th>Huesos</th></tr>')
for nivel in ('LOD0','LOD1','LOD2','cine','cuerpo'):
    ruta=next((p/'modelo').glob('*_'+nivel+'.glb'))
    with ruta.open('rb') as f:
        f.seek(12)
        tam=int.from_bytes(f.read(4),'little')
        f.read(4)
        g=json.loads(f.read(tam))
    def cuenta(pelo):
        return sum(g['accessors'][o['indices']]['count']//3 for m in g['meshes'] for o in m['primitives'] if not pelo or o['extras']['nombre']=='pelo')
    print(nivel,cuenta(False),cuenta(True))
    s.append(f'<tr><td><a href="../modelo/{ruta.name}">{ruta.name}</a></td><td>{cuenta(False)}</td><td>{cuenta(True)}</td><td>{len(g["skins"][0]["joints"])}</td></tr>')
s.append('</table><nav><a href="../datos/control-calle.txt">Comprobación</a><a href="../datos/valida-calle.txt">Validación</a></nav></html>')
(l/'calle.html').write_text('\n'.join(s))
