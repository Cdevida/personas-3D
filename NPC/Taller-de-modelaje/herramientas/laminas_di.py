"""Comparativas del GLB final sin alterar los originales del taller."""
from PIL import Image,ImageOps
from pathlib import Path
import sys
n=sys.argv[1]
p=Path('Personajes',n)
l=p/'laminas'
d=p/'datos'
def abre(f):return Image.open(f).convert('RGB')
def junta(lista,horizontal=True):
    lista=list(lista)
    if not horizontal:return junta([i.transpose(Image.Transpose.TRANSPOSE) for i in lista]).transpose(Image.Transpose.TRANSPOSE)
    alto=max(i.height for i in lista)
    lista=[i.resize((round(i.width*alto/i.height),alto),Image.Resampling.LANCZOS) for i in lista]
    a=Image.new('RGB',(sum(i.width for i in lista),alto))
    x=0
    for i in lista:a.paste(i,(x,0));x+=i.width
    return a
def guarda(i,s):i.save(l/(s+'.jpg'),quality=96,subsampling=0)
def celda(i,j,k):
    x=600*j;y=618*k
    return i.crop((x,y,x+598,y+598))
def foto(s):return abre(next((p/'fotos').glob(s+'*')))
def visor(s):return abre(l/('visor-geo-'+s+'.jpg'))
def modelo(s):return abre(d/'servicio'/('LOD0-'+s+'.png'))
def entrega():
    pelo=visor('pelo')
    cara=visor('cara')
    for s,k in [('01',['frente','espalda','lado']),('02',['tres','posterior'])]:
        a=foto(s)
        guarda(junta(i for j,v in enumerate(k) for i in (a.crop((round(j*a.width/len(k)),0,round((j+1)*a.width/len(k)),a.height)),modelo(v))), 'uniforme-'+s)
    guarda(junta(map(modelo,['torso','dorso','casco'])),'equipo')
    guarda(junta(map(modelo,['mano','rodillas'])),'detalle')
    guarda(junta([foto('03'),celda(pelo,0,1),celda(cara,2,2)]),'retrato')
    guarda(junta([foto('04'),celda(pelo,1,1)]),'perfil')
    guarda(junta([foto('05'),junta([celda(pelo,k,1) for k in (2,3)])]),'cabello')
    a=foto('03')
    y=573 if n=="Isidro" else 621
    ojos=[a.crop((228,y-127,858,y+83))]
    mirada=visor('ojos')
    for j in range(3):
        ojos.append(celda(mirada,j,0).crop((20,297,578,483)))
    junta(ojos,False).save(l/'ojos.png')
    vista=junta([celda(pelo,k,j) for j in (1,0) for k in range(4)])
    vista.resize((8*152,152),Image.Resampling.LANCZOS).save(l/'distancia.png')
    for i in ('03','04'):(l/('gris-'+i+'.png')).write_bytes((d/('gris-'+i+'.png')).read_bytes())
    for i in ('frente','perfil'):
        (l/('gris-'+i+'.png')).write_bytes((d/('gris-'+i+'.png')).read_bytes())
if __name__=='__main__':entrega()

def arcilla():
    # El material de encaje puede salir cálido. Pasar solo el modelo a gris.
    for vista in ['frente','perfil']:
        a=abre(d/f'gris-{vista}.png')
        w=a.width//2
        a.paste(a.crop((w,0,2*w,a.height)).convert('L').convert('RGB'),(w,0))
        a.save(l/f'gris-{vista}.png')
    for num in ['03','04']:
        (l/f'encima-{num}.png').write_bytes((d/f'gris-{num}.png').read_bytes())
    if n=='Isidro':
        junta(abre(Path('Personajes',k,'laminas/gris-frente.png')) for k in ['Dalia','Isidro']).save('Registro/geo-di/gris.png')
if __name__=='__main__':arcilla()
