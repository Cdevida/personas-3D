"""Láminas de control. Solo composición, sin retoque de los fotogramas."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys
aqui=Path(__file__).resolve().parent
entrada,antes,salida=map(Path,sys.argv[1:4])
salida.mkdir(exist_ok=True,parents=True)
personas={'Policia_Mateo':'Mateo  ·  34 años','Policia_Lucia':'Lucía  ·  29 años',
          'Policia_Ramon':'Ramón  ·  52 años','Ciudadana_Carmen':'Carmen  ·  41 años'}
vistas={'frente':'Frente','tres':'Tres cuartos','perfil':'Perfil','parpadeo':'Parpadeo','sonrisa':'Sonrisa','abrir':'Boca abierta'}
def lee(id,vista,carpeta=entrada):
    return Image.open(carpeta/f'{id}_LOD0_{vista}.png').convert('RGB')
def fuente(tamano,gruesa=False):
    tipo='DejaVuSans-Bold' if gruesa else 'DejaVuSans'
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+tipo+'.ttf',tamano)
def lamina(nombre,titulo,columnas,fotos):
    w,h=fotos[0][0].size
    margen=w//26
    fila=h+2*margen
    ancho=columnas*(w+margen)+margen
    alto=4*margen+fila*(len(fotos)//columnas)+margen
    fondo=Image.new('RGB',(ancho,alto),'#17212D')
    trazo=ImageDraw.Draw(fondo)
    trazo.text((margen,margen),titulo,font=fuente(int(margen*1.6),True),fill='#F7F1E8')
    for i,(imagen,nota) in enumerate(fotos):
        x=margen+i%columnas*(w+margen)
        y=margen*4+(i//columnas)*fila
        fondo.paste(imagen.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        trazo.text((x,y+h+margen//3),nota,font=fuente(margen),fill='#D4DFE9')
    fondo.save(salida/(nombre+'.jpg'),quality=96,subsampling=0)
for id,nombre in personas.items():
    lamina(id,nombre,3,[(lee(id,v),nota) for v,nota in vistas.items()])
lamina('Reparto','Reparto',2,[(lee(id,'frente'),n) for id,n in personas.items()])
lamina('Peinados','Peinados desde atrás',4,[(lee(id,'nuca'),n) for id,n in personas.items()])
lamina('Antes-y-despues','Antes y después',4,[(lee(id,'frente',ruta),n.split(' ')[0]+'  ·  '+etapa)
    for ruta,etapa in [(antes,'Antes'),(entrada,'Después')] for id,n in personas.items()])
calle=entrada.parent/'Calle'
if (calle/'Policia_Mateo_LOD0_frente.png').exists():
    lamina('Calle','Luz lateral de tarde',4,[(lee(id,v,calle),nombre+'  ·  '+vistas[v])
           for v in ('frente','tres') for id,nombre in personas.items()])
