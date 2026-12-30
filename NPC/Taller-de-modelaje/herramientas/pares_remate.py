"""Contraste sin retoque, con posición de cada muestra sobre el original."""
from mide_remate import *
import shutil
fuente='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def panel(n):
    antes,a,ca=muestras(n,'antes')
    ahora,b,cb=muestras(n,'despues')
    rotulo=ImageFont.truetype(fuente,25)
    hoja=Image.new('RGB',(3100,1090),'#14202a');d=ImageDraw.Draw(hoja)
    txt=[]
    for i,(titulo,im,cajas,val) in enumerate(zip(['03 aprobada','Blender anterior','Blender actual','Estudio anterior','Estudio actual'],[a[0],a[1],b[1],a[2],b[2]],[ca[0],ca[1],cb[1],ca[2],cb[2]],[antes[0],antes[1],ahora[1],antes[2],ahora[2]])):
        x=620*i+10
        d.text((x,15),titulo,font=rotulo)
        f=600/im.width
        y=58+(800-int(im.height*f))//2
        hoja.paste(im.convert('RGB').resize((600,int(im.height*f)),Image.Resampling.LANCZOS),(x,y))
        for j,(zona,caja,color) in enumerate(zip(['Frente','Mejilla','Cuello'],cajas,val)):
            h=887+57*j
            d.rectangle((x+f*caja[0]-2,y+f*caja[1]-2,x+f*caja[2]+2,y+f*caja[3]+2),outline='#a0ffeb',width=2)
            d.rectangle((x,h,x+32,h+32),fill=tuple(color.round().astype(int)))
            dif=color-antes[0,j]
            d.text((x+45,h),zona+'   '+'  '.join('%d'%round(k) for k in color)+('   Δ  '+' '.join('%+.1f'%k for k in dif) if i else ''),font=rotulo)
            txt.append(f'{titulo} · {zona} · rectángulo {caja} · sRGB {color.round(2)} · diferencia {dif.round(2)}')
    error=np.abs(ahora[1:]-ahora[0]).max()
    txt.append('Máxima diferencia sRGB en LOD0 %.3f'%error)
    print(n,txt[-1])
    hoja.save(raiz/(n+'-color.png'))
    (raiz/(n+'-color.txt')).write_text('\n'.join(txt)+'\n')
    shutil.copyfile(raiz/(n+'-color.png'),Path('Personajes',n,'laminas','remate-color.png'))
    return error
def cascos(n):
    hoja=Image.new('RGB',(2406,1240),'#14202a')
    d=ImageDraw.Draw(hoja)
    for i,k in enumerate(['antes','despues']):
        im=Image.open(raiz/(n+'-'+k+'.jpg'))
        hoja.paste(im.crop((0,0,2406,600)),(0,620*i))
        d.text((6,601+620*i),n+'  ·  '+('Anterior' if i==0 else 'Actual')+'  ·  Estudio, LOD0',font=ImageFont.truetype(fuente,16))
    hoja.save(raiz/(n+'-casco.jpg'),quality=96,subsampling=0)
if __name__=='__main__':
    resultados=[]
    for n in sys.argv[1:]:
        cascos(n)
        if n in ('Almudena','Fabian'):resultados.append(panel(n))
    if resultados:assert max(resultados)<=12
