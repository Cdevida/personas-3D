"""Muestra de 07 en cuatro orientaciones contiguas. La trama también coincide en los bordes."""
from fichero import SAL,carpeta,ficha,base
import numpy as np, shutil
from PIL import Image,ImageFilter
from pathlib import Path
im=Image.open(next(Path(carpeta,'fotos').glob('07*.png'))).convert('RGB')
w,h=im.size
print(w,h)
c=im.crop((int(w*.014),int(h*ficha.muestra[0]),int(w*.985),int(h*ficha.muestra[1])))
# La macro tiene un paso de unos 7 píxeles en Pilar y 10 en Iago.
# Desplazar tiras del rollo sin invertir trama ni urdimbre. Fundir sólo un cuadro.
u=np.asarray(c,dtype=float)
paso=10 if ficha.barba else 7
u=u[:,:144*paso]
alto=12*paso
a=np.zeros((144*paso,144*paso,3))
for i in range(12):
 j=(i*37+9)%144
 tira=np.roll(u,j*paso,axis=1)
 inicio=(i*paso*3)%(len(u)-alto-paso)
 a[i*alto:(i+1)*alto]=tira[inicio:inicio+alto]
for i in range(12):
 j=(i*37+9)%144
 inicio=(i*paso*3)%(len(u)-alto-paso)
 t=np.arange(paso)[:,None,None]/paso
 k=((i+1)*alto+np.arange(paso))%len(a)
 a[k]=t*a[k]+(1-t)*np.roll(u,j*paso,axis=1)[inicio+alto:inicio+alto+paso]
# Ajustar el contraste de la macro al tejido de la manga, sin blanquear los claros.
a=np.clip((a-a.mean((0,1)))*.74+([90,85,75] if ficha.barba else [95,87,76]),0,255).astype('uint8')
for n in ('pique_c','pique_n','sarga_c','sarga_n','cuero_n','nailon_n'):
 shutil.copyfile(base+'/datos/'+n+'.png',SAL+n+'.png')
Image.new('RGBA',(8,8)).save(SAL+'bordado.png')
Image.new('RGB',(8,8),(128,128,255)).save(SAL+'bordado_n.png')
for t in (4096,2048,1024,512):
 p=Path(SAL,'tex_'+str(t));p.mkdir(exist_ok=True)
 o=Image.fromarray(a);o.thumbnail((t,t),Image.Resampling.LANCZOS)
 o.save(p/'boscoso.jpg',quality=96,subsampling=0)
# Misma cincha y tapeta en los dos equipos. La macro de Pilar conserva mejor la trama.
modelo=Image.open(next((Path(carpeta).parent/'Pilar'/'fotos').glob('07*.png'))).convert('RGB')
for nombre,caja in [('tapadera',(50,501,209,626)),('cinta',(105,392,193,433)),('bolson',(74,514,162,560))]:
 a=np.asarray(modelo.crop(caja))
 if nombre!='tapadera':
  a=np.concatenate([a,a[:,::-1]],1)
  a=np.concatenate([a,a[::-1]])
 if nombre!='tapadera':
  a=np.clip([104,99,78]+(a.astype(float)-a.mean((0,1)))*.41,0,255).astype('uint8')
  a=np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(1.1)))
 for t in (4096,2048,1024,512):Image.fromarray(a).save(Path(SAL,'tex_'+str(t),nombre+'.jpg'),quality=98,subsampling=0)
# Grano fino y motas de polvo sobre el ante.
r=np.random.default_rng(108)
ante=Image.fromarray(np.clip(r.normal(235,12,(512,512)),149,255).astype('uint8'))
for t in (4096,2048,1024,512):ante.save(Path(SAL,'tex_'+str(t),'ante.jpg'),quality=92)
