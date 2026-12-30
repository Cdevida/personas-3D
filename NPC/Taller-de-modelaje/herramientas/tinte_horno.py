"""Revela los pases de Cycles a 512 px por celda. La pigmentación se decide por fibra."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
from pelo_laminas import paso
import sys
raiz=Path('Registro/pelo-horneado')
atlas=raiz/'atlas'
cobre=('1d1313','753426','b35d33','e6a363')
plata=('363231','655f5d','8b8481','d0ccc7')
def color(x):return np.array(list(bytes.fromhex(x)),float)
def encoge(rgb):
    return Image.fromarray(np.clip(rgb,0,255).astype('uint8')).resize((512,512),Image.Resampling.LANCZOS)
def celda(i,colores,canas):
    with np.load(atlas/f'fibra-{i:02}.npz') as archivo:
        rgba=archivo['datos'].astype('f')
        a=rgba[:,:,3]
        divisor=np.maximum(.001,a)
        t,azar,oclusion=np.clip(rgba[:,:,:3]/divisor[:,:,None],0,1).transpose(2,0,1)
        n=np.clip(archivo['normal'].astype('f')/divisor[:,:,None],0,1)*2-1
        z=np.clip(archivo['profundidad'].astype('f')/divisor,0,1)
    # La luz de la guía y la oclusión aportan volumen incluso por debajo de un píxel.
    oclusion=np.clip(oclusion,0,1)
    luz=(.43+.81*oclusion)*(.04+1.85*z)*(.94+.16*n[:,:,1])
    gris=(.75+.48*azar)*(.57+.43*paso(.01,.36,t))
    cobertura=paso(.095,.91,a)
    raiz,medio,punta,claro=map(color,colores)
    u=paso(.02,.30,t)[:,:,None]
    pigmento=raiz+(medio-raiz)*u
    pigmento+=(punta-medio)*paso(.29,.98,t)[:,:,None]*.78
    pigmento=np.where((azar<canas)[:,:,None],claro*(.68+.32*u),pigmento)
    rgb=pigmento*luz[:,:,None]*(.55+.84*azar)[:,:,None]
    n[a<.01]=[0,0,1]
    normal=encoge(127.5*(1+n))
    return dict(color=encoge(np.dstack((rgb,255*cobertura))),normal=normal,
        neutro=encoge(195*gris),profundidad=encoge(255*z),oclusion=encoge(255*oclusion),
        alfa=encoge(255*a),fibra=encoge(255*azar))
def prepara(nombre,colores,canas):
    mapas={}
    for i in range(16):
        for k,im in celda(i,colores,canas[i]).items():
            if k not in mapas:mapas[k]=Image.new(im.mode,(2048,2048))
            if k=='color' and i==11:
                # Interior sombreado con detalle de fibra continuo bajo las capas.
                x=np.array(im)
                x[:,:,:3]=x[:,:,:3]*.26+([40,20,20] if nombre=='Rosalia' else [64,60,58])
                x[:,:,3]=255
                im=Image.fromarray(x)
            mapas[k].paste(im,(i%4*512,i//4*512))
    for k,im in mapas.items():
        destino=raiz/nombre if k=='color' else atlas
        im.save(destino/(k+'.png'),compress_level=2)
if __name__=='__main__':
    if 'prueba' in sys.argv:
        m=celda(0,cobre,.13)
        m['color'].save(atlas/'prueba.png')
        m['normal'].save(atlas/'prueba-normal.png')
    else:
        prepara('Rosalia',cobre,[.05,.11,.21,.08]+[.05]*12)
        prepara('Anselmo',plata,[.11]*6+[.09,.22,.35,.09,.19,.39,.33,.79,.64,.27])
