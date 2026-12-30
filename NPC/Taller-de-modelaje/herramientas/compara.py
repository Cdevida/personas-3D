"""Láminas y superposiciones de inspección, sin deformar la fotografía."""
from PIL import Image,ImageOps
from fichero import carpeta,SAL,ficha
import sys,os
def lee(r):return Image.open(r).convert('RGB')
def compara(n,f,caja=None,modo=''):
    a=lee(carpeta+'/fotos/'+f+'.png')
    if caja:a=a.crop(caja)
    b=lee(SAL+n+'.png')
    a=ImageOps.fit(a,b.size)
    if modo=='gris':
        Image.blend(ImageOps.grayscale(a).convert('RGB'),b,.5).save(SAL+n+'-encaje.png')
    l=Image.new('RGB',(b.width*2,b.height))
    l.paste(a);l.paste(b,(b.width,0))
    l.save((SAL if modo else carpeta+'/laminas/')+n+'-par.png')
def entero(modo="gris"):
    compara("cuerpo","01-cuerpo",getattr(ficha,"recorte_cuerpo",(103,0,479,1024) if ficha.sexo=="M" else (207,0,552,941)),modo)
if __name__=='__main__':
    modo="" if "final" in sys.argv else "gris"
    for n,f,c in [('frente',getattr(ficha,'frontal','03-cara-frente'),None),('oblicua','04-cara-perfil',(0,0,887,887)),('perfil','04-cara-perfil',(887,0,1774,887))]:compara(n,f,c,modo)
    if not modo:
        entero(modo)
        for i,n in enumerate(['nuca','lado','arriba']):
            compara(n,'05-pelo',(724*i,0,724*i+724,724))
        borde=165 if ficha.sexo=='M' else 135
        if not (hasattr(ficha,'mano_aprobada') and os.path.isfile(carpeta+'/laminas/mano-par.png')):
            compara('mano','06-manos',getattr(ficha,"recorte_mano",(borde,45,borde+369,887)))
