"""Láminas de control de la UIP con las fotos 01 y 07 y dos exportaciones LOD0.

Ejecutar después de revision_uip.sh y muestra.sh. Conserva el encuadre y el
color de los dos pases. Las divisiones de las fotos evitan cortar el escudo.
"""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

letras = Path('/usr/share/fonts/truetype/dejavu')
def tipo(px, gruesa=False):
    return ImageFont.truetype(str(letras / ('DejaVuSans-Bold.ttf' if gruesa else 'DejaVuSans.ttf')), px)

def abre(p):
    with Image.open(p) as i:
        return i.convert('RGB')

def tabla(titulo, columnas, filas, ancho, archivo):
    margen = 24
    separador = 10
    alto = 150 + sum(h+74 for _,h,_ in filas) + margen
    ancho_total = margen*2 + ancho*len(columnas) + separador*(len(columnas)-1)
    lamina = Image.new('RGB',(ancho_total,alto),(24,28,33))
    d = ImageDraw.Draw(lamina)
    d.text((margen,24),titulo,fill='white',font=tipo(48,True))
    for j,c in enumerate(columnas):
        d.text((margen+j*(ancho+separador),101),c,fill='#c7d2dc',font=tipo(31,True))
    y=150
    for texto,h,imagenes in filas:
        d.line((margen,y,ancho_total-margen,y),fill='#49525e',width=2)
        d.text((margen,y+13),texto,fill='#e8cc8c',font=tipo(28))
        y+=58
        for j,i in enumerate(imagenes):
            factor=min(ancho/i.width,h/i.height)
            i=i.resize((round(i.width*factor),round(i.height*factor)),Image.Resampling.LANCZOS)
            lamina.paste(i,(margen+j*(ancho+separador)+(ancho-i.width)//2,y+(h-i.height)//2))
        y+=h+16
    lamina.save(archivo,quality=96,subsampling=0)
    print(archivo,lamina.size)

def prepara(nombre):
    p=Path(__file__).resolve().parents[1]/'Personajes'/nombre
    titulo='UIP  /  '+('Álvaro' if nombre=='Alvaro' else nombre)
    antes=p/'datos'/'antes-uip'
    salida=p/'laminas'
    columnas=['Foto aprobada','Antes','Después']
    def compara(numero,tomas,limites,ancho,alto,titulo_foto):
        foto=abre(next((p/'fotos').glob(numero+'-*.png')))
        filas=[]
        for (angulo,rotulo),izq,der in zip(tomas,limites,limites[1:]):
            f=foto.crop((izq,0,der,foto.height))
            par=[abre(base/'servicio'/('LOD0-'+angulo+'.png')) for base in (antes,p/'datos')]
            if par[0].size!=par[1].size:
                raise ValueError('Revisar el encuadre de '+angulo)
            filas.append((rotulo,alto,[f,*par]))
        tabla(titulo+'  ·  '+titulo_foto+'  /  Blender LOD0',columnas,filas,ancho,salida/('revision-uip-'+numero+'.jpg'))
    compara('01',[('frente','Frente'),('espalda','Espalda'),('lado','Perfil')],
            [0,530,1060,1536],886,1480,'Cuerpo entero')
    ancho=abre(next((p/'fotos').glob('07-*.png'))).width
    compara('07',[('torso','Pecho y hombros'),('dorso','Espalda y hombros')],
            [0,ancho//2,ancho],1080,1024,'Chaleco')
    # Los encuadres son los mismos en ambos pases de revision_uip.sh.
    # Cada recorte retira únicamente rótulos y separadores del visor.
    def par(grupo):
        return [abre(base/('uip-'+grupo+'.jpg')) for base in (antes,salida)]
    uniforme=par('uniforme')
    paso=par('paso')
    def detalle(par_imagenes,y,columna):
        x=round(columna*600.5)
        return [imagen.crop((x+1,y+1,x+597,y+597)) for imagen in par_imagenes]
    def linea(texto,par_imagenes,y):
        return (texto,596,detalle(par_imagenes,y,0)+detalle(par_imagenes,y,1))
    filas=[linea('Visera al cargar   /   Perfil del casco',uniforme,1113),
           ('Chaleco   /   Cinturón y muslera',596,detalle(uniforme,1113,2)+detalle(uniforme,1113,3)),
           linea('Puntera   /   Empeine',paso,0),
           ('Perfil de la bota   /   Suela',596,detalle(paso,0,2)+detalle(paso,0,3)),
           linea('Andar   /   Apoyo',paso,615),
           linea('Agacharse   /   Flexión de rodilla',paso,1230)]
    tabla(titulo+'  ·  Visor  /  Estudio',['Antes','Después']*2,filas,596,salida/'revision-uip-visor.jpg')
    if nombre=='Asier':
        agarre=par('agarre')
        filas=[(texto,596,detalle(agarre,y,2)+detalle(agarre,y,3)) for texto,y in
               [('Reposo   /   Perfil e interior',0),('En formación   /   Perfil e interior',615),
                ('Agacharse   /   Perfil e interior',1230)]]
        tabla(titulo+'  ·  Escudo  /  Estudio',['Antes','Después']*2,filas,596,salida/'revision-uip-agarre.jpg')

if __name__=='__main__':
    nombre=sys.argv[-1]
    if nombre not in ('Asier','Alvaro'):
        raise SystemExit('Indica Asier o Alvaro')
    prepara(nombre)
