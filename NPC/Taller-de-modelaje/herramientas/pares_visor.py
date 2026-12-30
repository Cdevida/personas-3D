"""Fotogramas de Estudio junto a las fotos aprobadas. Solo encuadre y escala uniforme."""
from PIL import Image
from pathlib import Path
from fichero import ficha,carpeta
p=Path(carpeta)
destino=p/'laminas'
tabla=Image.open(destino/'visor.jpg')
def toma(i):
    x,y=i%4*602,i//4*602
    return tabla.crop((x,y,x+600,y+600))
def foto(n,x,y,l):
    a=Image.open(next((p/'fotos').glob('%02d*.png'%n))).convert('RGB')
    k=int(l*a.width)
    iz=max(0,min(a.width-k,round(x*a.width-k/2)))
    ar=max(0,min(a.height-k,round(y*a.height-k/2)))
    return a.crop((iz,ar,iz+k,ar+k)).resize((600,600),Image.Resampling.LANCZOS)
def par(nombre,*pares):
    lamina=Image.new('RGB',(1200,len(pares)*600))
    for j,(f,i) in enumerate(pares):
        lamina.paste(f,(0,j*600))
        lamina.paste(toma(i),(600,j*600))
    lamina.save(destino/('visor-'+nombre+'.png'))
m=ficha.sexo=='M'
cara=foto(3,.5,.447,.973)
if getattr(ficha,'suap',False):
    par('rostro',(cara,0),(foto(4,.25,.5,.5),1),(foto(4,.75,.5,.5),2))
    par('pelo',(foto(5,1/6,.5,1/3),3),(cara,11))
    par('uniforme',(foto(7,.75,.30,.48),8),(foto(7,.25,.30,.48),9))
    raise SystemExit
frente=.188 if m else .217
lado=.815 if m else .783
perfil=foto(1,lado,.092,.154 if m else .121)
par('risa',(cara,11))
par('piel',(cara,0))
par('gorra',(foto(1,frente,.083,.132 if m else .098),0),(perfil,1))
par('nuca',(foto(5,.50,.5,.332),2),(foto(5,.165,.49,.33),3))
par('hombros',(foto(1,frente,.18,.291 if m else .224),4),(foto(2,.304 if m else .331,.17,.305),5))
par('cinto',(foto(7,.252 if m else .217,.62 if m else .455,.50 if m else .39),6),
    (foto(7,.15 if m else .135,.62 if m else .47,.29),7),
    (foto(7,.35 if m else .28,.62 if m else .47,.29),10))
par('botas',(foto(1,.131 if m else .168,.936,.156 if m else .129),8),(foto(1,lado-.004,.935,.176 if m else .157),9))
