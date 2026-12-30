"""Lámina de muestras de Estudio, risa y registro de las pruebas estáticas."""
import json,struct
from PIL import Image,ImageDraw,ImageFont
from color_nispero import p,d,ficha,muestra,np
l=p/'laminas'
def cuenta(n):
    with open(d/('control-'+n+'.glb'),'rb') as f:
        f.seek(12)
        tam=struct.unpack('<I',f.read(4))[0]
        f.seek(20)
        a=json.loads(f.read(tam))
    return sum(a['accessors'][t['indices']]['count']//3 for m in a['meshes'] for t in m['primitives'])
fuente=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
tablero=Image.new('RGB',(1800,1020),'#232830')
t=ImageDraw.Draw(tablero)
foto=Image.open(p/'fotos/03-cara-frente.png')
visor=Image.open(l/'visor-cara.jpg')
for i,(nombre,img) in enumerate([('Foto',foto),('Blender',Image.open(d/'frente.png')),('Estudio',visor.crop((0,0,600,600)))]):
    coords=ficha.muestras if i!=2 else ficha.visor
    k=22 if i!=2 else 14
    datos=muestra(img,coords,k)
    a=img.convert('RGB')
    for x,y in coords:ImageDraw.Draw(a).rectangle((x-k,y-k,x+k,y+k),outline='#92f8db',width=2)
    a.thumbnail((600,800))
    tablero.paste(a,(600*i+(600-a.width)//2,10+(800-a.height)//2))
    t.text((600*i+58,826),nombre,font=fuente)
    for j,(u,v) in enumerate(zip(['Frente','Mejilla','Cuello'],datos)):
        y=866+j*44
        t.rectangle((600*i+58,y,600*i+105,y+30),fill=tuple(v.round().astype(int)))
        t.text((600*i+128,y+2),u+'   '+str(v.round(1)),font=fuente)
tablero.save(l/'color.png')
risa=Image.new('RGB',(1720,860))
risa.paste(Image.open(d/'risa.png'))
risa.paste(visor.crop((1806,0,2406,600)).resize((860,860)),(860,0))
risa.save(l/'risa.png')
if getattr(ficha,'maduro',0):
    flex=Image.new('RGB',(1800,900))
    for i,n in enumerate(['sentado','agachado']):flex.paste(Image.open(d/(n+'.png')),(900*i,0))
    flex.save(l/'flexion.png')
texto='Triángulos de las copias estáticas de inspección, sin niveles de juego.\n'
for n in ('cara','risa'):texto+=n+' '+str(cuenta(n))+'\n'
print(texto)
(d/'estudio.txt').write_text(texto)

def par_completo(n,referencia,caja):
    # Mantener los dos extremos aunque el ancho de la fotografía difiera del render.
    a=Image.open(p/'fotos'/referencia).convert('RGB').crop(caja)
    b=Image.open(d/(n+'.png')).convert('RGB')
    a=a.resize((round(a.width*b.height/a.height),b.height))
    ancho=max(a.width,b.width)+16
    par=Image.new('RGB',(2*ancho,b.height))
    for j,img in enumerate([a,b]):
        par.paste(img.getpixel((0,0)),(j*ancho,0,(j+1)*ancho,b.height))
        par.paste(img,(j*ancho+(ancho-img.width)//2,0))
    par.save(l/(n+'-par.png'))
par_completo('cuerpo','01-cuerpo.png',ficha.recorte_cuerpo)
par_completo('costado','01-cuerpo.png',ficha.recorte_perfil)
par_completo('mano','06-manos.png',ficha.recorte_mano)
mano=Image.open(d/'mano.png')
zonas=[(232,350),(232,675)]
with (d/'color.txt').open('a') as f:
    f.write('Blender. Antebrazo y dorso en mano.png, cuadrados de 44 px centrados en '+str(zonas)+'\n'+str(muestra(mano,zonas,22).round(1))+'\n')
a=np.load(d/'anatomia.npz')
z=a['x'][np.unique(a['caras']),2]
q=a['q']
medidas=[f'Altura de la malla en reposo {np.ptp(z):.4f} m.',f'Distancia entre hombros {100*np.linalg.norm(q[11]-q[34])/ficha.altura:.2f} % de la talla.']
for j in (11,34):
    u,v=np.diff(q[j:j+3],axis=0)
    medidas.append(f'Codo {j}. Flexión {np.degrees(np.arccos(u@v/np.linalg.norm(u)/np.linalg.norm(v))):.2f}°.')
(d/'estudio.txt').write_text(texto+'\n'.join(medidas)+'\n')
