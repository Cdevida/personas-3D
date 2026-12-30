"""Pigmento de pelo en el atlas de piel. Color de Estudio común a cara y extremidades."""
import numpy as np,io
from PIL import Image,ImageEnhance
def paso(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def cuero(base,ficha,oz):
    im=Image.open(base/'piel_cabeza.png')
    pix=np.array(im,dtype='f')
    mapa=np.load(base/'mapa.npy',mmap_mode='r')[::-1]
    r=np.random.default_rng(160206)
    h=ficha['barba']
    for i in range(0,len(pix),120):
        x,y,z=mapa[i:i+120].transpose(2,0,1)
        z=z-oz
        az=np.degrees(np.arctan2(x,ficha['craneo']-y))
        el=np.degrees(np.arctan2(z-.012,np.hypot(x,y-ficha['craneo'])))
        borde=np.interp(abs(az),[0,20,36,49,60,67,76,88,102,115,130,155,180],ficha['linea'])
        t=el-borde+1.6*np.sin(az*.33)+r.normal(0,1.3,x.shape)
        sien=paso(42,71,abs(az))*paso(113,81,abs(az))*paso(52,21,el)
        claro=paso(57,85,el)*.26 if h else 0
        densidad=paso(-3,6,t)*paso(-.083,-.058,z)*(1-claro)
        tono=np.array([35,30,27] if h else [56,35,25])+r.normal(0,17,x.shape)[...,None]
        if h:tono+=sien[...,None]*r.uniform(4,75,x.shape)[...,None]
        a=pix[i:i+120]
        if h:
            # Retirar la huella de mucosa del bigote y ceñirla al cierre real.
            def labio(c,w):return np.exp(-(abs(x)/.025)**4-((z+c)/w)**2)*paso(-.109,-.13,y)
            a+=np.nan_to_num((labio(.069,.0075)-.68*labio(.077,.006))[...,None]*[12,45,23])
            a+=np.nan_to_num((sien*paso(-1,5,t))[...,None]*r.normal(0,8,x.shape)[...,None])
        a+=np.nan_to_num((tono-a)*densidad[...,None])
    return Image.fromarray(np.uint8(pix.clip(0,255)))
def aplica(g,b,cambios,im,ficha):
    for o in g['images']:
        if o.get('name') not in ('piel_cabeza','piel_cuerpo'):continue
        i=o['bufferView'];v=g['bufferViews'][i];a=v.get('byteOffset',0)
        foto=Image.open(io.BytesIO(b[a:a+v['byteLength']]))
        if o['name']=='piel_cabeza':foto=im.resize(foto.size,Image.Resampling.LANCZOS)
        foto=ImageEnhance.Color(foto).enhance(ficha['saturacion'] if o['name']=='piel_cabeza' else ficha['saturacion']/(.82 if ficha['barba'] else .76))
        if not ficha["barba"]:foto=foto.point([round(i*g) for g in (.92,.887,.858) for i in range(256)])
        salida=io.BytesIO()
        foto.save(salida,'JPEG',quality=96,subsampling=0)
        cambios[i]=salida.getvalue()
