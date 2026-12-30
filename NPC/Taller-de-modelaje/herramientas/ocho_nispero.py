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
        coords=list(f.ocho if j<2 else f.ocho_visor)+[f.antebrazo[j]]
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
    a=np.load(d/'anatomia.npz')
    b=np.load(p/'antes2/anatomia.npz')
    sel=(b['x'][:,2]<b['oz']-.18)|(b['W'][:,4:6].sum(1)<=.48)
    for k in ('q','p','x','v'):
        t=abs(a[k]-b[k])
        if k in ('x','v'):t=t[sel]
        texto.append(f'{k} · cambio fuera de cabeza y cuello {t.max()*1000:.7f} mm')
        assert t.max()<1e-8
    for i,archivo in enumerate(['mano.png']):
        im=Image.open(d/archivo)
        for y in [350,675]:
            texto.append(f'Blender · {archivo} (232,{y}) '+str(np.asarray(im.crop((210,y-22,254,y+22)))[:,:,:3].mean((0,1)).round(2)))
    (d/'color.txt').write_text('\n'.join(texto)+'\n')
    lienzo.save(l/'color.png')

def compara():
    ruta=p/'comparacion'
    ruta.mkdir(exist_ok=True)
    for archivo in [*l.glob('*-par.png'),l/'visor-cara.jpg',l/'risa.png']:
        a,b=[Image.open(q).convert('RGB') for q in (p/'antes2/laminas'/archivo.name,archivo)]
        w,h=b.size
        if '-par' in archivo.name:
            c=Image.new('RGB',(w*3//2,h))
            c.paste(a)
            c.paste(b.crop((w//2,0,w,h)),(w,0))
        else:
            c=Image.new('RGB',(w,2*h))
            c.paste(a)
            c.paste(b,(0,h))
        c.save(ruta/(archivo.stem+'.png'))
    for i,n in [('03','frente'),('04','perfil')]:
        im=Image.open(l/(n+'-par.png')).convert('RGB')
        w,h=im.width//2,im.height
        Image.blend(im.crop((0,0,w,h)),im.crop((w,0,2*w,h)),.5).save(l/('encima-'+i+'.png'))
mide()
if 'entrega' in sys.argv:compara()

def indice():
    nombre='Rómulo' if f.barba else 'Maribel'
    vistas=['frente','oblicua','perfil','nuca','lado','arriba','cuerpo','costado','mano','visor']
    html=f'''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{nombre} · Segunda vuelta</title>
<style>body{{margin:0;background:#181b20;color:#e2e8ee;font:16px system-ui}}main{{max-width:1750px;margin:auto;padding:1em}}nav{{position:sticky;top:0;background:#181b20;padding:.8em}}a{{color:#9fe6d6;margin-right:1em}}img{{width:100%;display:block}}section{{scroll-margin-top:5em}}.fila{{display:grid;grid-template-columns:repeat(3,1fr);text-align:center;margin:1.2em 0 .4em}}h2{{font-size:1.2em}}p{{max-width:80ch}}</style>
<main><h1>{nombre} · Segunda vuelta</h1><p>Abre cada lámina para examinarla a tamaño original. En el visor y la risa, la primera fila muestra la versión anterior y la segunda, la actual.</p><nav>'''
    nombres=['Frente','Tres cuartos','Perfil','Nuca','Lado','Coronilla','Cuerpo','Costado','Mano','Visor','Risa','Color']
    rutas=[v+'-par.png' for v in vistas[:-1]]+['visor-cara.png','risa.png','../laminas/color.png']
    html+=''.join(f'<a href="#v{i}">{n}</a>' for i,n in enumerate(nombres))+'<a href="../datos/color.txt">Medidas</a></nav>'
    for i,(titulo,ruta) in enumerate(zip(nombres,rutas)):
        html+=f'<section id="v{i}"><h2>{titulo}</h2>'
        if i<9:html+='<div class="fila"><span>Foto aprobada</span><span>Antes</span><span>Ahora</span></div>'
        html+=f'<a href="{ruta}"><img loading="lazy" src="{ruta}" alt="{titulo}"></a></section>'
    (p/'comparacion/index.html').write_text(html+'</main></html>')
if 'entrega' in sys.argv:indice()
