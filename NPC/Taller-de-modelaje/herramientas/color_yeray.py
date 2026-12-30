"""Trasplante facial sobre la copia aprobada. No se repintan el cuerpo ni las láminas."""
from pathlib import Path
import sys,struct,os,runpy,json
from io import BytesIO
from PIL import Image,ImageFilter
import numpy as np
nivel=sys.argv.pop()
from comprueba import lee,dat
p=Path('Personajes/Yeray')
f=runpy.run_path(str(p/'ficha.py'))
base=Path('Registro/antes-cara-yeray/modelo')
ruta=next(base.glob('*_'+nivel+'.glb'))
g,b=lee(ruta)
h,o=lee(Path(os.environ['TMPDIR'])/ruta.name)
def bloque(g,b,i):
    v=g['bufferViews'][i]
    a=v.get('byteOffset',0)
    return b[a:a+v['byteLength']]
def paso(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def mapa(i):
    im=Image.open(BytesIO(bloque(g,b,g['images'][i]['bufferView']))).convert('RGB')
    c=np.array(im)
    if i==0:suave=np.asarray(im.filter(ImageFilter.GaussianBlur(max(1,im.height/680))))
    xyz=np.load(p/'datos/cara-nueva.npy',mmap_mode='r')[::-1]
    azar=np.random.default_rng(954)
    for j in range(0,im.height,96):
        m=slice(j,j+96)
        filas=(np.arange(j,min(j+96,im.height))+.5)*len(xyz)/im.height
        columnas=(np.arange(im.width)+.5)*xyz.shape[1]/im.width
        x,y,z=np.nan_to_num(xyz[filas.astype(int)[:,None],columnas.astype(int)]).transpose(2,0,1)*1000
        a=np.abs(x)
        zona=paso(-58,-99,y)*paso(62,34,z)*paso(-137,-113,z)
        rgb=c[m].astype('f')
        if i==1:
            nuevo=[128,128,255]+(rgb-[128,128,255])*.55
        else:
            poro=np.clip((rgb-suave[m]).mean(2),-10,10)
            nuevo=np.array(f['trigueno'])+poro[...,None]*.72
            # Rubor difuso, sin información de luz de la foto.
            rubor=np.exp(-((a-39)/27)**2-((z+31)/23)**2)
            nuevo+=rubor[...,None]*[6,-1,5]
            barba=paso(-38,-90,z)*paso(65,49,a)
            nuevo+=barba[...,None]*f['sombra_afeitado']*[-17,-10,-6]
            # Bermellón fino en las comisuras, sin un perfil dibujado.
            radio=10.4-7.9*(a/30)**2
            labio=paso(radio+2,radio-3,abs(z+72.7-3*(a/30)**2))*paso(31,22,a)
            nuevo+=labio[...,None]*[-10,-21,-12]
            bigote=paso(-46,-55,z)*paso(-70,-58,z)*paso(31,19,a)
            foliculos=azar.random(x.shape)<.055
            nuevo-=((barba+bigote)*(1-labio)*(foliculos*19+2))[...,None]*[1,.9,.72]
            # Mucosa interior de los orificios y del borde húmedo de la boca.
            fosa=paso(6,2,abs(a-10.6))*paso(-169,-165,y)*paso(-151,-155,y)*paso(-39,-42,z)*paso(-47,-44,z)
            interior=paso(-160,-154,y)*paso(26,12,a)*paso(6,1,abs(z+70))
            nuevo-=(fosa+.62*interior)[...,None]*[102,90,74]
            for u,v,r in f['lunares']:
                marca=np.exp(-((551+3.1*x-u)**2+(496-3.1*z-v)**2)/(r*r))
                nuevo-=marca[...,None]*[47,40,33]
        c[m]=np.clip(rgb+zona[...,None]*(nuevo-rgb),0,255)
    salida=BytesIO()
    Image.fromarray(c).save(salida,'JPEG',quality=96,subsampling=0)
    return salida.getvalue()
cambios={g['images'][i]['bufferView']:mapa(i) for i in [0,1]}
def piezas(g):
    return {g['materials'][z['material']]['name']:z for z in g['meshes'][0]['primitives']}
assert np.array_equal(dat(g,b,g['skins'][0]['inverseBindMatrices']),dat(h,o,h['skins'][0]['inverseBindMatrices']))
def copia(j):
    a=h['accessors'][j]
    k=len(g['bufferViews'])
    g['bufferViews'].append(dict(h['bufferViews'][a['bufferView']]))
    cambios[k]=bloque(h,o,a['bufferView'])
    g['accessors'].append(dict(a,bufferView=k))
    return len(g['accessors'])-1
for n,q in piezas(g).items():
    if n not in ('cabeza','cuerpo','ojos','pestanas','ceja','lengua','esmalte_dental','dientes','paladar'):continue
    r=piezas(h)[n]
    def grupo(d):return {k:copia(j) for k,j in d.items()}
    q.update(indices=copia(r['indices']),attributes=grupo(r['attributes']),targets=[grupo(d) for d in r['targets']])
for mat in g['materials']:
    if mat['name']=='ojos':
        mat['pbrMetallicRoughness']['roughnessFactor']=.24
        mat['extensions']={'KHR_materials_specular':{'specularFactor':1.}}
    if mat['name']=='pestanas':mat['pbrMetallicRoughness']['baseColorFactor'][3]=.72
g['meshes'][0]['extras']=h['meshes'][0]['extras']
g['scenes'][0]['extras']['barbilla']=h['scenes'][0]['extras']['barbilla']
# Eliminar accesores antiguos y compactar las vistas compartidas.
usados={}
def indice(j):
    if j not in usados:usados[j]=len(usados)
    return usados[j]
for m in g['meshes']:
    for q in m['primitives']:
        q['indices']=indice(q['indices'])
        for d in [q['attributes'],*q.get('targets',[])]:
            for k in d:d[k]=indice(d[k])
for a in g['animations']:
    for s in a['samplers']:
        for k in ('input','output'):s[k]=indice(s[k])
for s in g['skins']:s['inverseBindMatrices']=indice(s['inverseBindMatrices'])
g['accessors']=[g['accessors'][i] for i in usados]
vistas={}
nuevo=bytearray()
for d in g['accessors']+g['images']:
    j=d['bufferView']
    if j not in vistas:
        bloque_n=cambios[j] if j in cambios else bloque(g,b,j)
        vistas[j]=dict(g['bufferViews'][j],byteOffset=len(nuevo),byteLength=len(bloque_n))
        nuevo.extend(bloque_n)
        nuevo.extend(bytes(-len(nuevo)%4))
g['bufferViews']=list(vistas.values())
indices={j:k for k,j in enumerate(vistas)}
for d in g['accessors']+g['images']:d['bufferView']=indices[d['bufferView']]
g['buffers'][0]['byteLength']=len(nuevo)
cab=json.dumps(g,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
cab+=b' '*(-len(cab)%4)
destino=p/'datos'/('prueba-'+nivel+'.glb')
with destino.open('wb') as archivo:
    archivo.write(struct.pack('<4sIII4s',b'glTF',2,28+len(cab)+len(nuevo),len(cab),b'JSON'))
    archivo.write(cab)
    archivo.write(struct.pack('<I4s',len(nuevo),b'BIN\0'))
    archivo.write(nuevo)
