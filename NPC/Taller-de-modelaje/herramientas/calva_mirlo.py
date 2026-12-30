"""Textura auxiliar de inspección. Oculta exclusivamente la raíz bajo el peinado."""
from cara_mirlo import *
from mide_cara_mirlo import f
mapa=np.load(d/'mapa.npy',mmap_mode='r')[::-1]
for fase in ('antes','despues'):
    tex=np.array(Image.open(d/'piel_cabeza.png').convert('RGB'))
    if fase=='despues':
        lee('cara')
        textura()
        from cara_mirlo import g,b
        v=g['bufferViews'][next(i['bufferView'] for i in g['images'] if i['name']=='piel_cabeza')]
        tex=np.array(Image.open(io.BytesIO(b[v['byteOffset']:v['byteOffset']+v['byteLength']])))
    for i in range(0,len(tex),128):
        m=slice(i,i+128)
        x,y,z=np.nan_to_num(mapa[m]).transpose(2,0,1)
        az=abs(np.degrees(np.arctan2(x,f.craneo-y)))
        el=np.degrees(np.arctan2(z-oz-.012,np.hypot(x,y-f.craneo)))
        borde=np.interp(az,[0,20,36,49,60,67,76,88,102,115,130,155,180],f.linea)
        k=paso(-9,-2,el-borde)
        base=np.array(list(bytes.fromhex(f.piel[1:])))
        tex[m]=np.clip(tex[m]+(base-tex[m])*k[...,None],0,255)
    Image.fromarray(tex).save(r/(fase+'-sin.png'),compress_level=2)
