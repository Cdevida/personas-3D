"""Pigmento de palma y fibras teñidas. Las coordenadas longitudinales van de raíz a punta."""
import numpy as np

def palma(cuerpo,local,y,z,paso):
    zona=np.isfinite(local[...,0])*paso(-.003,.014,y)*paso(.021,-.028,z)
    cuerpo+=zona[...,None]*paso(-.098,-.065,z)[...,None]*[28,30,27]

def tinte(c,l,f,paso):
    t=np.linspace(0,1,len(c))[:,None]
    r=np.random.default_rng(216)
    cobre=f.peinado=='afro'
    base=np.array([27,18,16] if cobre else [41,32,28])
    claro=np.array([143,69,48] if cobre else [221,190,150])
    k=paso(.03,.60 if cobre else .47,t+r.uniform(-.07,.08,(1,c.shape[1])))
    trama=r.uniform(.82,1.15,(1,c.shape[1]))*np.clip((l/151)**.74,.44,1.44 if cobre else 1.13)
    c[:,:,:3]=(base+(claro-base)*k[...,None])*trama[...,None]

def cutis(res,mapa,oz,f,paso):
    for i in range(0,len(res),128):
        m=slice(i,i+128)
        x,y,z=np.nan_to_num(mapa[m]).transpose(2,0,1)
        z=z-oz
        frente=paso(.009,.036,z)*paso(.081,.059,z)*paso(-.075,-.12,y)
        mejilla=np.exp(-((abs(x)-.038)/.031)**2-((z+.027)/.027)**2)*paso(-.063,-.11,y)
        res[m]+=cuello(z,paso)[...,None]*([17,16,11] if f.peinado=="afro" else [-44,-18,-6])
        labio=np.exp(-(x/.021)**4-((z+.073)/.010)**2)*paso(-.09,-.13,y)
        if f.peinado=='afro':
            res[m]+=frente[...,None]*[17,6,-3]+mejilla[...,None]*[6,-6,-12]
        else:
            res[m]+=frente[...,None]*[19,9,10]+mejilla[...,None]*[12,-2,0]
            res[m]+=labio[...,None]*[15,0,9]

def cuello(z,paso):
    return paso(-.103,-.129,z)*paso(-.239,-.165,z)

def juego(im,n,d,f):
    """Compensar el sombreado del material de juego en el atlas UV antes de comprimirlo."""
    from PIL import Image
    oz=float(np.load(d+'anatomia.npz')['oz'])
    cara=n=='piel_cabeza'
    mapa=np.load(d+('mapa.npy' if cara else 'altura_piel.npy'),mmap_mode='r')[::-1]
    c=np.asarray(im).copy()
    def paso(a,b,x):
        t=np.clip((x-a)/(b-a),0,1)
        return t*t*(3-2*t)
    a=f.peinado=='afro'
    for i in range(0,len(c),128):
        m=slice(i,i+128)
        v=np.nan_to_num(mapa[m])
        if cara:
            x,y,z=v.transpose(2,0,1)
            z=z-oz
            frente=paso(.004,.031,z)*paso(.084,.06,z)*paso(-.069,-.119,y)
            mejilla=paso(-.003,.033,abs(x))*paso(.088,.046,abs(x))*paso(.014,-.018,z)*paso(-.102,-.043,z)*paso(-.064,-.103,y)
            if a:mejilla=paso(.004,.045,abs(x))*paso(.086,.056,abs(x))*paso(.008,-.021,z)*paso(-.098,-.041,z)*paso(-.045,-.098,y)
            ajuste=mejilla[...,None]*([48,43,46] if a else [-4,7,21])+frente[...,None]*([0,2,7] if a else [-32,-20,-7])
        else:
            z=v.squeeze()-oz
            ajuste=0
        ajuste=ajuste+cuello(z,paso)[...,None]*([32,12,5] if a else [76,51,43])
        c[m]=np.clip(c[m]+ajuste,0,255)
    return Image.fromarray(c)
