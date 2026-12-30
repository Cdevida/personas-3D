"""Láminas de Estudio. Recortes directos de la captura sin alterar el color."""
from pathlib import Path
from lamina_uip import tabla,abre
import shutil
destino=Path(__file__).resolve().parents[1]/'Registro'/'risa-ocho'
temporales=Path('/tmp/npc-risa6')
nombres=['Vera','Bruno','Marisa','Emilio','Pilar','Iago','Alvaro','Asier']
def toma(n,etapa,i,detalle=False):
    archivo=destino/f'{n}-{etapa}.jpg'
    if (temporales/archivo.name).exists() and not archivo.exists():
        shutil.copyfile(temporales/archivo.name,archivo)
    y,x=divmod(i,5)
    x*=602;y*=616
    if detalle:
        centro=x+(235 if i%2 else 300)
        return abre(archivo).crop((centro-183,y+271,centro+183,y+494))
    return abre(archivo).crop((x+1,y+1,x+599,y+599))
def hoja(titulo,archivo,columnas,celdas,detalle=False):
    filas=[]
    for n in nombres:
        fotos=[toma(n,etapa,i,detalle) for etapa,i in celdas]
        filas.append(('Álvaro' if n=='Alvaro' else n,fotos[0].height,fotos))
    tabla(titulo,columnas,filas,fotos[0].width,destino/archivo)
for modo,i in [('GLB',2),('Biblioteca',6)]:
    hoja('Reír   /   '+modo+'   ·   Estudio   ·   LOD0','ocho-'+modo.lower()+'.jpg',
         ['Reposo','Reposo · ¾','0,5 s','0,5 s · ¾','1 s','1 s · ¾'],
         [('final',k) for k in [0,1,i,i+1,i+2,i+3]])
hoja('Boca   /   Antes y después   ·   Estudio','detalle.jpg',
     ['Reposo · antes','Después','GLB · antes','Después','Biblioteca · antes','Después'],
     [(etapa,i) for i in [0,4,8] for etapa in ['antes','final']],True)
