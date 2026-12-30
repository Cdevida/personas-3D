"""Cinco salidas con la base y los gestos del taller."""
import os,sys,pickle
sys.path.insert(0,os.path.dirname(__file__))
from azahar_juego import *
import azahar_juego as az
import patio_ropa as ropero
az.vestir=ropero.vestir
import patio_remate as retoque
import azahar_ajuste
animaciones=ex.anima
def anima_patio(E,A):
    clips,base=animaciones(E,A)
    if not ficha.barba:
        pesos=clips['reir'][2]
        pesos[:,1]*=.64
        pesos[:,0]*=.30
    return clips,base
ex.anima=anima_patio
az.asiento=lambda P,q:None
def manga_patio(P,q):
    for z in P:
        if z["n"]=="ribete" and abs(z["v"][:,0].mean())>.11:z["w"][:]=np.eye(54)[34 if z["v"][:,0].mean()>0 else 11]
azahar_ajuste.manga=manga_patio
expresiones_base=ex.expresiones
def rostro(E):
    from facciones_nispero import forma
    X=expresiones_base(E)
    if ficha.barba:forma(X['sonrisa'],E['oz'],ficha,True)
    return X
ex.expresiones=rostro

def reducir(z,k):
    if z['n']=='pelo_rizo':return z
    if z['n']=='barba' and k==0:
        ix=np.arange(0,len(z['v'])//3,2)[:,None]*3+np.arange(3)
        a=dict(z,f=np.arange(ix.size).reshape(-1,3),nor=None,uv=None)
        for campo in ('v','col','w','D','NV'):
            if z.get(campo) is not None:a[campo]=z[campo][ix.ravel()]
        return a
    if z['mat']!='mechon' and z['n']!='pelo_hebras':return mechon(z,'LOD'+str(k))
    m=len(z['v'])//2//(len(z['v'])//2-len(z['f']))
    # Muestrear guías completas, con más tramos para las espirales.
    proporcion=([.32,.25,.10] if ficha.barba else [.38,.23,.09])[k]
    pasos=min(m,[10 if m>10 else 7,6,4][k])
    if ficha.barba and k==0:pasos=min(m,6)
    if z['n']=='pelo_hebras':
        proporcion=([.186,.045,.009] if ficha.barba and z['mat']=='cana' else [.096,.034,.009])[k];pasos=min(m,[7,4,3][k])
    cantidad=len(z['v'])//(2*m)
    n=max(1,int(cantidad*proporcion))
    ix=np.arange(len(z['v'])).reshape(cantidad,m,2)[np.linspace(0,cantidad-1,n).round().astype(int)][:,np.linspace(0,m-1,pasos).round().astype(int)]
    v=z['v'][ix];c=v.mean(2,keepdims=True)
    v=c+(v-c)*min(1.12 if ficha.barba and z["n"]=="pelo_hebras" else 2.4,(cantidad/n)**.57)
    j=2*(np.arange(n)[:,None]*pasos+np.arange(pasos-1))
    caras=np.stack([j,j+1,j+3,j+2],2).reshape(-1,4)
    indices=ix.ravel()
    salida=dict(z,v=v.reshape(-1,3),f=caras)
    for campo in ('uv','nor'):
        if z[campo] is None:continue
        datos=np.empty((cantidad*m*2,z[campo].shape[1]))
        datos[np.asarray(z['f']).ravel()]=z[campo]
        salida[campo]=datos[indices][caras.ravel()]
    for campo in ('col','w','D','NV'):
        if z.get(campo) is not None:salida[campo]=z[campo][indices]
    return salida

az.guia=reducir
class Patio(az.Civil):
    def guarda(self,f):
        for m in self.j['materials']:
            if m['name']=='mechon':m['alphaCutoff']=.32 if ficha.barba else .18
            if m['name'] in ('cabeza','cuerpo'):
                m['pbrMetallicRoughness']['roughnessFactor']=.76
                m['extensions']=dict(KHR_materials_specular=dict(specularFactor=.32))
        return super().guarda(f)

def acaba(P,E,modo,A):
    if modo!='cuerpo':
        for z in P:
            if "w" not in z:z["w"]=np.eye(54)[[z["hueso"]]*len(z["v"])]
            if z['n']=='pelo_laminas':
                v=z['v'];x,y,h=(v-[0,0,E['oz']]).T
                if ficha.barba:
                    v[:,0]+=np.sign(x)*.005*paso(.05,.074,abs(x))*paso(-.03,.026,h)
                    k=paso(-.009,.025,y)*paso(.06,-.013,h)
                    v[:,2]-=.013*k
                    v[:,0]+=.003*k*np.sin(h*114+8*y)
                    z['col']+=k[:,None]*.16
                else:
                    borde=paso(.063,.118,h)+paso(.076,.11,abs(x))
                    z['col']*=1+np.minimum(borde,1)[:,None]*[1.13,.91,.72]
    if not ficha.barba:
        from patio_nuca import nuca
        P=[z for z in P if not(z['n']=='pelo_hebras' and len(z['v'])==600 and z['v'][:,1].mean()>0)]
        nuca(P,E)
    if ficha.barba and modo!="cuerpo":
        from patio_nuca import nuca
        nuca(P,E)
        # Holgura de movimiento del antebrazo en los costados. Mantener el frente.
        for pieza in P:
            if pieza['n'] not in ('polo','ribete'):continue
            v=pieza['v']
            x,y,h=v.T
            f=paso(1.179,1.106,h)*paso(.078,.158,abs(x))
            x*=1-.117*f
            a=np.arctan2(x,-y)
            onda=.0025*np.sin(104*h+4*np.sin(a*2)+1.2*np.sin(a*5))*paso(1.176,.987,h)*paso(.86,.933,h)
            x+=onda*np.sin(a)
            y-=onda*np.cos(a)
            if pieza['n']=='ribete' and h.min()>1.32 and y.max()>.04:
                x-=np.sign(x.mean())*.006*paso(.022,.073,y)
    if ficha.barba:retoque.canas(P)
    else:
        retoque.copa(P,E,int(modo[-1]) if modo.startswith('LOD') else 0)
        retoque.remata(P,E,modo)
    salida=nivel(P,E,modo,A)
    return salida
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    modo=sys.argv[sys.argv.index('--')+1]
    ruta=SAL+'preparado.pkl'
    if modo in ("monta","prepara","ajusta"):
        P,E=montar() if modo!="prepara" else pickle.load(open(SAL+'agente.pkl','rb'))
        for z in P:
            if "w" not in z:z["w"]=np.eye(54)[[z["hueso"]]*len(z["v"])]
            if z['n'] in ('polo','exterior'):
                z['f']=np.array([(a[0],a[j],a[j+1]) for a in z['f'] for j in range(1,len(a)-1)])
                from civil_ropa import mapa
                z['uv']=mapa(z['v'],z['f'])
        A=agarra(P,E) if modo=='monta' else dict(np.load(SAL+'agarre.npz'))
        uñas(P,E)
        P=prepara(P,E,A)
        pickle.dump((P,E,A),open(ruta,'wb'))
    else:
        ropero.materiales(TAB)
        TAB['plata']=((.269,.25,.229),.61,0,None,None,1)
        if not ficha.barba:
            TAB['bucle']=((1,1,1),.63,0,None,None,1)
        P,E,A=pickle.load(open(ruta,'rb'))
        ex.Glb=Patio
        ex.canesu=lambda z,q:[z]
        def nombre_civil(z):
            n=z['n']
            if n in ("piernas","escote"):return "piel"
            if n in ('polo','ribete'):return "blusa" if ropero.ella else "polo"
            if n in ('pantalon','bragueta','bolsillos','costado'):return "falda" if ropero.ella else "pantalón"
            if n.startswith('bota_'):return "zapatillas" if ropero.ella else "náuticos"
            if n in ('joyas','riñonera'):return n
            return nombre(z)
        ex.nombre=nombre_civil
        escribe(acaba(P,E,modo,A),E,A,modo)
