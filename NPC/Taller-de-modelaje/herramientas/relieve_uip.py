"""Trasladar a UV el perfil de las dos varillas y el ribete de la placa de cine."""
import numpy as np

def mapas():
    from PIL import Image
    from fichero import SAL
    from pathlib import Path
    r=np.random.default_rng(815)
    for tam in (512,1024,2048):
        d=Path(SAL)/('tex_'+str(tam))
        w=min(tam,1024)
        h=w
        y,x=np.mgrid[:h,:w].astype('f')
        x=(x+.5)*296/w
        y=(y+.5)*49/h
        distancia=np.minimum(np.minimum(x,296-x),np.minimum(y,49-y))
        def tubo(radio,centro):
            return np.sqrt(np.maximum(0,radio**2-(distancia-centro)**2))
        costura=np.exp(-((distancia-4.2)/.39)**2)*(np.cos(x*1.65+y*1.65)>-.43)
        grano=r.normal(0,1,(h,w))
        relieve=tubo(1.65,2.1)+.57*tubo(.75,3.35)+costura*.22+.042*grano
        dy,dx=np.gradient(relieve,49/h,296/w)
        normal=np.stack([-dx,dy,np.ones_like(dx)],2)
        normal/=np.linalg.norm(normal,axis=2,keepdims=True)
        roce=np.exp(-((distancia-2.85)/.48)**2)*np.clip(.57+grano*.24,0,1)
        cine=Image.open(Path(SAL)/'tex_4096/faja_uip.png').convert('L')
        base=np.asarray(cine.resize((w,h),Image.Resampling.LANCZOS),float)
        tono=base+grano*5+55*roce+31*costura
        tono*=np.interp(distancia,[0,.9,1.3,2.1,3.2,4.7,7],[.09,.16,.29,.55,.72,.92,1])
        for nombre,a in [('ribete',np.repeat(tono[:,:,None],3,2)),('ribete_n',127.5*(1+normal))]:
            Image.fromarray(np.uint8(np.clip(a,0,255))).save(d/(nombre+'.png'))

def fibras(z):
    """Orientar las láminas de cada pelo para que no se vean de canto."""
    v=z['v'].copy()
    if z['n']=='barba':
        p=v.reshape(-1,3,3)
        raiz=p[:,:2].mean(1)
        t=p[:,2]-raiz
        t[:,2]-=.0011
        t[:,0]+=np.sign(raiz[:,0])*.00048
        p[:,2]=raiz+t
        lado=np.cross(t,[0,1,0])
        lado*=.000145/np.maximum(np.linalg.norm(lado,axis=1,keepdims=True),1e-8)
        p[:,0]=raiz-lado
        p[:,1]=raiz+lado
    else:
        p=v.reshape(-1,3,3,3)
        c=p.mean(2)
        t=c[:,2]-c[:,0]
        c+=np.linspace(0,.27,3)[None,:,None]*t[:,None,:]
        c[:,:,1]-=.00055
        lado=np.cross(t,[0,1,0])
        lado*=.00019/np.maximum(np.linalg.norm(lado,axis=1,keepdims=True),1e-8)
        delta=lado[:,None,:]*np.array([.78,1,.16])[None,:,None]
        p[:,:,0]=c-delta
        p[:,:,2]=c+delta
    return dict(z,v=v,NV=None,nor=None)

if __name__=='__main__':mapas()
