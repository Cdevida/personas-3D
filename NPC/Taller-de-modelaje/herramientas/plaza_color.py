"""Comparación anatómica del LOD0 en Estudio contra las fotos aprobadas."""
from color_nispero import p,d,ficha as f,np,Image
nombres=['Frente','Mejilla D','Mejilla I','Mandíbula D','Mandíbula I','Bajo pómulo','Cuello','Antebrazo D']
visor=([(295,252),(240,363),(362,363),(226,424),(376,424),(231,389),(300,545),(164,478)] if f.barba else [(300,245),(232,360),(367,360),(222,420),(377,420),(221,385),(300,510),(155,429)])
texto=[]
for j,(cara,cuerpo,coords) in enumerate([(p/'fotos/03-cara-frente.png',p/'fotos/01-cuerpo.png',list(f.ocho)+[f.antebrazo[0]]),(p/'laminas/calle-detalle.jpg',p/'laminas/calle-cuerpo.jpg',visor)]):
    a,b=Image.open(cara),Image.open(cuerpo)
    texto.append(f'{cara.name} y {cuerpo.name} · media sRGB y saturación de la media')
    fila=[]
    for i,(x,y) in enumerate(coords):
        im,k=(a,9 if j else 22) if i<7 else (b,7 if j else 10)
        rgb=np.asarray(im.crop((x-k,y-k,x+k,y+k)).convert('RGB')).mean((0,1))
        fila.append(np.r_[rgb,1-rgb.min()/rgb.max()])
        texto.append(f'{nombres[i]} ({x},{y}) ±{k}  {fila[-1].round(3)}')
        if j:texto[-1]+=f'   Δ {(fila[-1]-ref[i]).round(3)}'
    if not j:ref=np.array(fila)
dif=abs(np.array(fila)-ref)
texto.append(f'Máximos {dif[:,:3].max():.2f} y {dif[:,3].max():.4f}')
(d/'color-calle.txt').write_text('\n'.join(texto)+'\n')
print(*texto[9:],sep='\n')
