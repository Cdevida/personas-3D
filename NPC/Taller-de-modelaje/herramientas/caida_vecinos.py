"""Guías de caída con raíces baricéntricas sobre la anatomía en reposo."""
import numpy as np
from pelo_laminas import superficie,unidad,esfera,paso
from fichero import ficha as f,SAL
from PIL import Image
from pathlib import Path

def melena(datos,c,r):
    n=500
    # Folículos distribuidos en filas oblicuas a ambos lados de la raya.
    lado=r.choice([-1,1],n,p=[.56,.44])
    fondo=r.uniform(-.79,1,n)
    fondo[:72]=r.uniform(-.825,-.74,72)
    s=r.uniform(0,1,n)**1.65
    s[:134]*=.047
    ang=.29+lado*s*1.52+r.normal(0,.068,n)
    a=np.arcsin(fondo)
    d=np.stack([np.sin(ang)*np.cos(a),fondo,np.cos(ang)*np.cos(a)],1)
    guia=superficie(datos,c,d)
    t=np.linspace(0,1,19)[None,:]
    # Se abre la raya hacia la sien, con más recorrido en el lado derecho.
    az=lado*np.interp(fondo,[-1,-.8,-.52,0,.62,1],[69,75,82,97,137,180])+r.normal(0,3,n)
    extremo=esfera(az,np.zeros(n))
    k=paso(-.065,.61,t)[...,None]
    radial=unidad(d[:,None]*(1-k)+extremo[:,None]*k)
    exterior=r.uniform(.76,1.04,(n,1))
    aire=(.023+.009*paso(.45,0,s[:,None]))*exterior
    aire[:72]*=.93
    radio=np.array([.088,.101,.117])
    curva=c+radial*(radio+aire[...,None]*(.77+.23*np.sin(6*t[...,None])))
    curva+=((guia-curva[:,0])[:,None])*(1-paso(0,.19,t))[...,None]
    punta=c+extremo*(np.array([.108,.113,0])*exterior)
    punta[:,2]=c[2]-.126+r.normal(0,.004,n)
    punta[:,1]+=.003
    k=paso(.41,1.03,t)[...,None]
    curva+=k*(punta[:,None]-curva)
    curva+=extremo[:,None]*(.021*np.sin(np.pi*paso(.51,1,t)))[...,None]
    for _ in range(3):
        curva[:,1:-1]=.25*curva[:,:-2]+.5*curva[:,1:-1]+.25*curva[:,2:]
    curva[:,0]=guia
    # Las capas superiores se abren al salir y cubren la raya sin una banda rígida.
    frente=(fondo<-.65)[:,None]
    curva[:,:,1]+=frente*.014*paso(.24,.54,t)
    curva[:,:,0]+=lado[:,None]*.003*np.sin(10*t+a[:,None])*t
    curva[:,:,2]+=r.uniform(0,.006,(n,1))*np.sin(t*np.pi)

    canas=r.random(n)<(.025+.12*(s<.1)+.09*(fondo<-.71))
    ancho=r.uniform(.015,.023,n)
    ancho[canas]=r.uniform(.0015,.0031,canas.sum())
    color=np.where(canas[:,None],[.69,.67,.64],[.38,.309,.255])*r.uniform(.86,1.18,(n,1))
    return curva,ancho,color

def genera():
    datos=dict(np.load(SAL+'anatomia.npz'))
    c=np.array([0,f.craneo,float(datos['oz'])+.012])
    r=np.random.default_rng(349)
    curva,ancho,color=melena(datos,c,r)
    n,m=curva.shape[:2]
    t=np.linspace(0,1,m)[None,:,None]
    eje=unidad(np.gradient(curva,axis=1))
    normal=unidad(curva-c)
    normal[:,:,2]*=paso(-.065,.016,curva[:,:,2]-c[2])
    b=unidad(np.cross(eje,normal))
    for j in range(1,m):
        b[(b[:,j]*b[:,j-1]).sum(1)<0,j]*=-1
    b=unidad(b)
    radio=.5*ancho[:,None,None]*(.19+.81*paso(0,.16,t))*(1-.42*paso(.88,1,t))
    v=np.stack([curva-b*radio,curva+b*radio],2).reshape(-1,3)
    i=np.arange(len(v)).reshape(n,m,2)[:,:-1,0].reshape(-1,1)
    caras=i+[0,1,3,2]
    nor=unidad(normal).repeat(2,axis=1).reshape(-1,3)
    mal=(np.cross(v[caras[:,1]]-v[caras[:,0]],v[caras[:,3]]-v[caras[:,0]])*nor[caras[:,0]]).sum(1)<0
    caras[mal]=caras[mal,::-1]
    uv=np.zeros((n,m,2,2))
    fondo_atlas=r.random(n)<.45
    uv[...,0]=(np.where((fondo_atlas[:,None,None]),r.integers(0,4,(n,1,1)),r.integers(4,8,(n,1,1)))+np.array([.02,.98]))/8
    uv[...,1]=.997-.991*t
    col=(color[:,None,:]**2.2*(.68+.54*paso(0,.38,t))).repeat(2,axis=1).reshape(-1,3)
    assert len(caras)*2<=18000
    print('Triángulos de pelo',2*len(caras))
    np.savez(SAL+'caida.npz',v=v,caras=caras,normal=nor,uv=uv.reshape(-1,2),color=col)
    # Atlas común de hebras rectas. La canicie la establece cada folículo.
    a=Image.open(Path(__file__).parent/'datos/mechon_c.png').convert('RGBA')
    gris=np.clip(100+np.array(a.convert('L'),float)*.95,0,255).astype('uint8')
    g=Image.fromarray(gris)
    if not f.barba:
        # Hebras plateadas individuales en el atlas recto siguiendo la opacidad original.
        canales=np.repeat(gris[:,:,None],3,2).astype(float)
        for i in range(260):
            y=np.arange(len(gris))
            x=(r.integers(2048)+6*np.sin(y*.003+r.uniform(0,6))).astype(int)%2048
            canales[y,x]*=[1.55,1.84,2.1]
        g1,g2,g3=Image.fromarray(np.uint8(canales.clip(0,255))).split()
    else:g1=g2=g3=g
    Image.merge('RGBA',(g1,g2,g3,a.getchannel('A'))).save(SAL+'mechon_c.png')
if __name__=='__main__':genera()
