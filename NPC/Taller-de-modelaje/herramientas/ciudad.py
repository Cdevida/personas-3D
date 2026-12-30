"""Registro de estudio para los paneles de cinco vistas de los ciudadanos."""
from cotas import *
from compara import compara
import sys
datos=raiz/'datos'
gris='gris' in sys.argv
for n,f,c in [('frente','03-cara-frente',None),('oblicua','04-cara-perfil',(0,0,887,887)),('perfil','04-cara-perfil',(887,0,1774,887))]:
    compara(n,f,c)
a,b=par('perfil')
Image.blend(a,b,.5).save(destino/'encima-04.png')
if gris:
    for n in ('04',):
        (datos/('gris-'+n+'.png')).write_bytes((destino/('encima-'+n+'.png')).read_bytes())
    if not ficha.barba:
        l=Image.new('L',(2434,1448),110)
        for n,x,w in [('frente',0,900),('oblicua',900,1003),('cuerpo',1903,531)]:
            i=Image.open(datos/(n+'.png')).convert('L')
            if not x:i=i.crop((93,0,993,1448))
            i=i.resize((w,round(i.height*w/i.width)))
            l.paste(i,(x,(1448-i.height)//2))
        l.save(destino/'gris.png')
else:
    compara('cuerpo','01-cuerpo',ficha.recorte_cuerpo)
    compara('costado','01-cuerpo',ficha.recorte_perfil,'estudio')
    compara('mano','06-manos',ficha.recorte_mano)
    for n,x in [] if hasattr(ficha,"ceja_foto") else [("nuca",860),('lado',1300),('arriba',1740)]:
        foto=Image.open(raiz/'fotos/05-pelo.png').crop((x,0,x+431,724))
        modelo=Image.open(datos/(n+'.png'))
        if n=='lado' and not ficha.barba:modelo=Image.open(datos/'perfil.png').resize((724,724))
        par_pelo=Image.new('RGB',(1155,724))
        par_pelo.paste(foto)
        par_pelo.paste(modelo,(431,0))
        par_pelo.save(destino/(n+'-par.png'))
# Los mechones laterales y las solapas falsean el extremo global de la máscara.
a,b=par('frente')
p,q=pupilas(a),pupilas(b)
k=(p[1]-p[0])/(q[1]-q[0])
b=transforma(b,k,p[0]-k*q[0])
mezcla=Image.blend(a,b,.5)
mezcla.save(destino/'encima-03.png')
mezcla.save(datos/('gris-03.png' if gris else 'superposicion.png'))
dibujo=ImageDraw.Draw(mezcla)
print('Pupilas',p.round(1),q.round(1),'escala',round(abs(k),4))
def seccion(im,y):
    fila=np.median(np.asarray(im.crop((0,y-3,im.width,y+4)),dtype=float),axis=0)
    valido=(fila[:,0]-fila[:,2]>22)&(fila[:,0]>98)
    if im is b and (gris or ficha.barba): valido=np.linalg.norm(fila-np.array(im.getpixel((im.width-10,15))),axis=1)>18
    if im is b and not gris and not ficha.barba:valido=(fila[:,0]>122) & (fila[:,0]-fila[:,2]>13)
    if ficha.barba and im is b and not gris:valido|=(fila.mean(1)<93)|(fila[:,0]-fila[:,2]>13)
    if ficha.barba and im is a:
        valido=(fila[:,0]-fila[:,2]>18)|(fila.mean(1)<100)
    if getattr(ficha,"matiz_oscuro",False) and (im is a or not gris):valido=(fila[:,0]-fila[:,2]>21)
    if ficha.peinado=="platino" and im is a:valido=(fila[:,0]-fila[:,2]>13)
    centro=int(p.mean().real)
    def radio(r):
        r=r.copy()
        # Evitar que la comisura oscura corte la sección antes de la mejilla.
        r[:round(.039*ficha.escala) if hasattr(ficha,"ceja_foto") else 88]=True
        corte=np.where(np.convolve(~r,np.ones(10),'valid')>=9)[0]
        return int(corte[0]) if len(corte) else len(r)
    der=radio(valido[centro:])
    izq=radio(valido[:centro][::-1])
    altura=y+(2 if im is b else -2)
    dibujo.line((centro-izq,altura,centro+der,altura),'#3cf3e0' if im is b else '#ffb13e',2)
    return der+izq
lineas=['Anchos en píxeles desde el eje hasta el primer hueco sostenido.','Fila | Foto | Modelo | Diferencia']
for y in ficha.filas:
    u,v=seccion(a,y),seccion(b,y)
    lineas.append(f'{y} | {u} | {v} | {v-u:+d}')
print(*lineas,sep='\n')
(datos/('anchos-gris.txt' if gris else 'anchos.txt')).write_text('\n'.join(lineas)+'\n')

mezcla.save(datos/'cotas.png')
(datos/('encaje.txt' if gris else 'cotas.txt')).write_text('\n'.join(lineas)+'\n')
