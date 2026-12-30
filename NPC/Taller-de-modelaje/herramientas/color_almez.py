"""Comparación sRGB en el centro de la frente, pómulo derecho y línea media del cuello."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,sys
def muestras(nombre,antes):
    p=Path('Personajes')/nombre
    d=p/'datos'
    a=nombre=='Aminata'
    puntos=[(541,385),(421,604),(542,934)] if a else [(548,396),(423,587),(548,939)]
    visor=[(300,252),(226,367),(300,531)] if a else [(302,267),(228,355),(301,531)]
    r=d/'antes' if antes else d
    v=r if antes else p/'laminas'
    imgs=[Image.open(p/'fotos/03-cara-frente.png'),Image.open(r/'frente.png'),Image.open(v/'calle-detalle.jpg').crop((0,0,600,600))]
    valores=[]
    for i,img in enumerate(imgs):
        k=14 if i==2 else 22
        valores.append(np.array([np.asarray(img.crop((x-k,y-k,x+k,y+k)).convert('RGB')).mean((0,1)) for x,y in (visor if i==2 else puntos)]))
    return np.array(valores),imgs,[puntos,puntos,visor]
if __name__=='__main__':
    for n in sys.argv[1:]:
        v,_,_=muestras(n,False)
        print(n,v.round().astype(int).tolist(),(v[1:]-v[0]).round().astype(int).tolist())

def panel(n):
    p=Path('Personajes')/n
    v,imgs,coords=muestras(n,False)
    b,prev,_=muestras(n,True)
    hoja=Image.new('RGB',(3100,1170),'#1c2128')
    dib=ImageDraw.Draw(hoja)
    fuente=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26)
    def texto(x,y,s,c='white'):
        dib.text((x,y),s,font=fuente,fill=c)
    texto(24,16,n+'   /   Medias sRGB en frente, mejilla y cuello. Muestras de 44 × 44 píxeles en foto y Blender, 28 × 28 en Estudio.')
    lineas=[]
    for i,(titulo,img,valor,k) in enumerate(zip(['Foto 03','Blender anterior','Blender actual','Estudio anterior','Estudio actual'],[imgs[0],prev[1],imgs[1],prev[2],imgs[2]],[v[0],b[1],v[1],b[2],v[2]],[0,1,1,2,2])):
        x=620*i+10
        texto(x,65,titulo,'#c8dfe9')
        a=img.convert('RGB')
        escala=600/a.width
        y=114+(800-int(a.height*escala))//2
        hoja.paste(a.resize((600,int(a.height*escala)),Image.Resampling.LANCZOS),(x,y))
        for j,(nombre,c,xy) in enumerate(zip(['Frente','Mejilla','Cuello'],valor,coords[k])):
            h=948+58*j
            dib.rectangle((x,h,x+40,h+36),fill=tuple(c.round().astype(int)))
            cadena=nombre+'   '+'  '.join(str(round(r)) for r in c)
            if i:cadena+='     Δ  '+' '.join('%+d'%round(d) for d in c-v[0,j])
            texto(x+56,h,cadena)
            lineas.append(f'{titulo} {nombre} {xy} RGB {c.round(2)} diferencia {(c-v[0,j]).round(2)}')
    hoja.save(p/'laminas'/'color-antes-despues.png')
    (p/'datos'/'color.txt').write_text('\n'.join(lineas)+'\n')
    print(n, 'Máxima diferencia',np.abs(v[1:]-v[0]).max())
if __name__=='__main__':
    for nombre in sys.argv[1:]:panel(nombre)
