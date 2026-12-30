"""Pigmento de fondo restringido al interior del degradado de Yeray."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from io import BytesIO

def pinta(g,b,dat,R,T):
    p=g['meshes'][0]['primitives'][0]
    assert g['materials'][p['material']]['name']=='cabeza'
    a=p['attributes']
    v=(dat(g,b,a['POSITION'])-T)@R-[0,-.062,1.668754]
    f=dat(g,b,p['indices']).reshape(-1,3)
    uv=dat(g,b,a['TEXCOORD_0'])
    vista=g['bufferViews'][g['images'][0]['bufferView']]
    ini=vista['byteOffset']
    imagen=Image.open(BytesIO(b[ini:ini+vista['byteLength']])).convert('RGB')
    w,h=imagen.size
    mascara=Image.new('L',(w,h))
    dib=ImageDraw.Draw(mascara)
    centro=v[f].mean(1)
    x,y,z=centro.T
    az=np.degrees(np.arctan2(abs(x),-y))
    el=np.degrees(np.arctan2(z,np.hypot(x,y)))
    piso=np.interp(az,[0,28,55,89,145,180],[36,36,32,28,16,13])
    intensidad=np.clip((el-piso+3)/12,0,1)
    for tri,k in zip(f,intensidad):
        if k>0:dib.polygon([tuple(t) for t in uv[tri]*[w,h]],fill=round(255*k))
    mascara=mascara.filter(ImageFilter.GaussianBlur(w/320))
    rgb=np.array(imagen)
    m=np.asarray(mascara)
    dentro=(m>0)&(rgb[:,:,0]<92)
    mezcla=(m[dentro,None]/255)*np.clip((92.-rgb[dentro,0:1])/38,0,1)
    rgb[dentro]=np.clip(rgb[dentro]*(1-mezcla)+([146,134,119]+rgb[dentro]*.22)*mezcla,0,255)
    salida=BytesIO()
    Image.fromarray(rgb).save(salida,'PNG')
    return salida.getvalue()
