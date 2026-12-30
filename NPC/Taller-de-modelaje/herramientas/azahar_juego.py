"""Entrada independiente del ropero civil para el exportador del Taller."""
import os,sys,pickle
sys.path.insert(0,os.path.dirname(__file__))
import exporta as ex
from exporta import *
from azahar_ropa import vestir,materiales
abrigo='riñonera'
from bota_negra import flexiona

def guia(z,k):
    if z['mat']!='mechon':
        return mechon(z,'LOD'+str(k))
    f=np.asarray(z['f'])
    cantidad=len(z['v'])//2-len(f)
    m=len(z['v'])//2//cantidad
    larga=z['n']=='pelo_ondas'
    n=max(1,int(cantidad*([.70,.36,.15] if larga else [.91,.52,.15])[k]))
    pasos=min(m,([23,13,8] if larga else [14,8,5])[k])
    if ficha.peinado in ("afro","platino"):n=max(1,int(cantidad*[.855,.41,.13][k]))
    i=np.linspace(0,cantidad-1,n).round().astype(int)
    j=np.linspace(0,m-1,pasos).round().astype(int)
    ix=np.arange(len(z['v'])).reshape(cantidad,m,2)[i][:,j]
    v=z['v'][ix]
    c=v.mean(2,keepdims=True)
    v=c+(v-c)*min(3.1,(cantidad/n)**.74)
    a=2*(np.arange(n)[:,None]*pasos+np.arange(pasos-1))
    caras=np.stack([a,a+1,a+3,a+2],2).reshape(-1,4)
    ix=ix.ravel()
    z=dict(z,v=v.reshape(-1,3),f=caras)
    for campo in ('uv','nor'):
        if z[campo] is None:continue
        datos=np.empty((cantidad*m*2,z[campo].shape[1]))
        datos[f.ravel()]=z[campo]
        z[campo]=datos[ix][caras.ravel()]
    for campo in ('col','w','D','NV'):
        if z.get(campo) is not None:z[campo]=z[campo][ix]
    return z

def montar():
    from ropa import persona
    v,p,y,Q,q,x,dz=persona()
    x=x+[0,0,.020]
    q=q+[0,0,.020]
    piezas.clear()
    ML.EJES=q
    ML.MANGA=q[11,2]-.049
    cabeza(x,None,None,False)
    for z in piezas:
        if 'w' not in z:z['w']=np.eye(54)[[z['hueso']]*len(z['v'])]
    E=dict(v=v,p=p,Q=Q,q=q,x=x,dz=dz,manga=ML.MANGA,cp=ML.CP,goma=ML.GOMA,sitio_funda=q[0],sitio_porra=q[0])
    vestir(x,q,E)
    flexiona(piezas,q)
    print('saliente',E['saliente'],flush=True)
    pickle.dump((piezas,E),open(SAL+'agente.pkl','wb'))
    return piezas,E

def bajo(P,q):
    # Abrir la cara anterior sobre la lengüeta y evitar que el dobladillo vuelva hacia dentro.
    for z in P:
        if z['n'] not in ('pantalon','costado'):continue
        v=z['v']
        for j in (8,31):
            d=q[j+1]-q[j]
            d=u(d*[1,1,0])
            k=(v[:,2]<.145)&(q[j,0]*v[:,0]>0)
            a=v[k]
            radio=(a-q[j])*[1,1,0]
            fuerza=paso(.14,.099,a[:,2])*paso(.018,.064,radio@d)
            a+=d*(.023*fuerza[:,None])
            a[:,2]=np.maximum(a[:,2],.092+.011*fuerza)
            v[k]=a

def oleaje(P,oz):
    # Fase común por altura, con desfase entre grupos vecinos, también tras reducir guías.
    for z in P:
        if z['n']!='pelo_ondas':continue
        v=z['v']
        x,y,h=v.T
        d=oz-h
        k=paso(.004,.118,y)*paso(.006,.115,d)
        y-=.012*paso(-.045,-.081,y)*paso(.127,.185,d)
        fase=68*d+1.3*np.sin(52*x)
        x+=k*(.011*np.sin(fase)+.003*np.cos(fase*1.6))
        y+=k*(.003*np.cos(fase)+.002)
        y-=paso(.011,.074,y)*paso(.08,.207,d)*(.020+.005*paso(.25,.39,d)-.006*paso(.090,.12,abs(x)))
        z['col']*=np.clip(.95+.22*np.sin(fase+1.8),.75,1.16)[:,None]

def asiento(P,q):
    # La cadena rodea la nuca sobre el vivo de canalé. Espacio para el giro de las clavículas.
    for z in P:
        v=z['v']
        x,y,h=v.T
        if z['n']=='joyas' and z.get('hueso')==5:
            v+=np.array([-.0035*np.sign(x.mean()),.005,.009])
        if z['n']=='joyas' and z.get('hueso') is None:
            lateral=paso(.038,.061,abs(x))*paso(-.065,-.019,y)
            trasera=paso(-.033,.005,y)
            v[:,0]+=.0034*np.sign(x)*lateral
            v[:,2]+=.0064*lateral
            v[:,1]-=.002*paso(.034,.049,abs(x))*paso(-.047,-.066,y)
            v[:,2]+=.0034*paso(.03,.046,abs(x))*paso(-.022,-.007,y)
            v[:,1]+=.0048*trasera
            v[:,2]-=.009*paso(-.061,-.017,y)*paso(.055,.078,abs(x))*paso(.017,-.004,y)
            v[:,0]+=.003*paso(-.051,-.015,y)*paso(.014,.047,abs(x))*np.sign(x)
            w=z['w']
            k=.75*trasera*paso(.061,.026,abs(x))
            w*=1-k[:,None]
            w[:,4]+=k
        if z['n'] in ('pantalon','bragueta','bolsillos','costado'):
            k=paso(q[0,2]-.05,q[0,2]+.01,h)*paso(-.044,-.089,y)
            v[:,1]+=.011*k
        if z['n'] in ('polo','ribete'):
            v[:,1]-=.008*paso(q[0,2]+.096,q[0,2]+.025,h)*paso(-.06,-.113,y)
            for j in (6,29):
                k=.139*paso(q[0,2]+.066,q[0,2]+.026,h)*paso(-.049,-.121,y)*paso(.008,.066,np.sign(q[j,0])*x)
                z['w']*=1-k[:,None]
                z['w'][:,j]+=k

def nivel(P,E,niv,A):
    ex.DESFASE=E['oz']-1.629
    if ficha.peinado=='ondas':
        from azahar_ajuste import mechones,eslabones
        oleaje(P,E['oz'])
        mechones(P,E['oz'])
        eslabones(P)
    if ficha.peinado=='afro':
        from azahar_ajuste import eslabones
        eslabones(P)
        from apoyo_barrio import menton
        menton(P,E["oz"])
    if niv=='cuerpo':
        P=interior(P,E)
        Q,q=manos_atras(E,1.,A)
        R=Q@E['Q'].transpose(0,2,1)
        for z in P:
            if z['n'] not in ('tirantes','brazos'):continue
            w,v=z['w'],z['v']
            d=deforma(v,w,E['q'],R,q,.65)-deforma(v,w,E['q'],R,q,0.)
            M=np.einsum('vn,nij->vij',w,R)
            k=paso(E['q'][11,2]-.26,E['q'][11,2]-.09,v[:,2])
            z['D']=np.zeros((len(v),17,3))
            z['D'][:,16]=np.linalg.solve(M+.002*np.eye(3),d[...,None])[...,0]*k[:,None]
    else:
        cuello=next(z for z in P if z['n']=='boca')
        v=cuello['v']
        v[:,2]-=.032*paso(.054,.103,abs(v[:,0]))*paso(E['q'][4,2]+.025,E['q'][4,2]-.004,v[:,2])
        if ficha.sexo=="M":asiento(P,E["q"])
        bajo(P,E["q"])
        from civil_ropa import iguala_codo
        iguala_codo(P,E["q"])
        from civil_sisa import manga_corta
        manga_corta([z for z in P if z['n']=='brazos'],E['q'])
        from azahar_ajuste import manga
        manga(P,E['q'])
        if ficha.peinado=="ondas":
            from azahar_ajuste import caida
            caida(P,E["q"])
        if ficha.peinado in ("afro","platino"):
            from apoyo_barrio import ajusta,sarga
            sarga(P,E["q"])
            if ficha.peinado=="platino":
                from prendas import delantero
                delantero(P,E["q"])
                from azahar_ajuste import caida
                caida(P,E["q"])
                from apoyo_barrio import cintura
                cintura(P,E["q"])
            if ficha.peinado=="afro":
                from azahar_ajuste import caida
                caida(P,E["q"],True)
                from apoyo_barrio import remates,tobillos
                remates(P,E["q"])
                tobillos(P,E)
                from apoyo_barrio import rodillas
                rodillas(P,E["q"])
            ajusta(P,E["q"],ficha)
    # El bajo cubre las últimas lazadas. Terminar los cruces antes de la caña.
    P=[z for z in P if z['n']!='bota_cordón' or z['v'][:,2].max()<ficha.suela+.074]
    ex.boca.ajusta(P,E['x'],niv)
    if niv=='cine':return piel_junta([subdivide1(z) if z.get('sub') and z['n']=='brazos' else z for z in P])
    piel_junta(P)
    k=0 if niv=='cuerpo' else int(niv[-1])
    B=dict(ex.PRESU['LOD'+str(k)])
    B.update(polo=[7600,3900,1700][k],pantalon=[6700,3800,1580][k],exterior=[10500,5200,2200][k])
    salida=[]
    for z in P:
        n=z['n']
        if n.startswith('pelo') or n=='barba':
            salida.append(guia(z,k))
            continue
        if n=='uña' and k:continue
        t=sum(len(a)-2 for a in z['f'])
        if k==2 and n in ('costado','bolsillos','ribete','bragueta','detalle_abrigo') and z['mat'] not in ('lana','cuero usado'):continue
        if k==1 and n in ('costado','bragueta'):continue
        if k==2 and t<60 and n.startswith('detalle'):continue
        lim=B.get(n,max(16,int(t*[.82,.38,.16][k])))
        if n=='brazos' and niv=='cuerpo' or n in ('piel','boca') and k==0:lim=t
        if n in ('detalle_abrigo','bolsillos','ribete','bragueta','costado'):
            lim=max(8,int(t*[.34,.115,.049][k]))
        if n in ('esmalte','dientes','paladar'):lim=t
        if k==2 and n in ('polo','exterior','pantalon','brazos'):lim=int(lim*.81)
        if n.startswith('bota_') or n in ('riñonera','joyas'):
            lim=max(10,int(t*[.83,.41,.19][k]))
        if lim:salida.append(simplifica(z,lim))
    return salida

class Civil(ex.Glb):
    def guarda(self,f):
        j=self.j
        m=j['meshes'][0]
        ext=[p for p in m['primitives'] if p['extras']['nombre']==abrigo]
        if ext:
            m['primitives']=[p for p in m['primitives'] if p not in ext]
            j['nodes'][0]['children'].append(len(j['nodes']))
            j['nodes'].append(dict(name=abrigo,mesh=len(j['meshes']),skin=0))
            j['meshes'].append(dict(m,name=abrigo,primitives=ext))
            for a in j['animations']:
                for c in list(a['channels']):
                    if c['target']['path']=='weights':
                        a['channels'].append(dict(c,target=dict(node=len(j['nodes'])-1,path='weights')))

        for mat in j['materials']:
            if ficha.peinado in ("afro","platino") and mat["name"] in ("cuerpo","cabeza"):
                mat["pbrMetallicRoughness"]["roughnessFactor"]=.76
                mat["extensions"]=dict(KHR_materials_specular=dict(specularFactor=.32))
            if ficha.peinado=="afro" and mat["name"]=="mechon":
                mat["alphaCutoff"]=.174
                mat["pbrMetallicRoughness"]["baseColorFactor"]=[.65,.72,.81,1.]
            if ficha.peinado=='ondas' and mat['name']=='mechon':
                mat['alphaCutoff']=.147
                mat['pbrMetallicRoughness']['baseColorFactor']=[.883,.738,.683,1.]
            if mat['name'] in ('punto','sarga','nylon'):
                mat['extensions']=dict(KHR_materials_specular=dict(specularFactor=.18 if mat['name']=='punto' else .46))
            if mat['name'] in ('mechon','mechon_f','ceja','brillo'):
                mat.pop('normalTexture',None)
                mat.pop('extensions',None)
                mat['pbrMetallicRoughness']['roughnessFactor']=.88
                mat['extensions']=dict(KHR_materials_specular=dict(specularFactor=.105))
        j['extensionsUsed']=['KHR_materials_specular']
        return super().guarda(f)

if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    modo=sys.argv[sys.argv.index('--')+1]
    ruta=SAL+'preparado.pkl'
    if modo in ('monta','prepara'):
        P,E=montar() if modo=='monta' else pickle.load(open(SAL+'agente.pkl','rb'))
        for z in P:
            if z['n'] in ('polo','exterior'):
                z['f']=np.array([(a[0],a[j],a[j+1]) for a in z['f'] for j in range(1,len(a)-1)])
                from civil_ropa import mapa
                z['uv']=mapa(z['v'],z['f'])
        A=agarra(P,E) if modo=='monta' else dict(np.load(SAL+'agarre.npz'))
        uñas(P,E)
        P=prepara(P,E,A)
        pickle.dump((P,E,A),open(ruta,'wb'))
    else:
        materiales(TAB)
        P,E,A=pickle.load(open(ruta,'rb'))
        ex.Glb=Civil
        ex.canesu=lambda z,q:[z]
        def nombre_civil(z):
            n=z['n']
            if n in ('polo','ribete'):return 'camiseta'
            if n in ('pantalon','bragueta','bolsillos','costado'):return 'vaquero'
            if n.startswith('bota_'):return 'zapatillas'
            if n in ('joyas','riñonera'):return n
            return nombre(z)
        ex.nombre=nombre_civil
        escribe(nivel(P,E,modo,A),E,A,modo)
