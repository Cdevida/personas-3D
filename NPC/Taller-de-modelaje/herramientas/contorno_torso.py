"""Secciones horizontales del tejido en el primer fotograma de reposo."""
import numpy as np

ALTURAS=(.29,.40,.58,.78,.945)

def mide(g,b,dat,mat):
    nodos=g['nodes']
    piel=g['skins'][0]
    juntas=piel['joints']
    local=[[n.get('rotation',[0,0,0,1]),n.get('translation',[0,0,0])] for n in nodos]
    reposo=next(a for a in g['animations'] if a['name']=='reposo')
    for canal in reposo['channels']:
        d=canal['target']
        if d['path'] in ('rotation','translation'):
            indice=reposo['samplers'][canal['sampler']]['output']
            local[d['node']][int(d['path']=='translation')]=dat(g,b,indice)[0]
    padre={h:i for i,n in enumerate(nodos) for h in n.get('children',[])}
    def mundo(i):
        m=mat(*local[i])
        return mundo(padre[i])@m if i in padre else m
    ejes=np.array([mundo(i) for i in juntas])
    matrices=ejes@dat(g,b,piel['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    alto=ejes[[11,34],1,3].mean()
    base=ejes[0,1,3]+.082
    cortes=[]
    for p in g['meshes'][0]['primitives']:
        if p.get('extras',{}).get('nombre')!='polo':continue
        if g['materials'][p['material']]['name'] not in ('pino','pique','fluor','reflectante'):continue
        def atributo(k):return dat(g,b,p['attributes'][k])
        v=atributo('POSITION')
        w=atributo('WEIGHTS_0')
        j=atributo('JOINTS_0')
        puntos=np.einsum('nk,nkij,nj->ni',w,matrices[j],np.c_[v,np.ones(len(v))])
        # Cortar cada arista por el plano, interpolando también el peso de la manga.
        manga=(w*np.isin(j,[11,12,34,35])).sum(1)
        triangulos=dat(g,b,p['indices']).reshape(-1,3)
        cortes.append(np.c_[puntos[:,:3],manga][triangulos])
    if not cortes:return
    t=np.concatenate(cortes)
    a=t.reshape(-1,4)
    c=np.roll(t,-1,axis=1).reshape(-1,4)
    def seccion(u):
        y=alto-u*(alto-base)
        k=(a[:,1]>=y)!=(c[:,1]>=y)
        x,_,z,m=(a[k]+(c[k]-a[k])*((y-a[k,1])/(c[k,1]-a[k,1]))[:,None]).T
        x,z=x[m<.38],z[m<.38]
        if len(x)<4:raise ValueError('Sección de polo incompleta')
        return [np.ptp(x),np.ptp(z),max(z)]
    return np.array([seccion(u) for u in ALTURAS])*1000
