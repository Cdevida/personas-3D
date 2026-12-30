"""Compensación sRGB por zonas anatómicas del estudio."""
import numpy as np
from matices_barrio import palma

def cuerpo(c,z,local,y,alto,f,paso):
    palma(c,local,y,alto,paso)
    if hasattr(f,"luz_blender"):c+=(np.isfinite(local[...,0])*paso(.48,.21,alto))[...,None]*f.luz_blender[2]
    if hasattr(f,"dorso"):
        peso=np.isfinite(local[...,0])*paso(.013,-.009,y)*paso(.028,-.057,alto)
        c+=peso[...,None]*f.dorso
    c+=paso(-.24,-.154,z)[...,None]*f.tono[2]

def cutis(c,h,mapa,oz,f,paso):
    for i in range(0,len(c),128):
        m=slice(i,i+128)
        x,y,z=np.nan_to_num(mapa[m]).transpose(2,0,1)
        z-=oz
        if hasattr(f,"luz_blender"):c[m]+=medios(x,y,z,f,paso)
        frente=paso(.004,.028,z)*paso(.09,.062,z)
        mejilla=paso(.014,.032,abs(x))*paso(.079,.052,abs(x))*paso(.002,-.018,z)*paso(-.083,-.045,z)
        nariz=np.exp(-(x/.019)**2-((z+.028)/.027)**2)
        h[m]*=np.clip(frente+mejilla+nariz,0,1)*paso(-.06,-.12,y)
        c[m]+=(frente[...,None]*f.tono[0]+mejilla[...,None]*f.tono[1])*paso(-.05,-.11,y)[...,None]+paso(-.1,-.136,z)[...,None]*f.tono[2]

def brillo(o,v,oz,t,b,poro):
    from anat import paso
    x,y,z=(v-[0,0,oz]).T
    k=np.clip(np.exp(-(x/.021)**2-((z+.027)/.027)**2)+np.exp(-((abs(x)-.042)/.024)**2-((z+.025)/.023)**2)+paso(.012,.036,z),0,1)*paso(-.065,-.124,y)
    if not o.data.attributes.get('Brillo'):
        o.data.attributes.new('Brillo','FLOAT','POINT').data.foreach_set('value',k.astype('f'))
    a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='Brillo'
    for socket,factor in [(b.inputs['Specular IOR Level'],.31),(poro.inputs['Strength'],.17)]:
        m=t.nodes.new('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=factor
        t.links.new(a.outputs['Fac'],m.inputs[0]);t.links.new(m.outputs[0],socket)

def visor(d,f):
    """Generar los dos atlas de inspección a partir de los originales de Blender."""
    from PIL import Image
    def paso(a,b,x):
        t=np.clip((x-a)/(b-a),0,1)
        return t*t*(3-2*t)
    oz=float(np.load(d+'anatomia.npz')['oz'])
    for cara,n in [(True,'piel_cabeza'),(False,'piel_cuerpo')]:
        mapa=np.load(d+('mapa.npy' if cara else 'altura_piel.npy'),mmap_mode='r')[::-1]
        if not cara:lateral=np.load(d+"lateral_piel.npy",mmap_mode="r")[::-1]
        if not cara and hasattr(f,"luz_visor"):local=np.load(d+"brazo.npy",mmap_mode="r")[::-1]
        c=np.asarray(Image.open(d+n+'.png')).copy()
        for i in range(0,len(c),128):
            m=slice(i,i+128)
            v=np.nan_to_num(mapa[m])
            cambio=0
            if cara:
                x,y,z=v.transpose(2,0,1)
                z-=oz
                frente=paso(.004,.028,z)*paso(.09,.062,z)
                mejilla=paso(.014,.032,abs(x))*paso(.079,.052,abs(x))*paso(.002,-.018,z)*paso(-.083,-.045,z)
                cambio=(frente[...,None]*f.juego[0]+mejilla[...,None]*f.juego[1])*paso(-.05,-.11,y)[...,None]
            else:
                z=v-oz
                x,y=np.nan_to_num(lateral[m]).transpose(2,0,1)
            cuello=paso(-.124,-.152,z)*paso(-.234,-.172,z) if f.barba else paso(-.102,-.123,z)*paso(-.176,-.139,z)
            cambio=cambio+cuello[...,None]*f.juego[2]*((paso(.101,.046,abs(x))*paso(.015,-.066,y))[...,None])
            if hasattr(f,"luz_visor"):
                if cara:cambio+=medios(x,y,z,f,paso,True)
                elif not f.barba:cambio+=medios(x,y,z,f,paso,True)+medios(x,y,z,f,paso)
                if not cara:cambio+=(np.isfinite(local[m,...,0])*paso(.48,.21,np.nan_to_num(local[m,...,2])))[...,None]*(np.array(f.luz_visor[2])-f.luz_blender[2])
            c[m]=np.clip(c[m]+cambio,0,255)
        Image.fromarray(c).save(d+n+'_visor.png')


def raiz(f,az,el,borde,x,y,z,paso,r):
    """Sombra bajo la raíz con borde irregular. No pigmentar el pabellón."""
    if getattr(f,"segunda",False):
        k=paso(-4,12,el-borde+r.normal(0,1.7,az.shape)+np.sin(az*.17))
        oreja=paso(.068,.081,abs(x))*paso(-.086,-.063,y)*paso(-.009,-.028,y)*paso(.020,-.006,z)
        return k*(1-oreja)*paso(-.09,-.066,z)
    delta=el-borde+1.6*np.sin(az*.62)+r.normal(0,.92,az.shape)
    posterior=paso(110,145,az)
    if not f.barba:
        delta+=r.normal(0,1.4,az.shape)+2*np.sin(az*.37)
        posterior*=.12
    k=paso(-3,4,delta+posterior*9)*paso(-.092,-.069,z)
    oreja=paso(.067,.080,abs(x))*paso(-.084,-.055,y)*paso(-.009,-.028,y)*paso(.020,-.006,z)
    return k*(1-oreja)

def medios(x,y,z,f,paso,visor=False):
    """Transición del malar a la rama mandibular. Iluminación lateral asimétrica."""
    malar,angulo,brazo=f.luz_visor if visor else f.luz_blender
    lateral=paso(-.034,.034,x)[...,None]
    def gradiente(par):
        return par[0]+lateral*(np.array(par[1])-par[0])
    bajo=paso(-.051,-.087,z) if f.barba else paso(-.046,-.074,z)
    peso=paso(.019,.051,abs(x))*paso(.003,-.024,z)*paso(-.143,-.107,z)*paso(-.005,-.083,y)
    if f.barba:
        peso*=paso(-.034,-.094,y)
        if visor:
            surco=np.exp(-((z+.057)/.016)**2)*paso(.021,.049,abs(x))*paso(-.05,-.10,y)
            extra=surco[...,None]*gradiente([[24,14,1],[9,7,3]])
        else:extra=0
    else:
        peso*=paso(-.028,-.106,y)
        surco=np.exp(-((z+.049)/.013)**2-((abs(x)-.046)/.021)**2)*paso(-.065,-.115,y)
        extra=surco[...,None]*(gradiente([[42,12,1],[14,6,4]]) if visor else gradiente([[-29,-6,9],[-8,-5,2]]))
    return extra+peso[...,None]*((1-bajo[...,None])*gradiente(malar)+bajo[...,None]*gradiente(angulo))

if __name__=='__main__':
    from fichero import SAL,ficha
    visor(SAL,ficha)
