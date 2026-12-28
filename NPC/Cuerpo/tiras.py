"""PERSONAJES=/ruta node tiras.mjs | python3 tiras.py [directorio]"""
import json, sys
from math import sin, cos
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

destino = Path(sys.argv[1] if len(sys.argv)>1 else 'Tiras')
destino.mkdir(parents=True,exist_ok=True)
fuente=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26)
curvas=[]
for registro in sys.stdin:
    datos=json.loads(registro)
    if 'motor' in datos:
        curvas.append(datos)
        continue
    titulo=datos['titulo']
    imagen=Image.new('RGB',(2800,920),'#f5f2eb')
    d=ImageDraw.Draw(imagen)
    for fila in range(2):
        for i,f in enumerate(datos['fotos']):
            y=440+fila*460
            a=f['yaw']
            def xy(p):
                x,h,z=p
                u=z*cos(a)-x*sin(a) if fila else -x*cos(a)-z*sin(a)
                return (140+i*280+205*u,y-205*h)
            def linea(a,b,color,g):
                d.line([a,b],color,g)
                for x,y in [a,b]:
                    r=g/2
                    d.ellipse((x-r,y-r,x+r,y+r),color)
            d.line((0,y,2800,y),'#999999',2)
            if titulo=='Sentarse':
                linea(xy((-.27,.44,f['z']-.21)),xy((.27,.44,f['z']+.21)),'#bc9065',10)
            p={k:xy(v) for k,v in f['p'].items()}
            for l in f['apoyos']:
                x,_=p[l+' Toe0']
                linea((x-14,y),(x+14,y),'#468052',5)
            def cadena(nombres,color,anchos):
                for a,b,g in zip(nombres,nombres[1:],anchos):
                    linea(p[a],p[b],color,g)
            def lado(l,color):
                cadena([l+' '+k for k in ('Thigh','Calf','Foot','Toe0')],color,[26,19,15])
                cadena([l+' '+k for k in ('UpperArm','Forearm','Hand','Finger2')],color,[19,14,12])
                for dedo in '01234':
                    nombre=l+' Finger'+dedo
                    cadena([nombre,nombre+'1',nombre+'2'],color,[4,3])
            lado('L','#198e98')
            cadena(['Pelvis','Spine2','Neck','Head','nariz'],'#27354a',[52,43,22,10])
            cadena(['L UpperArm','R UpperArm'],'#27354a',[19])
            cadena(['L Thigh','R Thigh'],'#27354a',[24])
            linea(p['Head'],(p['Head'][0],p['Head'][1]-15),'#27354a',38)
            lado('R','#d85d32')
        d.text((10,fila*460),titulo+' · '+datos['id'].split('_')[1]+(' · perfil' if fila else ' · frente'),'#172231',fuente)
    imagen.resize((1400,460),Image.Resampling.LANCZOS).save(destino/(datos['id'].split('_')[1]+'-'+titulo+'.png'))

def grafica():
    fondo='#f9f8f3'
    tinta='#172f45'
    colores={'motor':'#00787b','captura':'#c05126'}
    hoja=Image.new('RGB',(2800,2080),fondo)
    d=ImageDraw.Draw(hoja)
    def texto(x,y,t,tamano=32,color=tinta,ancla='la'):
        tipo=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',tamano)
        d.text((x,y),t,color,tipo,anchor=ancla)
    texto(70,38,'Altura de la cadera  ·  cm',57)
    for i,k in enumerate(['captura','motor']):
        x=2010+i*404
        d.line((x,78,x+90,78),colores[k],9)
        texto(x+110,53,k.capitalize(),39)
    texto(72,119,'Dos segundos a ritmo sostenido  ·  60 imágenes/s  ·  Misma fase de partida, sin igualar la cadencia',34)
    for j,c in enumerate(curvas):
        x=155+(j%2)*1370
        y=207+(j//2)*449
        nombre=c['id'].split('_')[1].replace('Lucia','Lucía').replace('Ramon','Ramón')
        texto(x,y,nombre+'  /  '+c['modo'],39)
        techo=2*int(max(c['captura']+c['motor'])//2+1)
        for k in range(5):
            yy=y+76+k*72
            texto(x-20,yy,str(techo-4*k),29,ancla='rm')
            d.line((x,yy,x+1140,yy),'#ccceca',2)
            xx=x+285*k
            texto(xx,y+380,['0','0,5','1','1,5','2 s'][k],28,ancla='ma')
            d.line((xx,y+76,xx,y+364),'#dedfd9',2)
        for k in colores:
            d.line([(x+9.5*i,y+76+(techo-h)*18) for i,h in enumerate(c[k])],colores[k],6,joint='curve')
    texto(70,2010,'La escala vertical abarca 16 cm en cada panel. La marca superior se ajusta a la altura de cada persona.',31)
    hoja.resize((1400,1040),Image.Resampling.LANCZOS).save(destino/'Altura-cadera.png')

if curvas:
    grafica()
