import os,functools,ctypes,sys,io,json,struct
from PIL import Image,ImageDraw
import numpy as np
pintar=ctypes.CDLL('/tmp/pintaraccion.so').pintar
pintar.restype=None
def matriz(a):return np.array(a,'f').reshape(-1,4,4).transpose(0,2,1)
@functools.lru_cache(maxsize=4)
def cargar(id):
 b=open(f'../Personajes/{id}/{id}_LOD0.glb','rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 g=json.loads(b[20:20+n])
 def datos(i):
  v=g['bufferViews'][i];o=28+n+v.get('byteOffset',0)
  return b[o:o+v['byteLength']]
 def lee(i):
  a=g['accessors'][i]
  return np.frombuffer(datos(a['bufferView']),{5121:'B',5123:'H',5125:'I',5126:'f'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 inv=matriz(lee(g['skins'][0]['inverseBindMatrices']))
 partes=[]
 for m in g['meshes']:
  for p in m['primitives']:
   a=p['attributes']
   if 'JOINTS_0' not in a:continue
   mat=g['materials'][p['material']]['pbrMetallicRoughness']
   if 'baseColorTexture' in mat:
    im=g['images'][g['textures'][mat['baseColorTexture']['index']]['source']]
    tex=np.asarray(Image.open(io.BytesIO(datos(im['bufferView']))).convert('RGBA'))
   else:tex=np.array([[mat.get('baseColorFactor',[.1,.07,.05,1])]])**.45*255
   if 'COLOR_0'in a:
    tex=tex.copy();tex[:,:,:3]=tex[:,:,:3]*lee(a['COLOR_0'])[:,:3].mean(axis=0)**.45
   pos=lee(a['POSITION']);pesos=lee(a['WEIGHTS_0']);j=lee(a['JOINTS_0'])
   uv=lee(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(pos),2),'f')
   formas={}
   for nombre,objetivo in zip(m.get('extras',{}).get('targetNames',[]),p.get('targets',[])):
    ref=objetivo.get('POSITION')
    if ref==None:continue
    datosForma=g['accessors'][ref]
    if 'bufferView' in datosForma:formas[nombre]=lee(ref)
    elif 'sparse' in datosForma:
     a=datosForma['sparse'];indices=a['indices'];valores=a['values']
     ind=np.frombuffer(datos(indices['bufferView']),{5121:'B',5123:'H',5125:'I'}[indices['componentType']],count=a['count'],offset=indices.get('byteOffset',0))
     formas[nombre]=np.zeros_like(pos)
     formas[nombre][ind]=np.frombuffer(datos(valores['bufferView']),'f',count=3*a['count'],offset=valores.get('byteOffset',0)).reshape(-1,3)
   partes.append((pos,j,pesos,lee(p['indices']).astype('i'),uv,tex.astype('B'),formas))
 return inv,partes
objetos={};anterior=None;filas={}
for linea in sys.stdin:
 a=json.loads(linea);nombre=a['nombre']
 if 'partes'in a:
  objetos[nombre]=[(np.array(p,'f').reshape(-1,3),np.array(c,'i'),np.zeros((len(p)//3,2),'f'),np.array([[[v>>16,v>>8&255,v&255,255]]],'B'))for p,c,v in a['partes']]
  continue
 id=a['id']
 if anterior!=id:inv,partes=cargar(id);anterior=id
 W,H=450,660
 fila=Image.new('RGB',(len(a['fotos'])*W,H))
 for i,f in enumerate(a['fotos']):
  huesos=matriz(f['h'])@inv
  pared='muro'in nombre or 'descolgar'in nombre
  ang=-2.11 if pared else -.97;co,si=np.cos(ang),np.sin(ang)
  altura=2.72 if 'saltar'in nombre or "bate"in nombre or "batazo"in nombre else 2.06
  lugares=matriz(f['h'])[:52,:3,3]
  if pared:altura=4.22
  if nombre in ('levantar_las_manos','batazo_de_arriba'):altura=2.86
  if nombre=='mano_asomarse_y_cubrirse':
   co,si=.5,(.866 if 'Lucia'in id or 'Carmen'in id else -.866)
  if nombre.startswith('mano_') and 'bat' in nombre:
   x,y,z=np.array(f['cerca'])-lugares[3]
   ang=np.arctan2(x,z)
   co,si=np.cos(ang),np.sin(ang)
  if nombre=='aros':co,si=-.983,.184
  if nombre=='asomarse_y_cubrirse':
   co,si=.946,(.324 if 'Lucia'in id or 'Carmen'in id else -.324)
  if nombre=='saltar_desde_alto':altura=3.12
  if 'otro' in f:
   co,si=.43,-.903;altura=2.34
   if 'espos' in nombre:co,si=-.617,-.787
   if nombre=='proteger_a_otro':co,si=.72,-.694
   lugares=np.concatenate((lugares,matriz(f['otro'])[:52,:3,3]))
  if f['objetos']:
   for obj,m in f['objetos']:
    if obj in ['bate','pistola']:
     M=matriz(m)[0]
     punta=M[:3,3]+(M[:3,1]*.664 if obj=='bate' else M[:3,2]*.14)
     lugares=np.vstack((lugares,punta))
  ancho=lugares@np.array([-co,0,si])
  altura=max(altura,(np.ptp(ancho)+.32)*H/W)
  escala=H/altura
  cam=np.array([[-co,0,si],[.105*si,-1,.105*co],[si,.105,co]],'f')*escala
  centro=np.array(f['pel'],'f');centro[1]=altura*.443
  eje=np.array([-co,0,si])
  centro+=(.5*(ancho.min()+ancho.max())-centro@eje)*eje
  if 'lado' in f:
   M=matriz(f['objetos'][0][1])[0]
   a=f['lado']*1.41
   cam=np.array([[-np.cos(a),0,np.sin(a)],[-.11*np.sin(a),-1,-.11*np.cos(a)],[np.sin(a),-.11,np.cos(a)]],'f')@M[:3,:3].T*escala
  if f.get("cerca"):
   centro=np.array(f['cerca']);cam*=altura/(1.09 if "caer" in nombre or "tirarse" in nombre or "empujon" in nombre or "tambalearse" in nombre else .305 if "lado" in f else .39)
  im=Image.new('RGB',(W,H),'#e9edf0');d=ImageDraw.Draw(im)
  d.rectangle((0,H*.834,W,H),fill='#cdd3d6')
  d.ellipse((W*.14,H*.92,W*.86,H*.958),fill='#b5bec2')
  imagen=np.array(im);fondo=np.full((H,W),-1e5,'f')
  def dibuja(p,c,uv,tex):
   xy=np.ascontiguousarray((p-centro)@cam.T+[W/2,H/2,0],'f')
   ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
   pintar(W,H,ptr(imagen),ptr(fondo),c.size//3,ptr(c),ptr(xy),ptr(uv),tex.shape[1],tex.shape[0],ptr(tex))
  reparto=[(huesos,partes,f['cara'])]
  if 'otro'in f:
   invB,partesB=cargar(f['idOtro'])
   reparto.append((matriz(f['otro'])@invB,partesB,f['caraB']))
  for huesos,piezas,cara in reparto:
   for pos,j,pesos,c,uv,tex,formas in piezas:
    for forma,valor in cara.items():
     if forma in formas and valor:pos=pos+formas[forma]*valor
    M=np.einsum('ijkl,ij->ikl',huesos[j,:3,:],pesos)
    dibuja(np.einsum('ijk,ik->ij',M[:,:,:3],pos)+M[:,:,3],c,uv,tex)
  for obj,m in f['objetos']:
   M=matriz(m)[0]
   for pos,c,uv,tex in objetos[obj]:dibuja(pos@M[:3,:3].T+M[:3,3],c,uv,tex)
  fila.paste(Image.fromarray(imagen),(i*W,0))
 filas.setdefault(nombre,[]).append(fila.resize((fila.width//2,H//2),Image.Resampling.LANCZOS))
 if os.getenv('PILOTO') or len(filas[nombre])%2==0:
  fotos=filas[nombre];im=Image.new('RGB',(fila.width//2,H*len(fotos)//2))
  for k,foto in enumerate(fotos):im.paste(foto,(0,k*H//2))
  im.save((os.getenv('SALIDA') or ('/tmp/' if nombre.startswith('pareja_') else 'Tiras/'))+nombre+'.jpg',quality=93)
