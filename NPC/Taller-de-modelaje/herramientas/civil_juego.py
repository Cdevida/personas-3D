"""Entrada independiente del ropero civil para el exportador del Taller."""
import os,sys,pickle
sys.path.insert(0,os.path.dirname(__file__))
import exporta as ex
from exporta import *
from civil_ropa import vestir,materiales,abrigo
from bota_negra import flexiona

def montar():
    from ropa import persona
    v,p,y,Q,q,x,dz=persona()
    x=x+[0,0,.020]
    q=q+[0,0,.020]
    piezas.clear()
    ML.EJES=q
    ML.MANGA=q[11,2]-.043 if ficha.sexo=='M' else q[13,2]+.054
    cabeza(x,None,None,False)
    for z in piezas:
        if 'w' not in z:z['w']=np.eye(54)[[z['hueso']]*len(z['v'])]
    E=dict(v=v,p=p,Q=Q,q=q,x=x,dz=dz,manga=ML.MANGA,cp=ML.CP,goma=ML.GOMA,sitio_funda=q[0],sitio_porra=q[0])
    vestir(x,q,E)
    flexiona(piezas,q)
    print('saliente',E['saliente'],flush=True)
    pickle.dump((piezas,E),open(SAL+'agente.pkl','wb'))
    return piezas,E

def nivel(P,E,niv,A):
    ex.DESFASE=E['oz']-1.629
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
        from civil_ropa import iguala_codo
        iguala_codo(P,E["q"])
        from civil_sisa import sisa
        sisa(P,E["q"])
        if ficha.sexo=="M":
            from civil_sisa import manga_corta
            manga_corta(P,E["q"])
            from civil_caida import canto_cuero
            canto_cuero(P,E["q"])
        else:
            from civil_sisa import traje
            traje(P,E["q"])
            from civil_sisa import faldon
            faldon(P,E['q'])
            from civil_sisa import remates
            remates(P,E['q'])
        from civil_caida import pliegues
        pliegues(next(z for z in P if z['n']=='exterior'),E['q'],ficha.sexo=='M',.0047 if ficha.sexo=='M' else .004)
    ex.boca.ajusta(P,E['x'],niv)
    if ficha.barba:
        from cabello_civil import puntas_cortas
        puntas_cortas(P,E['oz'])
    if ficha.barba:
        from piel_civil import sombra_barba
        sombra_barba(next(z for z in P if z['n']=='piel'),E['oz'],paso)
    if niv=='cine':return piel_junta([subdivide1(z) if z.get('sub') and z['n']=='brazos' else z for z in P])
    piel_junta(P)
    k=0 if niv=='cuerpo' else int(niv[-1])
    B=dict(ex.PRESU['LOD'+str(k)])
    B.update(polo=[7600,3900,1700][k],pantalon=[6700,3800,1580][k],exterior=[10500,5200,2200][k])
    salida=[]
    for z in P:
        n=z['n']
        if n.startswith('pelo') or n=='barba':
            if n=='barba' and k==0:
                f=np.asarray(z['f'])[::2]
                ix,caras=recorta(f)
                z=dict(z,v=z['v'][ix],w=z['w'][ix],D=z['D'][ix],NV=None,nor=None,uv=None,f=caras)
            salida.append(z if k==0 and n in ('pelo_vellon','pelo_lazos','pelo_mechas','pelo_frontal','barba') else mechon(z,'LOD'+str(k)))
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
            j['scenes'][0]['extras']['salientePecho']=float(E['saliente'])
        for mat in j['materials']:
            if mat['name'] in ('lana','cuero usado','denim'):
                mat['extensions']=dict(KHR_materials_specular=dict(specularFactor=.18 if mat['name']=='lana' else .46))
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
            if n in ('exterior','detalle_abrigo'):return abrigo
            if n=='polo':return 'camiseta' if ficha.sexo=='M' else 'camisa'
            if n in ('pantalon','bragueta'):return 'vaquero' if ficha.sexo=='M' else 'pantalón'
            if n.startswith('bota_'):return 'botines' if ficha.sexo=='M' else 'zapatos'
            return nombre(z)
        ex.nombre=nombre_civil
        escribe(nivel(P,E,modo,A),E,A,modo)
