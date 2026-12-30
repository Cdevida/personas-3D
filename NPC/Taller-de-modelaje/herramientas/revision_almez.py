"""Conserva las láminas instaladas y calibra la piel en el espacio de la malla."""
import os,sys,json,struct
from pathlib import Path
from io import BytesIO
from PIL import Image,ImageFilter
import numpy as np
nombre,nivel=sys.argv[1:]
sys.argv=sys.argv[:1]
from comprueba import lee,dat
p=Path('Personajes')/nombre
d=p/'datos'
base=d/'con-laminas'
ella=nombre=='Aminata'
original=next(base.glob('*_'+nivel+'.glb'))
ruta=p/'modelo'/original.name
g,b=lee(Path(os.environ['TMPDIR'])/original.name)
h,o=lee(original)
s,l=lee(next(base.glob('*_LOD0.glb')))
cambios={}
def bloque(g,b,i):
    v=g['bufferViews'][i]
    a=v.get('byteOffset',0)
    return b[a:a+v['byteLength']]
def imagen(g,b,i):
    return bloque(g,b,g['images'][i]['bufferView'])
def paso(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def tono(i):
    im=Image.open(BytesIO(imagen(s,l,i))).convert('RGB')
    tam=Image.open(BytesIO(imagen(g,b,i))).size
    if i in (0,1):
        mapa=np.load(d/'mapa.npy',mmap_mode='r')[::-1]
        oz=float(np.load(d/'anatomia.npz')['oz'])
        suave=im.filter(ImageFilter.GaussianBlur(6))
    else:mapa=np.load(d/'brazo.npy',mmap_mode='r')[::-1]
    c=np.array(im)
    for fila in range(0,im.height,128):
        m=slice(fila,fila+128)
        j=np.arange(fila,min(fila+128,im.height))*len(mapa)//im.height
        xyz=mapa[j[:,None],np.arange(im.width)*mapa.shape[1]//im.width]
        x,y,z=np.nan_to_num(xyz).transpose(2,0,1)
        rgb=c[m].astype('f')
        if i==2:
            brazo=np.isfinite(xyz[:,:,0])
            palma=paso(0,.015,y)*paso(.012,-.025,z)
            rgb+=brazo[...,None]*([36,19,6] if ella else [11,7,5])
            if ella:rgb+=palma[...,None]*[5,3,2]
        else:
            z=z-oz
            a=abs(x)
            delante=paso(-.065,-.11,y)
            def zona(cx,cz,rx,rz):
                return np.exp(-((a-cx)/rx)**2-((z-cz)/rz)**2)*delante
            mej=zona(.038,-.025,.024,.021)
            mandibula=zona(.046,-.074,.027,.028)
            # El surco de la foto se había grabado a la vez en albedo y normales.
            valle=paso(.023,.031,a)*paso(.051,.042,a)*paso(-.034,-.047,z)*paso(-.078,-.069,z)*delante
            if i==1:
                rgb+=([128,128,255]-rgb)*valle[...,None]*.96
            elif ella:
                rgb-=mej[...,None]*[12,12,12]
                rgb+=zona(.036,-.048,.024,.015)[...,None]*[12,8,7]
                rgb+=mandibula[...,None]*[0,3,5]
                rgb+=mandibula[...,None]*np.tanh(x[:, :, None]*60)*[9,6,6]
                peso=zona(0,.018,.019,.022)
                rgb+=(np.asarray(suave)[m]-rgb)*peso[...,None]*.6
            else:
                rgb+=(np.asarray(suave)[m]-rgb)*valle[...,None]*.97
                rgb+=zona(0,.035,.04,.019)[...,None]*[5,8,8]
                rgb-=mej[...,None]*[10,8,11]
                rgb+=mej[...,None]*np.tanh(x[:,:,None]*55)*[8,7,7]
                rgb+=mandibula[...,None]*[67,51,43]
                rgb+=mandibula[...,None]*np.tanh(x[:, :, None]*60)*[16,13,9]
                rgb-=zona(.042,-.046,.028,.018)[...,None]*[22,20,23]
                rgb+=zona(0,-.074,.020,.011)[...,None]*[-14,-3,-5]
                rgb-=zona(.018,-.060,.019,.016)[...,None]*[23,23,15]
                rgb-=zona(.014,-.085,.020,.013)[...,None]*[11,14,9]
                rgb+=zona(.027,-.036,.016,.018)[...,None]*[-4,0,-6]
                # Levantar la sombra pintada del arco sin borrar las hebras de geometría.
                arco=paso(.004,.012,a)*paso(.065,.052,a)*paso(.004,.011,z)*paso(.033,.023,z)*delante
                rgb+=arco[...,None]*paso(141,40,rgb[:,:,0])[...,None]*[48,30,22]
        c[m]=np.clip(rgb,0,255)
    salida=BytesIO()
    Image.fromarray(c).resize(tam,Image.Resampling.LANCZOS).save(salida,'JPEG',quality=95,subsampling=0)
    return salida.getvalue()

def pelo(g):
    return {g['materials'][q['material']]['name']:q for q in g['meshes'][0]['primitives'] if g['materials'][q['material']]['name'] in ('brillo','mechon')}
def copia(i,j,color=False):
    a=g['accessors'][i]
    src=h['accessors'][j]
    datos=dat(h,o,j).copy()
    if color and not ella:
        k=paso(.032,.21,datos[:,0])
        datos[:,:3]=np.clip(datos[:,:3]*(1+k[:,None]*[.55,.47,.36]),0,1)
    assert a['componentType']==src['componentType']
    a['count']=len(datos)
    if 'min' in a:a.update(min=datos.min(0).tolist(),max=datos.max(0).tolist())
    cambios[a['bufferView']]=datos.tobytes()
for nombre_mat,q in pelo(g).items():
    r=pelo(h)[nombre_mat]
    g['materials'][q['material']]=h['materials'][r['material']]
    for k,j in r['attributes'].items():
        if k not in q['attributes']:
            q['attributes'][k]=len(g['accessors'])
            g['accessors'].append(dict(h['accessors'][j],bufferView=len(g['bufferViews'])))
            g['bufferViews'].append(dict(buffer=0,target=34962,byteLength=0))
        copia(q['attributes'][k],j,k=='COLOR_0')
    copia(q['indices'],r['indices'])
    for x,y in zip(q['targets'],r['targets'],strict=True):copia(x['POSITION'],y['POSITION'])
for i in [6,7]:
    cambios[g['images'][i]['bufferView']]=imagen(h,o,i)
    g['images'][i]['mimeType']=h['images'][i]['mimeType']
for i in ([0,2] if ella else [0,1,2]):
    cambios[g['images'][i]['bufferView']]=tono(i)
    g['images'][i]['mimeType']='image/jpeg'
if not ella:
    next(m for m in g["materials"] if m["name"]=="pestanas")["pbrMetallicRoughness"]["baseColorFactor"][3]=.56
nuevo=bytearray()
for j,v in enumerate(g['bufferViews']):
    bloque_n=cambios[j] if j in cambios else bloque(g,b,j)
    v.update(byteOffset=len(nuevo),byteLength=len(bloque_n))
    nuevo.extend(bloque_n)
    nuevo.extend(bytes(-len(nuevo)%4))
g['buffers'][0]['byteLength']=len(nuevo)
cab=json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
cab+=b' '*(-len(cab)%4)
temporal=ruta.with_suffix('.temporal')
with temporal.open('wb') as f:
    f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(cab)+len(nuevo),len(cab),b'JSON'))
    f.write(cab)
    f.write(struct.pack('<I4s',len(nuevo),b'BIN\0'))
    f.write(nuevo)
g,b=lee(temporal)
for i in [6,7]:assert imagen(g,b,i)==imagen(h,o,i)
# Los originales antiguos usaban otra postura en los niveles ligeros. Unificar con el LOD0 instalado.
def liga(g,b):return dat(g,b,g['skins'][0]['inverseBindMatrices'])
assert np.array_equal(liga(g,b),liga(s,l))
assert np.max(abs(liga(g,b)[5]-liga(h,o)[5]))<.00002
for k,q in pelo(g).items():
    r=pelo(h)[k]
    for t,j in q['attributes'].items():
        if ella or t!='COLOR_0':assert np.array_equal(dat(g,b,j),dat(h,o,r['attributes'][t]))
    assert np.array_equal(dat(g,b,q['indices']),dat(h,o,r['indices']))
def cuenta(lista):return sum(g['accessors'][q['indices']]['count']//3 for q in lista)
total=cuenta(g['meshes'][0]['primitives'])
cabello=cuenta(pelo(g).values())
print(ruta,total,'triángulos, pelo conservado',cabello)
assert cabello<=18000 and total<={'LOD0':90000,'LOD1':40000,'LOD2':15000}.get(nivel,1000000)
temporal.replace(ruta)
