"""Marcas bilaterales fijas de encaja_mirlo y ocho muestras de Estudio."""
from cara_mirlo import *
import runpy
from types import SimpleNamespace
f=SimpleNamespace(**runpy.run_path(str(d.parent/'ficha.py')))
l=d.parent/'laminas'/'retoque'
l.mkdir(exist_ok=True)
def puntos():
    v=a['x'][:,[0,2,1]]*[1,1,-1]
    v=(v-origen)*1000
    w=forma(v,False)
    informe=['Foto y marca HM08 | referencia px | antes px | después px | error antes y después en mm']
    errores=[]
    for lado,n,i,u,h,*_ in json.loads((d/'ajuste.json').read_text()):
        x,y,z=np.array([v[i],w[i]]).T
        if lado:
            s=.887/f.camara[1]
            px=1330.5+s*(-z-1000*f.camara[0])
            py=443.5-s*(y+1000*f.camara[2])
        else:
            s=f.escala/1000
            px=f.centro[0]+s*x
            py=f.centro[1]-s*y
        e=np.hypot(px-u,py-h)/s
        errores.append(e)
        informe.append(f'0{3+lado} {n} {i} | {u} {h} | {px[0]:.1f} {py[0]:.1f} | {px[1]:.1f} {py[1]:.1f} | {e[0]:.2f} {e[1]:.2f}')
    for titulo,t in [('Total',errores),('03',errores[:-9]),('04',errores[-9:])]:
        informe.append(titulo+' media %.3f → %.3f mm'%tuple(np.mean(t,0)))
    for titulo,i,j,k in [('Punta a mentón',294,732,1),('Boca al mentón',474,732,1),('Ancho de boca',7167,None,0)]:
        informe.append(titulo+' %.2f → %.2f mm'%tuple(abs(t[i,k]-t[j,k]) if j else 2*t[i,k] for t in (v,w)))
    (l/'puntos.txt').write_text('\n'.join(informe)+'\n')
    print('\n'.join(informe[-6:]))
if __name__=='__main__':puntos()

from PIL import ImageDraw,ImageFont,ImageOps
def letra(tam):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',tam)
def ocho():
    informe=['Estudio · sRGB medio de cada cuadrado y saturación de la media. D e I de la persona. Cuello y antebrazo del visor en la toma de cuerpo.']
    nombres=['Frente','Mejilla D','Mejilla I','Mandíbula D','Mandíbula I','Bajo pómulo','Cuello','Antebrazo D']
    salida=Image.new('RGB',(2220,1440),'#1c2226')
    dib=ImageDraw.Draw(salida)
    for j,fase in enumerate(['Foto','antes','despues']):
        if j==0:
            cara=Image.open(d.parent/'fotos/03-cara-frente.png').convert('RGB')
            cuerpo=Image.open(d.parent/'fotos/01-cuerpo.png').convert('RGB')
            puntos=f.ocho+[f.antebrazo[0]]
            radios=[22]*7+[10]
        else:
            im=Image.open(r/(fase+'-cara.jpg'))
            cara=im.crop((0,0,1000,1000))
            cuerpo=im.crop((2220,3000,3000,3780))
            puntos=([(494,270),(336,566),(650,552),(316,727),(677,727),(330,636),(392,206),(300,353)] if ella else
                    [(496,258),(369,555),(645,543),(318,720),(704,720),(342,614),(390,139),(284,305)])
            radios=[23]*6+[5,7]
        medidas=[]
        for (x,y),k,i in zip(puntos,radios,range(8)):
            imagen=cara if i<6 or (i==6 and not j) else cuerpo
            caja=x-k,y-k,x+k,y+k
            rgb=np.asarray(imagen.crop(caja)).mean((0,1))
            medidas.append(np.r_[rgb,1-rgb.min()/rgb.max()])
            ImageDraw.Draw(imagen).rectangle(caja,outline='#75ffcb',width=2)
        fila=np.array(medidas)
        if not j:ref=fila
        dif=fila-ref
        maximo=np.max(abs(dif[:,:3])),np.max(abs(dif[:,3]))
        titulo=['Foto','Antes','Después'][j]
        informe.append(titulo+' · radios '+str(radios)+' · máximo %.2f RGB y %.4f S'%maximo)
        print(informe[-1])
        cara.thumbnail((705,756))
        origen_x=740*j+20
        salida.paste(cara,(origen_x+(705-cara.width)//2,80))
        if j:
            x0,y0=puntos[6]
            salida.paste(cuerpo.crop((x0-23,y0-23,x0+23,y0+23)).resize((132,132)),(origen_x,690))
        salida.paste(cuerpo.crop((x-30,y-30,x+30,y+30)).resize((132,132)),(origen_x+560,690))
        dib.text((origen_x,18),titulo,font=letra(32))
        dib.text((origen_x,856),'Zona                      RGB medio  /  S                |Δ canal|  /  |Δ S|',font=letra(22))
        for i,(v,w) in enumerate(zip(fila,dif)):
            informe.append(f'{nombres[i]} {puntos[i]}  {v[:3].round(2)}  S {v[3]:.4f}   Δ {w[:3].round(2)}   ΔS {w[3]:+.4f}')
            y=914+i*62
            dib.rectangle((origen_x,y,origen_x+32,y+30),fill=tuple(v[:3].round().astype(int)))
            dib.text((origen_x+46,y),nombres[i],font=letra(21))
            dib.text((origen_x+225,y),'%d %d %d  /  %.3f'%tuple(v),font=letra(21))
            dib.text((origen_x+495,y),'%.1f  /  %.3f'%(max(abs(w[:3])),abs(w[3])),font=letra(21))
    salida.save(l/'piel.png')
    (l/'piel.txt').write_text('\n'.join(informe)+'\n')
def referencias():
    for i,(cx,cy,lado) in enumerate(([(582,487,787),(341,318,538),(1226,305,538)] if ella else [(554,536,974),(392,341,665),(1280,348,665)])):
        im=Image.open(d.parent/'fotos'/('03-cara-frente.png' if i==0 else '04-cara-perfil.png')).convert('RGB')
        x=round(cx-.5*lado)
        y=round(cy-.444*lado)
        yield im.crop((x,y,x+lado,y+lado)).resize((1000,1000),Image.Resampling.LANCZOS)
def laminas():
    titulo='Rosalía' if ella else 'Anselmo'
    fotos=list(referencias())
    for gesto in ('cara','risa'):
        pareja=[Image.open(r/(fase+'-'+gesto+'.jpg')) for fase in ('antes','despues')]
        for j,modo in enumerate(('con-pelo','sin-pelo','gris')):
            lienzo=Image.new('RGB',(3040,3100),'#20262b')
            dib=ImageDraw.Draw(lienzo)
            for i,texto in enumerate((titulo+'   /   Foto', 'Antes','Después')):
                dib.text((i*1010+24,15),texto+'    ·    '+('Reposo' if gesto=='cara' else 'Risa') if i else texto,font=letra(36))
            for i,foto in enumerate(fotos):
                y=70+i*1010
                lienzo.paste(ImageOps.grayscale(foto) if j==2 else foto,(10,y))
                for k,im in enumerate(pareja):
                    rec=im.crop((1000*i,1000*j,1000*i+1000,1000*j+1000))
                    lienzo.paste(ImageOps.grayscale(rec) if j==2 else rec,(1020+k*1010,y))
            lienzo.save(l/(gesto+'-'+modo+'.jpg'),quality=95,subsampling=0)
        pareja[1].crop((0,3000,2220,3780)).save(l/(gesto+'-300-120.jpg'),quality=97)
if __name__=='__main__':ocho();laminas()
