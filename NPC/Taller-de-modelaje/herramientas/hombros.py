"""Compara el contorno visible del deltoides con una cabeza de gorra a barbilla."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from fichero import carpeta
p=Path(carpeta)
# Recortes frontales. El segundo intervalo delimita la sombra central bajo la barbilla.
fuentes=[('01',p/'fotos/01-cuerpo.png',(150,0,590,473),(132,141)),
         ('Anterior',p/'datos/visor-anterior.jpg',(0,602,600,1202),(213,225)),
         ('Actual',p/'laminas/visor.jpg',(0,602,600,1202),(237,250))]
lamina=Image.new('RGB',(1350,620),'#28292b')
informe=[]
for j,(nombre,f,rect,(a,b)) in enumerate(fuentes):
    foto=Image.open(f).convert('RGB').crop(rect)
    v=np.asarray(foto,float)
    fondo=v[:,:10].mean((0,1))
    mascara=np.linalg.norm(v-fondo,axis=2)>28
    corona=int(np.where(mascara.sum(1)>8)[0][0])
    x=foto.width//2
    menton=int(a+np.argmin(v[a:b,x-10:x+10].mean((1,2))))
    alto=menton-corona
    y=round(corona+1.6*alto)
    i=np.where(mascara[y])[0]
    ini,fin=int(i[0]),int(i[-1])
    ancho=fin-ini+1
    dato=f'{nombre}   {ancho} / {alto} px   =   {ancho/alto:.2f} cabezas'
    informe.append(dato+f'    corona {corona}, barbilla {menton}, fila {y}, extremos {ini} y {fin}')
    d=ImageDraw.Draw(foto)
    d.line((x,corona,x,menton),fill='#ffd755',width=2)
    d.line((ini,y,fin,y),fill='#63eded',width=2)
    k=185/alto
    r=foto.resize((round(foto.width*k),round(foto.height*k)),Image.Resampling.LANCZOS)
    iz=r.width//2-225
    lamina.paste(r.crop((iz,0,iz+450,min(566,r.height))),(450*j,0))
    ImageDraw.Draw(lamina).text((450*j+30,586),dato,fill='white')
lamina.save(p/'laminas/medida-hombros.png')
(p/'datos/hombros.txt').write_text('\n'.join(informe)+'\n')
print(*informe,sep='\n')
