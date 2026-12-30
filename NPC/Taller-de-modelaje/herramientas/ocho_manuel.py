"""Muestras anatómicas fijas, sin buscar el píxel más próximo por color."""
from color_nispero import p,d,ficha as f,np,Image
from PIL import ImageDraw,ImageFont
import sys
l=p/'laminas'
nombres=['Frente','Mejilla D','Mejilla I','Mandíbula D','Mandíbula I','Bajo pómulo','Cuello','Antebrazo D']
def mide():
    lienzo=Image.new('RGB',(1950,1410),'#1e2329')
    dib=ImageDraw.Draw(lienzo)
    letra=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    texto=['Media sRGB por cuadrado y saturación HSV de la media. D e I de la persona.']
    for j,(nombre,cara,cuerpo,radio,radio_b) in enumerate([
        ('Foto',p/'fotos/03-cara-frente.png',p/'fotos/01-cuerpo.png',22,10),
        ('Blender',d/'frente.png',d/'cuerpo.png',22,17),
        ('Estudio',l/'visor-cara.jpg',d/'visor-cuerpo.jpg',11,7)]):
        a,b=[Image.open(r).convert('RGB') for r in (cara,cuerpo)]
        if j==2:a=a.crop((0,0,600,600))
        fila=[]
        coords=list(f.ocho if j==0 else [(round(x*1086/1024),round(y*1086/1024-90.5+.016*f.escala)) for x,y in f.ocho] if j==1 else f.ocho_visor)+[f.antebrazo[j]]
        texto.append(f'{nombre} · {cara.name} y {cuerpo.name} · lados {2*radio} y {2*radio_b} px')
        for i,(x,y) in enumerate(coords):
            im,k=(a,radio) if i<7 else (b,radio_b)
            caja=x-k,y-k,x+k,y+k
            rgb=np.asarray(im.crop(caja)).mean((0,1))
            fila.append(np.r_[rgb,1-rgb.min()/rgb.max()])
            ImageDraw.Draw(im).rectangle(caja,outline='#6efcd6',width=2)
        fila=np.array(fila)
        if not j:ref=fila
        dif=fila-ref
        maximo=np.max(abs(dif[:,:3])),np.max(abs(dif[:,3]))
        texto.append('Máximos %.3f por canal y %.4f de saturación'%maximo)
        print(nombre,texto[-1])
        a.thumbnail((600,790))
        lienzo.paste(a,(j*650+320-a.width//2,400-a.height//2))
        u=radio_b*5
        lienzo.paste(b.crop((x-u,y-u,x+u,y+u)).resize((150,150)),(j*650+465,652))
        def pon(y,t):dib.text((j*650+30,y),t,font=letra,fill='white')
        pon(819,nombre+'     sRGB  /  saturación      |      diferencia máxima')
        for i,(v,w) in enumerate(zip(fila,dif)):
            texto.append(f'{nombres[i]} {coords[i]}  {v[:3].round(2)}  S {v[3]:.4f}   Δ {w[:3].round(2)}   ΔS {w[3]:+.4f}')
            y=880+i*59
            dib.rectangle((j*650+28,y,j*650+68,y+26),fill=tuple(v[:3].round().astype(int)))
            dib.text((j*650+85,y),nombres[i],font=letra)
            dib.text((j*650+245,y),'%d %d %d  /  %.3f'%tuple(v),font=letra)
            dib.text((j*650+475,y),'%.1f  /  %.3f'%(max(abs(w[:3])),abs(w[3])),font=letra)
        if j:print(dif.round(2))
    for i,archivo in enumerate(['mano.png']):
        im=Image.open(d/archivo)
        for y in [350,675]:
            texto.append(f'Blender · {archivo} (232,{y}) '+str(np.asarray(im.crop((210,y-22,254,y+22)))[:,:,:3].mean((0,1)).round(2)))
    (d/'color.txt').write_text('\n'.join(texto)+'\n')
    lienzo.save(l/'color.png')
mide()
