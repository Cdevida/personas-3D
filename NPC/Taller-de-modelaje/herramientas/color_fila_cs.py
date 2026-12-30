"""Compara medias de parches homólogos sRGB y compensa el atlas según su posición en HM08."""
from fichero import ficha as f,carpeta
from pathlib import Path
from PIL import Image
import numpy as np,sys
p=Path(carpeta)
d=p/'datos'
m=f.sexo=='M'
foto=[(545,405),(375,715),(725,715),(337,905),(758,905),(415,790),(545,1210),(246,320)] if m else [(545,390),(375,702),(730,702),(334,894),(768,894),(365,779),(541,1240),(246,320)]
modelo=foto[:-1]+[(230,315)]
zonas=['frente','mejilla D','mejilla I','mandíbula D','mandíbula I','bajo pómulo','cuello','antebrazo']
def mide(im,brazo,puntos,r):
    return np.array([np.asarray((brazo if i==7 else im).convert('RGB').crop((x-r,y-r,x+r,y+r))).mean((0,1)) for i,(x,y) in enumerate(puntos)])
def sat(v):return 1-v.min(1)/v.max(1)
def informa(nombre,b,coords):
    lineas=[nombre+' · medias sRGB y diferencias respecto a las fotos 03 y 06.']
    for i,(a,c) in enumerate(zip(ref,b)):
        dif=abs(sat(ref)[i]-sat(b)[i])
        lineas.append(f'{zonas[i]} {foto[i]} → {coords[i]}  {a.round(1)} → {c.round(1)}  Δmáx {abs(a-c).max():.1f}  ΔS {dif:.3f} '+('OK' if dif<=.06 and abs(a-c).max()<=12 else 'REVISAR'))
    texto='\n'.join(lineas)+'\n'
    print(texto)
    (d/('color-'+nombre+'.txt')).write_text(texto)
def ajusta(b,juego):
    mapa=np.load(d/'mapa.npy',mmap_mode='r')[::-1]
    oz=float(np.load(d/'anatomia.npz')['oz'])
    centros=np.array(modelo[:7])
    radios=np.array([220,145,145,144,144,100,190])
    def matriz(x,y):
        return np.exp(-(((x[...,None]-centros[:,0])**2+(y[...,None]-centros[:,1])**2)/radios**2))
    co=np.linalg.solve(matriz(*centros.T)+np.eye(7)*.035,(ref-b)[:7])
    if juego:
        if 'reaplica' in sys.argv:co=np.zeros_like(co);b=ref.copy()
        anterior=d/'tinte-visor.npy'
        correccion=np.vstack([co,ref[7]-b[7]])
        if anterior.exists():
            if not m:correccion[:7]*=1.36
            correccion+=np.load(anterior)
        np.save(anterior,correccion)
        co=correccion[:7]
    for n in ['piel_cabeza','piel_cuerpo']:
        ruta=d/(n+'.png')
        a=np.array(Image.open(ruta).convert('RGB'),dtype='f')
        if n=='piel_cuerpo':
            a+=1.02*(correccion[7] if juego else (ref-b)[7])
            if juego and not m:
                y,x=np.ogrid[:a.shape[0],:a.shape[1]]
                cuello=np.exp(-((x/a.shape[1]-.381)/.043)**4-((y/a.shape[0]-.109)/.078)**4)
                a+=cuello[...,None]*[25,18,14]
        else:
            for i in range(0,len(a),80):
                x,y,z=np.nan_to_num(mapa[i:i+80]).transpose(2,0,1)
                u=f.centro[0]+x*f.escala
                v=f.centro[1]-(z-oz)*f.escala
                k=np.clip((.018-y)*18,0,1)
                delta=matriz(u,v)@co
                if m and not juego and 'retoque' not in sys.argv:
                    delta+=np.exp(-((u-550)/114)**4-((v-897)/43)**2)[...,None]*[7,-16,-11]
                if not m and not juego and "retoque" not in sys.argv:
                    sien=np.exp(-((abs(x)-.073)/.017)**2-((z-oz-.021)/.041)**2)*np.clip((y+.119)*29,0,1)*np.clip((.017-y)*32,0,1)
                    a[i:i+80]+=sien[...,None]*[47,49,53]
                    delta+=np.exp(-((u-550)/114)**4-((v-881)/39)**2)[...,None]*[8,-17,-11]
                if juego and not m:
                    sien=np.exp(-((abs(x)-.073)/.015)**2-((z-oz-.023)/.041)**2)*np.clip((y+.119)*29,0,1)*np.clip((.017-y)*32,0,1)
                    a[i:i+80]+=sien[...,None]*[52,56,61]
                    delta-=np.exp(-((u-550)/175)**4-((v-868)/95)**2)[...,None]*[27,29,25]
                    delta-=np.exp(-((u-550)/93)**4-((v-1050)/105)**2)[...,None]*[24,24,20]
                a[i:i+80]+=delta*k[...,None]*(1.05 if juego else 1.12)
        im=Image.fromarray(np.uint8(a.clip(0,255)))
        if juego:
            from PIL import ImageEnhance
            im=ImageEnhance.Color(im).enhance(.76 if m else .82)
            for t in (4096,2048,1024,512):
                c=im.copy()
                c.thumbnail((t,t),Image.Resampling.LANCZOS)
                c.save(d/f'tex_{t}'/(n+'.jpg'),quality=94,subsampling=0)
        else:im.save(ruta)
ref=mide(Image.open(p/'fotos/03-cara-frente.png'),Image.open(p/'fotos/06-manos.png'),foto,19)
juego='visor' in sys.argv
if juego:
    visor=Image.open(p/'laminas/visor-color.jpg')
    b=mide(visor,visor,f.puntos_visor,12)
    informa('Estudio',b,f.puntos_visor)
else:
    b=mide(Image.open(d/'frente.png'),Image.open(d/'mano.png'),modelo,19)
    informa('Blender',b,modelo)
if 'ajusta' in sys.argv:ajusta(b,juego)
