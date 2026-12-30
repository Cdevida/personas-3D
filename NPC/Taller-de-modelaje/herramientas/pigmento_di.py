"""Pigmentos de los dos cortes. Una curva global para toda la piel de cada persona."""
import numpy as np,io
from PIL import Image,ImageEnhance
from pigmento_bd import paso

def cuero(base,ficha,oz):
    pix=np.array(Image.open(base/'piel_cabeza.png'),dtype='f')
    mapa=np.load(base/'mapa.npy',mmap_mode='r')[::-1]
    r=np.random.default_rng(160337)
    h=ficha['sexo']=='H'
    for i in range(0,len(pix),120):
        x,y,z=mapa[i:i+120].transpose(2,0,1)
        z=z-oz
        az=np.degrees(np.arctan2(x,ficha['craneo']-y))
        el=np.degrees(np.arctan2(z-.012,np.hypot(x,y-ficha['craneo'])))
        borde=np.interp(abs(az),[0,20,36,49,60,67,76,88,102,115,130,155,180],ficha['linea'])
        t=el-borde+.9*np.sin(az*.37)+r.normal(0,1.3,x.shape)
        sien=paso(42,71,abs(az))*paso(113,81,abs(az))*paso(52,21,el)
        densidad=paso(-3,6,t)*paso(-.086,-.06,z)
        a=pix[i:i+120]
        if h:
            tono=np.array([137,109,91])+r.normal(0,35,x.shape)[...,None]+sien[...,None]*[47,60,68]
            densidad*=1-.34*paso(48,85,el)
        else:
            # Cuero entre los surcos y pelo fino junto a la línea del nacimiento.
            tono=np.array([42,31,26])+r.normal(0,13,x.shape)[...,None]
            labio=np.exp(-(abs(x)/.025)**4-((z+ficha['labio'])/.008)**2)*paso(-.109,-.13,y)
            a+=np.nan_to_num(labio[...,None]*([-22,10,19]+paso(-.064,-.074,z)[...,None]*[30,6,6]))
        a+=np.nan_to_num((tono-a)*densidad[...,None])
    return Image.fromarray(np.uint8(pix.clip(0,255)))

def aplica(g,b,cambios,im,ficha):
    for o in g['images']:
        if o.get('name') not in ('piel_cabeza','piel_cuerpo'):continue
        i=o['bufferView'];v=g['bufferViews'][i];a=v.get('byteOffset',0)
        foto=Image.open(io.BytesIO(b[a:a+v['byteLength']]))
        if o['name']=='piel_cabeza':foto=im.resize(foto.size,Image.Resampling.LANCZOS)
        foto=ImageEnhance.Color(foto).enhance(ficha['saturacion'] if o['name']=='piel_cabeza' else ficha['saturacion']/.89)
        foto=foto.point([min(255,round(i*k)) for k in ficha['balance'] for i in range(256)])
        salida=io.BytesIO()
        foto.save(salida,'JPEG',quality=96,subsampling=0)
        cambios[i]=salida.getvalue()
