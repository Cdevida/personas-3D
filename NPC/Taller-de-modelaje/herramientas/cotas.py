"""Registro por pupilas y medición de la silueta visible, sin hitos puestos a mano."""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from pathlib import Path
from fichero import carpeta,ficha

raiz=Path(carpeta)
destino=raiz/'laminas'
def par(nombre):
    im=Image.open(destino/(nombre+'-par.png')).convert('RGB')
    w,h=im.size
    return im.crop((0,0,w//2,h)),im.crop((w//2,0,w,h))
def pupilas(im):
    # Buscar el núcleo oscuro compacto en cada cuenca, evitando cejas y pestañas.
    y,x=np.ogrid[0:im.height,0:im.width]
    l=np.array(im.convert('L').filter(ImageFilter.GaussianBlur(1.3)),float)
    oscuro=np.clip((52-l)*6,0,255)
    densidad=np.asarray(Image.fromarray(oscuro.astype('uint8')).filter(ImageFilter.GaussianBlur(6)),float)
    puntos=[]
    fila=ficha.centro[1]-31 if hasattr(ficha,"filas") else 590
    for iz,de in [(375,505),(605,735)]:
        if hasattr(ficha,"filas"):
            c=ficha.centro[0]+(-1 if iz<500 else 1)*ficha.separacion
            iz,de=c-19,c+19
        j,i=np.unravel_index(densidad[fila:fila+74,iz:de].argmax(),(74,de-iz))
        a,b=i+iz,j+fila
        for _ in range(4):
            w=oscuro*np.exp(-((x-a)**2+(y-b)**2)/125)
            a,b=(w*x).sum()/w.sum(),(w*y).sum()/w.sum()
        # La sombra de las pestañas es alargada. Centrar con los dos extremos del iris.
        # Contraste bilateral del limbo contra la esclerótica, bajo el párpado superior.
        u,v,radio=np.mgrid[int(a)-22:int(a)+23,int(b)-4:int(b)+14,18:26]
        nota=0.
        for dy in range(-4,12,2):
            h=np.rint(np.sqrt(radio**2-dy*dy)).astype(int)
            for signo in (-1,1):
                dentro=l[v+dy,u+signo*(h-3)]
                fuera=l[v+dy,u+signo*(h+3)]
                nota+=np.clip(fuera-dentro,-30,65)
        idx=np.unravel_index(nota.argmax(),nota.shape)
        a,b=float(u[idx]),float(v[idx])
        # El núcleo excluye el reflejo claro.
        for _ in range(2):
            w=np.clip(26-l,0,20)*((x-a)**2+(y-b)**2<9**2)
            if w.sum()>50:a,b=(w*x).sum()/w.sum(),(w*y).sum()/w.sum()
        puntos.append(complex(a,b))
    return np.array(puntos)
def transforma(im,k,delta):
    s=1/k;t=-delta*s
    return im.transform(im.size,Image.Transform.AFFINE,(s.real,-s.imag,t.real,s.imag,s.real,t.imag),Image.Resampling.BICUBIC,fillcolor=im.getpixel((0,0)))
def limites(im,perfil=False):
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(2)),float)
    r,g,b=a.transpose(2,0,1)
    piel=(r-g>15)&(r-b>28)&(r>120)&(g>67)&(b>.39*r)&(g>.54*r)
    if not perfil:
        piel[755:] = (r[755:]-g[755:]>11)&(r[755:]-b[755:]>21)&(r[755:]>94)&(g[755:]>57)
    if perfil:piel=(r-b>12)&(r>77)
    if not perfil and np.median((r-b)[700:755,425:640])<12:piel=r>140
    m=np.asarray(Image.fromarray(piel.astype('uint8')).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9)))>0
    if not perfil:
        # Rechazar reflejos aislados y pelos finos sobre el fondo.
        s=np.cumsum(np.pad(m,((0,0),(0,1))),axis=1)
        ancho=18
        valida=(s[:,ancho:]-s[:,:-ancho])>=ancho-1
        m=np.pad(valida,((0,0),(0,ancho-1)))|np.pad(valida,((0,0),(ancho-1,0)))
    return np.array([m.argmax(1),im.width-1-m[:,::-1].argmax(1)])
def extremos(lado,centro,alto):
    # Distancia al eje de la cara. El pabellón sobresale respecto a sien y mejilla.
    y=int(round(alto))
    d=abs(lado-centro)
    inicio=y-34
    fin=y+276
    r=d[inicio:fin]
    # Buscar la salida y el retorno más bruscos del contorno del pabellón.
    salto=np.roll(r,-6)-np.roll(r,6)
    arriba=np.argmax(salto[6:120])+6
    # El salto debe partir del pabellón. Excluir cambios de tono en la barba.
    saliente=np.roll(r,6)>np.percentile(r,90)*.835
    abajo=np.argmin(np.where(saliente,salto,0)[186:295])+186
    return inicio+int(arriba),inicio+int(abajo)
def perfil():
    f,m=par('lado')
    def nariz(im):
        borde=limites(im,True)[1]
        y=330+np.argmax(borde[330:475])
        filas=np.where((borde>=borde[y]-1)&(abs(np.arange(len(borde))-y)<20))[0]
        return complex(borde[y],filas.mean())
    t=nariz(f)-nariz(m)
    print('Traslación de perfil',t)
    Image.blend(f,transforma(m,1,t),.5).save(destino/'encima-05.png')
def frente():
    f,m=par('frente')
    p,q=pupilas(f),pupilas(m)
    k=(p[1]-p[0])/(q[1]-q[0])
    print('Pupilas',p.round(1),q.round(1),'escala',round(abs(k),4))
    m=transforma(m,k,p[0]-k*q[0])
    base=Image.blend(f,m,.5)
    base.save(destino/'encima-03.png')
    base.save(raiz/'datos/superposicion.png')
    d=ImageDraw.Draw(base)
    centro=p.mean()
    medidas=[]
    for im,color in [(f,'#ffb13e'),(m,'#3cf3e0')]:
        bordes=limites(im)
        for lado in bordes:
            d.line([(int(lado[y]),y) for y in range(493,1190)],color,width=2)
        for a in p:d.ellipse((a.real-5,a.imag-5,a.real+5,a.imag+5),outline=color)
        anchos=[]
        for z in [-.32 if hasattr(ficha,"filas") else -.14,.39,1.05,1.54,1.94]:
            y=round(centro.imag+z*abs(p[1]-p[0]))
            a,b=np.median(bordes[:,y-3:y+4],axis=1)
            d.line((a,y,b,y),color)
            anchos.append(int(b-a))
        for lado in bordes:
            for y in extremos(lado,centro.real,centro.imag):
                x=int(lado[y]);d.line((x-25,y,x+25,y),color,width=3)
                anchos.append(y)
        medidas.append(anchos)
    if hasattr(ficha,'filas'):
        for im,medida in zip((f,m),medidas):
            rgb=np.asarray(im,dtype=float)
            mascara=np.linalg.norm(rgb-rgb[:,0:1],axis=2)>39
            if im is f:mascara=mascara&(rgb[:,:,0]-rgb[:,:,1]>18)&(rgb[:,:,0]>77)
            if ficha.barba:
                # En la barba canosa el color de la piel deja de ser un indicador válido.
                textura=np.abs(rgb[:,:,0]-np.roll(rgb[:,:,0],2,axis=1))
                mascara[:875]|=textura[:875]>11
            if im is m:
                # Separar el hombro de la sección de cuello por el mínimo local.
                mascara&=rgb[:,:,0]>rgb[:,:,2]-9
            for y in ficha.filas:
                yy=np.where(mascara[y-2:y+3].sum(0)>=3)[0]
                medida.append(int(yy[-1]-yy[0]))
                d.line((int(yy[0]),y,int(yy[-1]),y),'#ffb13e' if im is f else '#3cf3e0')
    base.save(raiz/'datos/cotas.png')
    filas=['Zona | Foto | Modelo | Diferencia en píxeles']
    for nombre,a,b in zip(['Sienes visibles','Pómulos con orejas','Boca','Barbilla','Cuello','Oreja izq. arriba','Oreja izq. abajo','Oreja dcha. arriba','Oreja dcha. abajo','Contorno a la altura de la boca','Ángulo mandibular','Mentón','Medio cuello'],*medidas):
        if hasattr(ficha,'filas') and nombre in ('Boca','Barbilla','Cuello'):continue
        filas.append(f'{nombre} | {a} | {b} | {b-a:+d}')
    print(*filas,sep='\n')
    (raiz/'datos/cotas.txt').write_text('\n'.join(filas)+'\n')
if __name__=='__main__':frente();perfil()
