"""Reunir los originales aprobados y los renders en láminas sin estirar la imagen."""
from pathlib import Path
from PIL import Image,ImageOps
from fichero import ficha,carpeta
from shutil import copyfile
import numpy as np
raiz=Path(carpeta)
d=raiz/'datos'
l=raiz/'laminas'
def par(nombre,referencia,caja=None):
    a=Image.open(raiz/'fotos'/(referencia+'.png')).convert('RGB')
    if caja:a=a.crop(caja)
    b=Image.open(d/(nombre+'.png')).convert('RGB')
    ancho,alto=b.size
    a=ImageOps.contain(a,(ancho,alto),Image.Resampling.LANCZOS)
    lamina=Image.new('RGB',(2*ancho,alto),a.getpixel((0,0)))
    lamina.paste(a,((ancho-a.width)//2,(alto-a.height)//2))
    lamina.paste(b,(ancho,0))
    lamina.save(l/(nombre+'-par.png'))
par('frente','03-cara-frente')
par('oblicua','04-cara-perfil',(0,0,887,887))
par('perfil','04-cara-perfil',(887,0,1774,887))
for nombre,x,y in [('nuca',0,0),('lado',627,0),('arriba',0,627)]:
    par(nombre,'05-pelo',(x,y,x+627,y+627))
par('cuerpo','01-cuerpo',ficha.recorte_cuerpo)
par('costado','01-cuerpo',ficha.recorte_perfil)
par('mano','06-manos',ficha.recorte_mano)
copyfile(d/'risa.png',l/'risa.png')
im=Image.open(l/'frente-par.png')
im.crop((0,0,im.width,730)).save(l/'prueba-pelo-cejas.png')
t=Image.new('RGB',(1920,1060))
for i,n in enumerate(('cara','risa')):
    t.paste(Image.open(d/('blender-'+n+'.png')),(960*i,0))
t.save(l/'blender-glb.png')
for fichero in l.iterdir():
    if fichero.suffix in ('.png','.jpg'):
        Image.open(fichero).verify()
m=np.load(d/'anatomia.npz')
q=m['q']
a=q[11]-q[12]
b=q[12]-q[13]
medidas=[f"Altura sin pelo {m['x'][np.unique(m['caras']),2].max():.4f} m",
          f"Hombros {np.linalg.norm(q[11]-q[34])*100:.1f} cm",
          f"Codo {np.degrees(np.arccos(a@b/np.linalg.norm(a)/np.linalg.norm(b))):.2f} grados"]
(d/'medidas.txt').write_text('\n'.join(medidas)+'\n')
print(*medidas,sep='\n')
vistas=[('frente-par.png','Frente'),('oblicua-par.png','Tres cuartos'),('perfil-par.png','Perfil'),('nuca-par.png','Nuca'),('lado-par.png','Sien'),('arriba-par.png','Coronilla'),('cuerpo-par.png','Cuerpo'),('costado-par.png','Costado'),('mano-par.png','Mano derecha'),('risa.png','Risa')]
controles=[('gris.png','Arcilla'),('encima-03.png','Frontal al 50 %'),('encima-04.png','Perfil al 50 %'),('encima-01.png','Cuerpo al 50 %'),('color.png','Ocho muestras'),('visor-cara.jpg','Estudio'),('visor-escalas.jpg','900, 300 y 120 px'),('blender-glb.png','GLB en Blender'),('../datos/blender-rodete.png','Recogido en Blender')]
html="""<!doctype html><html lang="es"><meta charset="utf-8"><title>Manuel · Estudio</title>
<style>body{background:#1b2024;color:#eee;font:18px system-ui;margin:3vw}a{color:#8edaca;margin-right:1em}img{display:block;max-width:100%;max-height:88vh}section{margin:3em 0}nav{line-height:2}</style>
<h1>Manuel · Estudio</h1><p>27 años · 1,78 m · Granada</p>
<p><a href="../datos/control-cara.glb">GLB en reposo</a><a href="../datos/control-risa.glb">GLB con risa</a><a href="../datos/anchos-gris.txt">Anchos</a><a href="../datos/color.txt">Medidas de color</a></p><nav>"""
html+=''.join(f'<a href="#v{i}">{titulo}</a>' for i,(_,titulo) in enumerate(vistas+controles))+'</nav>'
for i,(ruta,titulo) in enumerate(vistas+controles):
    html+=f'<section id="v{i}"><h2>{titulo}</h2><a href="{ruta}"><img loading="lazy" src="{ruta}" alt="{titulo}"></a></section>'
(l/'index.html').write_text(html+'</html>')
