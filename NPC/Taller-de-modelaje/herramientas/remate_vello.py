"""Reorientación de hebras cortas conservando raíces, recuento y animaciones."""
import numpy as np

def unidad(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)

def peina(clave,lee,pon,nivel):
    m,pieza,mat=clave
    if m=='cabello':
        # Cada cinta tiene cuatro pares, salvo las hebras mínimas de lejos.
        pasos=2 if nivel=='LOD2' and mat!='mechon' else 4
        v=lee('POSITION').reshape(-1,pasos,2,3)
        p=v.mean(2)
        raiz=p[:,0]
        n=unidad((raiz-[0,.055,.006])/[.077**2,.101**2,.105**2])
        avance=p[:,-1]-raiz
        # Apoyar la guía en la tangente local sin formar grumos en las puntas.
        tang=avance-n*np.sum(avance*n,1,keepdims=True)
        curva=unidad(tang+.001*np.cross(n,[.12,1.,-.3]))
        largo=np.clip(np.linalg.norm(tang,axis=1),.005,.011)
        t=np.linspace(0,1,pasos)[None,:,None]
        recorrido=t*largo[:,None,None]
        alto=.00155*np.sin(1.95*t)-recorrido**2/.18
        centro=raiz[:,None]+recorrido*curva[:,None]+alto*n[:,None]
        lado=unidad(np.cross(curva,n))
        grosor=np.clip(np.linalg.norm(v[:,:,0]-v[:,:,1],axis=2).max(1),.00032,.00073)
        ancho=(.92-.85*t**1.8)*grosor[:,None,None]
        tira=centro[:,:,None,:]+lado[:,None,None,:]*ancho[:,:,None,:]*np.array([-.5,.5])[None,None,:,None]
        pon('POSITION',tira.reshape(-1,3))
        pon('NORMAL',np.repeat(n,2*pasos,axis=0))
        color=lee('COLOR_0').reshape(-1,pasos,2,3)
        pon('COLOR_0',np.clip(.76+.26*(color-.72),0,1).reshape(-1,3))
        return True
    if pieza!='pelo' or mat not in ('barba_uip','cana'):return False
    v=lee('POSITION').reshape(-1,3,3)
    raiz=v[:,:2].mean(1)
    x,y,z=raiz.T
    normal=unidad(np.stack([x/.066,np.clip((y-1.664)/.052,-1,0),np.maximum(.05,(z-.111)/.079)],1))
    guia=v[:,2]-raiz
    bigote=(abs(x)<.034)&(y>1.68)&(z>.155)
    dir=np.stack([np.where(bigote,np.sign(x)*.85,-x*3),np.full(len(x),-1.),np.full(len(x),-.27)],1)
    dir=unidad(.34*unidad(guia)+.66*unidad(dir))
    tang=unidad(dir-normal*np.sum(dir*normal,1,keepdims=True))
    eje=unidad(tang+.18*normal)
    largo=np.clip(np.linalg.norm(guia,axis=1),.0033,.0057)*np.where(bigote,.83,1)
    lado=unidad(np.cross(eje,normal))*(.000071 if mat=='barba_uip' else .000037)
    centro=raiz+normal*.00023
    puntas=centro+largo[:,None]*eje
    pon('POSITION',np.stack([centro-lado,centro+lado,puntas],1).reshape(-1,3))
    pon('NORMAL',np.repeat(-normal,3,axis=0))
    return True

def acabado(glb,nivel):
    """Usar los mismos atributos tras cualquier exportación completa de Genaro."""
    g=glb.j
    for m in g['meshes']:
        for p in m['primitives']:
            clave=(m['name'],p['extras']['nombre'],g['materials'][p['material']]['name'])
            def lee(k):
                a=g['accessors'][p['attributes'][k]]
                v=g['bufferViews'][a['bufferView']]
                return np.frombuffer(glb.b,'<f4',a['count']*3,v['byteOffset']).reshape(-1,3)
            def pon(k,x):
                v=lee(k)
                v[:]=x
                if k=='POSITION':
                    g['accessors'][p['attributes'][k]].update(min=v.min(0).tolist(),max=v.max(0).tolist())
            peina(clave,lee,pon,nivel)
