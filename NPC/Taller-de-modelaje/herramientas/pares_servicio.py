"""Emparejar recortes de las referencias aprobadas y renders sin alterar las proporciones."""
from PIL import Image,ImageOps
from pathlib import Path
from fichero import ficha,carpeta
p=Path(carpeta)
def par(vista,numero,centro=None,alto=1,nivel='LOD0'):
    ref=Image.open(next((p/'fotos').glob(numero+'*.png'))).convert('RGB')
    modelo=Image.open(p/'datos'/'servicio'/(nivel+'-'+vista+'.png')).convert('RGB')
    if numero=='07':
        lado=vista=='dorso'
        if getattr(ficha,'suap',False):
            lado=not lado
            ref=ref.crop((0,0,ref.width,int(ref.height*.83)))
        ancho=ref.width//2 if ficha.sexo=='M' or getattr(ficha,'suap',False) else 648
        ref=ref.crop((ref.width-ancho if lado else 0,0,ref.width if lado else ancho,ref.height if ficha.sexo=='M' or getattr(ficha,'suap',False) else 760))
    x,y=centro or (.5,.5)
    ancho=min(alto*ref.height*modelo.width/modelo.height,ref.width)
    h=min(alto*ref.height,ref.height)
    iz=max(0,min(ref.width-ancho,x*ref.width-ancho/2));ar=max(0,min(ref.height-h,y*ref.height-h/2))
    ref=ref.crop((round(iz),round(ar),round(iz+ancho),round(ar+h)))
    panel=Image.new('RGB',(2*modelo.width,modelo.height))
    panel.paste(ImageOps.fit(ref,modelo.size),(0,0));panel.paste(modelo,(modelo.width,0))
    panel.save(p/'laminas'/(('servicio-' if nivel=='LOD0' else 'sin-gorra-')+vista+'.png'))
m=ficha.sexo=='M'
if getattr(ficha,'suap',False):
    for n,x in zip(('frente','espalda','lado'),(.197,.502,.807)):par(n,'01',(x,.5))
    par('tres','02',(.25 if m else .315,.5))
    par('cara','03')
    par('pelo','05',(1/6,.5))
    par('torso','07',(.5,.325),.63)
    par('dorso','07',(.5,.325),.65)
    par('cinto','07',(.5,.60),.44)
    par('mano','06',(.19,.62),.56)
    from cotas import pupilas,limites,transforma,np
    a=Image.open(p/'laminas'/'servicio-cara.png')
    f=a.crop((0,0,1086,1448))
    m=a.crop((1086,0,2172,1448))
    u,v=pupilas(f),pupilas(m)
    k=(u[1]-u[0])/(v[1]-v[0])
    m=transforma(m,k,u[0]-k*v[0])
    Image.blend(f,m,.5).save(p/'laminas'/'servicio-encima-03.png')
    filas=['Boca, ángulo, barbilla y cuello en píxeles tras alinear las pupilas. El cuello se solapa con la barbilla.']
    lista=[('03',f),('LOD0 con polo',m)]
    cuerpo=p/'datos'/'servicio'/'cuerpo-cara.png'
    if cuerpo.exists():
        abierta=Image.open(cuerpo).convert('RGB')
        v=pupilas(abierta)
        k=(u[1]-u[0])/(v[1]-v[0])
        lista.append(('Cuerpo sin cuello de polo',transforma(abierta,k,u[0]-k*v[0])))
    for nombre,im in lista:
        iz,de=limites(im)
        anchos=[]
        for t in (1.05,1.33,1.60,2.03):
            y=round(u.mean().imag+t*abs(u[1]-u[0]))
            anchos.append(int(np.median((de-iz)[y-2:y+3])))
        filas.append(nombre+' '+str(anchos))
    filas.append('Ancho de hombros a 1,6 cabezas. Altura de cabeza estimada con la proporción de la ficha (1/7).')
    for nombre,im in [('01',Image.open(p/'fotos'/'01-cuerpo.png').crop(ficha.recorte_cuerpo)),('LOD0',Image.open(p/'datos'/'servicio'/'LOD0-frente.png'))]:
        pix=np.asarray(im.convert('RGB'),float)
        dif=np.linalg.norm(pix-pix[:,:6].mean(1,keepdims=True),axis=2)
        inicio,fin=np.where((dif>35).sum(1)>im.width*.044)[0][[0,-1]]
        unidad=(fin-inicio)/7
        y=int(inicio+unidad*1.6)
        indices=np.where((dif[y-3:y+4]>35).sum(0)>3)[0]
        ancho=indices[-1]-indices[0]+1
        filas.append(f'{nombre} {ancho} px / {unidad:.1f} px = {ancho/unidad:.2f} cabezas')
    (p/'datos'/'medidas-servicio.txt').write_text('\n'.join(filas)+'\n')
    print(*filas,sep='\n')
    raise SystemExit
for n,x in zip(('frente','espalda','lado'),(.188,.504,.818) if m else (.222,.508,.776)):par(n,'01',(x,.5))
par('tres','02',(.304 if m else .285,.5))
par('cara','03')
par('pelo','05',(1/6,.5))
par('torso','07',(.5,.27),.50 if m else .543)
par('dorso','07',(.5,.29),.57 if m else .62)
par('cinto','07',(.5,.61),.38 if m else .43)
par('mano','06',(.19 if m else .18,.705),.62)
par('calle','08')
par('cara','03',nivel='cuerpo')
par('pelo','05',(1/6,.5),nivel='cuerpo')
