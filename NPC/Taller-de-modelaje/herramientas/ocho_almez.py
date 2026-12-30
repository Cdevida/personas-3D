"""Muestreo de la foto y de capturas nativas del visor, con coordenadas fijas."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,sys
def analiza(n,guardar=False):
    a=n=='Aminata'
    p=Path('Personajes')/n
    l=p/'laminas'
    b=p/'datos/con-laminas'
    foto=[(541,385),(421,604),(668,604),(415,709),(675,709),(645,662),(542,934),(194,429)] if a else [(548,396),(423,587),(673,587),(399,729),(702,729),(428,654),(548,939),(158,445)]
    visor=[(300,252),(241,368),(365,368),(236,418),(364,418),(356,401),(300,531),(193,441)] if a else [(302,266),(235,355),(365,355),(227,435),(373,435),(237,395),(301,531),(182,441)]
    nombres=['Frente','Mejilla D','Mejilla I','Mandíbula D','Mandíbula I','Bajo pómulo','Cuello','Antebrazo D']
    fotos=[Image.open(p/'fotos/03-cara-frente.png'),Image.open(p/'fotos/01-cuerpo.png')]
    tomas=[fotos]+[[Image.open(d/'calle-detalle.jpg').crop((0,0,600,600)),Image.open(d/'calle-cuerpo.jpg').crop((0,0,600,1100))] for d in (b,l)]
    valores=[]
    for j,par in enumerate(tomas):
        tabla=[]
        for i,(x,y) in enumerate(visor if j else foto):
            k=(12 if j else 20) if i<7 else 9
            rgb=np.asarray(par[int(i==7)].crop((x-k,y-k,x+k,y+k)).convert('RGB')).mean((0,1))
            tabla.append([*rgb,1-min(rgb)/max(rgb)])
        valores.append(np.array(tabla))
    lineas=[]
    for i,nom in enumerate(nombres):
        r,s,t=[v[i] for v in valores]
        fmt=lambda v:' '.join(str(round(x)) for x in v[:3])+' %.3f'%v[3]
        lineas.append(f'{nom} {foto[i]} {visor[i]} | {fmt(r)} | {fmt(s)} | {fmt(t)} | {fmt(t-r)}')
    print(n,*lineas,sep='\n')
    if guardar:panel(n,l,p,tomas,valores,lineas,nombres,foto,visor)

def panel(n,l,p,tomas,valores,lineas,nombres,foto,visor):
    def letra(tam):
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',tam)
    hoja=Image.new('RGB',(2220,1670),'#19212b')
    dib=ImageDraw.Draw(hoja)
    def texto(x,y,s,tam=26,color='white'):
        dib.text((x,y),s,font=letra(tam),fill=color)
    texto(36,18,n+'    /    Piel y rasgos en Estudio',40)
    for j,(par,titulo) in enumerate(zip(tomas,['Referencia 03','Antes · LOD0','Después · LOD0'])):
        x=36+726*j
        texto(x,84,titulo,29,'#c8dfe9')
        a=par[0]
        if j==0:a=a.crop((0,0,1086,1086))
        else:a=a.crop((60,86,540,566))
        hoja.paste(a.resize((690,690),Image.Resampling.LANCZOS),(x,138))
    texto(36,850,'Media sRGB y saturación HSV del color medio. La referencia del antebrazo es la foto 01.',27)
    for x,s in zip([36,352,822,1292,1762],['Zona','Foto','Antes','Después','Diferencia final']):
        texto(x,924,s,26,'#c8dfe9')
    formato=lambda a:'  '.join('%3d'%round(v) for v in a[:3])+'     %.3f'%a[3]
    for i,nom in enumerate(nombres):
        y=986+i*72
        texto(36,y,nom)
        for j,v in enumerate(valores):
            x=352+j*470
            dib.rectangle((x,y-2,x+51,y+35),fill=tuple(v[i,:3].round().astype(int)))
            texto(x+70,y,formato(v[i]))
        t=valores[2][i]-valores[0][i]
        bien=max(abs(t[:3]))<=12 and abs(t[3])<=.06
        texto(1762,y,'   '.join('%+d'%round(v) for v in t[:3])+'     %+.3f'%t[3],26,'#9bdfbe' if bien else '#ff9276')
    texto(36,1589,'Límites de la comparación   ±12 por canal RGB    /    ±0,06 en saturación    ·    D e I corresponden a la persona.',25,'#c8dfe9')
    hoja.save(l/'ocho-puntos.png')
    dif=np.abs(valores[2]-valores[0])
    resumen=f'Máximos sin redondear para la prueba RGB {dif[:,:3].max():.4f}, S {dif[:,3].max():.5f}'
    print(resumen)
    (p/'datos/ocho-puntos.txt').write_text('Zona, centro foto, centro visor | Foto RGB S | Antes RGB S | Después RGB S | Diferencia final RGB S\nCara 40 × 40 en 03 y 24 × 24 en calle-detalle. Antebrazo 18 × 18 en 01 y calle-cuerpo.\n'+'\n'.join(lineas)+'\n'+resumen+'\n')
    ropa=Image.new('RGB',(1800,1180),'#19212b')
    for j,par in enumerate(tomas):
        origen=287 if n=='Aminata' else 284
        a=par[1].crop((origen-274,0,origen+274,1024)) if not j else par[1]
        ropa.paste(a.resize((600,1100),Image.Resampling.LANCZOS),(600*j,80))
        ImageDraw.Draw(ropa).text((600*j+35,23),['Foto 01','Antes','Después'][j],font=letra(30),fill='white')
    ropa.save(l/'ropa-antes-despues.png')
if __name__=='__main__':
    for n in sys.argv[1:]:analiza(n,True)
