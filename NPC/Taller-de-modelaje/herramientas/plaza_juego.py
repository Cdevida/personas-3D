"""Cinco salidas con la base y los gestos del taller."""
import os,sys,pickle
sys.path.insert(0,os.path.dirname(__file__))
from azahar_juego import *
import azahar_juego as az
import plaza_ropa as ropero
az.vestir=ropero.vestir
if ropero.ella:az.flexiona=lambda P,q:None
import peinado
peinado.peina=ropero.peina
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
azahar_ajuste.manga=lambda P,q:None
def reducir(z,k):
    t=sum(len(a)-2 for a in z['f'])
    if z['n']=='barba':
        ix=np.arange(0,len(z['v'])//3,[4,7,48][k])[:,None]*3+np.arange(3)
        a=dict(z,f=np.arange(ix.size).reshape(-1,3),nor=None,uv=None)
        for campo in ('v','col','w','D','NV'):
            if z.get(campo) is not None:a[campo]=z[campo][ix.ravel()]
        return a
    fraccion=([.835,.35,.095] if ropero.ella else [.76,.35,.095])[k]
    if not ropero.ella and k==0:
        if z['n']=='pelo_ondas':return az.guia_original(z,k)
        if z['n'].startswith('pelo_hebras_'):return az.guia_original(z,k)
        fraccion=.74 if z['n'] in ('pelo_raices','pelo_sueltos') else 1.
    return simplifica(z,max(12,int(t*fraccion)))

az.guia_original=az.guia
az.guia=reducir
class Patio(az.Civil):
    def guarda(self,f):
        for m in self.j['materials']:
            if m['name']=='mechon':m['alphaCutoff']=.32 if ficha.barba else .38
            if m['name'] in ('cabeza','cuerpo'):
                m['pbrMetallicRoughness']['roughnessFactor']=.76
                m['extensions']=dict(KHR_materials_specular=dict(specularFactor=.32))
        return super().guarda(f)

def acaba(P,E,modo,A):
    ex.PRESU['LOD0']['cejas']=2220
    if ropero.ella:
        az.bajo=lambda P,q:None
        if modo!="cuerpo":
            from plaza_falda import holguras
            holguras(P,E["q"])
    elif modo!='cuerpo':
        for z in P:
            v=z['v']
            x,y,h=v.T
            if z['n'] in ('polo','ribete'):
                k=paso(1.134,.962,h)
                x*=1+.168*k
                y+=.061*k*paso(-.04,.078,y)
            if z['n'] in ('pantalon','bragueta','bolsillos','costado'):
                v[:,:2]*=1-.13*paso(.857,.978,h)[:,None]
            if z['n']=='brazos':
                for j in (12,35):
                    q=E['q']
                    d=u(q[j+1]-q[j])
                    t=(v-q[j])@d
                    k=(x*q[j,0]>0)&(t<.071)
                    v[k]+=(q[j]+d*t[k,None]-v[k])*(.38*paso(.071,.044,t[k]))[:,None]
    from plaza_remate import remata
    remata(P,E,modo)
    return nivel(P,E,modo,A)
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
            if n in ('polo','ribete'):return "blusa" if ropero.ella else "camisa"
            if n in ('pantalon','bragueta','bolsillos','costado'):return "falda" if ropero.ella else "pantalón"
            if n.startswith('bota_'):return "sandalias" if ropero.ella else "botines"
            if n in ('joyas','riñonera'):return n
            return nombre(z)
        ex.nombre=nombre_civil
        escribe(acaba(P,E,modo,A),E,A,modo)
