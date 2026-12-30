"""Perfiles en mm sobre la línea pupilar. Misma envolvente en el atlas y en los folículos."""
import numpy as np

def arco(f,x):
    a,z,r=np.array(f.ceja_foto).T*.001
    return np.interp(abs(x),a,z)-.0007*np.sign(x),np.interp(abs(x),a,r,left=0,right=0)

def fondo(f,x,y,z,paso,r):
    h,w=arco(f,x)
    sombra=paso(.0007,.0025,w)*paso(-.098,-.122,y)*paso(w+.001,w*.34,abs(z-h))
    return sombra*r.uniform(.69,.94,x.shape)

def pigmento(f,az,el,borde,x,y,z,paso,r):
    v=el-borde-1.6*np.sin(az*.32)-r.normal(0,.94,x.shape)
    if f.barba or f.peinado=="platino":
        k=paso(45,76,az)
        densidad=paso(-1-5*k,6+31*k,v)*paso(-.096,-.019,z)**.84
        return np.clip(densidad+r.normal(0,.19,x.shape)*np.sin(densidad*np.pi),0,1)
    raya=paso(.0002,.0014,abs(x+.0005*np.sin(y*316)))*.65+.35
    return paso(-1,5,v)*np.where((z>.046)&(y<-.008),raya,1)*paso(-.086,-.063,z)

def menton(x,y,z):
    """Refuerzo localizado en la convexidad que refleja la luz de frente."""
    return np.exp(-(x/.017)**2-((z+.106)/.012)**2)*np.clip((-y-.106)/.019,0,1)

def fibras_miel(c,l):
    """Trama longitudinal con reflejos locales y separación entre haces al trasluz."""
    r=np.random.default_rng(591)
    h,w=l.shape
    x=np.arange(w)[None,:]
    y=np.linspace(0,1,h)[:,None]
    hebra=r.uniform(.69,1.2,(1,w))
    grupos=r.uniform(.55,1.1,(1,w//7+1))[:,x[0]//7]
    v=(np.maximum(l,10)/150)**.9
    brillo=.90+.11*np.sin(x*.17+y*21)
    c[:,:,:3]=np.clip((v*hebra*brillo)[...,None]*[217,168,113],0,255)
    c[:,:,3]*=np.where(grupos<.648,.04,1)*np.where(hebra<.75,.08,1)
