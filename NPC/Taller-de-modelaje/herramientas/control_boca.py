"""Inspección del GLB. Profundidad en milímetros, +Z hacia el observador."""
import numpy as np

def frente(v,f,x,y):
    # Proyecta los triángulos sobre las muestras. Conserva la superficie más cercana.
    a,b,c=v[f].transpose(1,0,2)
    u=b-a
    w=c-a
    det=u[:,0]*w[:,1]-u[:,1]*w[:,0]
    minimo=np.minimum(np.minimum(a,b),c)
    maximo=np.maximum(np.maximum(a,b),c)
    salida=np.full(len(x),-np.inf)
    for i in np.flatnonzero(abs(det)>1e-6):
        k=np.nonzero((x>=minimo[i,0])&(x<=maximo[i,0])&(y>=minimo[i,1])&(y<=maximo[i,1]))[0]
        if not len(k):continue
        X,Y=x[k]-a[i,0],y[k]-a[i,1]
        l=(X*w[i,1]-Y*w[i,0])/det[i]
        m=(Y*u[i,0]-X*u[i,1])/det[i]
        dentro=(l>=-1e-5)&(m>=-1e-5)&(l+m<=1.00001)
        z=a[i,2]+u[i,2]*l+w[i,2]*m
        j=k[dentro]
        salida[j]=np.maximum(salida[j],z[dentro])
    return salida

def avisos(g,b,dat):
    m=g['meshes'][0]
    piezas={g['materials'][p['material']]['name']:p for p in m['primitives']}
    esmalte='esmalte_dental' if 'esmalte_dental' in piezas else 'esmalte'
    if not all(n in piezas for n in ('cabeza',esmalte,'dientes')):return []
    def matriz(n):
        p=piezas[n]
        return np.stack([dat(g,b,i) for i in [p['attributes']['POSITION']]+[p['targets'][i]['POSITION'] for i in (7,8,9,10,11)]])*1000
    cara,dientes,encia=map(matriz,('cabeza',esmalte,'dientes'))
    hitos=m.get('extras',{}).get('labios')
    if not hitos:
        # GLB anteriores al registro de hitos. Localizar el corte entre los dos labios.
        x,y,z=cara[0].T
        zona=(abs(x)<3)&(abs(y-dientes[0,:,1].mean())<12)&(z>dientes[0,:,2].max())
        if not zona.any():return ['no se localizan los labios']
        def busca(lado):
            mascara=zona&(cara[1,:,1]<-14 if lado else cara[1,:,1]>-6)
            return np.argmin(np.where(mascara,y*(-1 if lado else 1),np.inf))
        a,c=busca(False),busca(True)
        hitos=[a,c]+[np.argmin((x-l*29)**2+(y-y[a])**2+(z-z[a]+16)**2) for l in (-1,1)]
    a,c,i,j=hitos
    base=cara[0,j,0]-cara[0,i,0]
    inferior=(encia[1,:,1]<-12)&(encia[2,:,1]<-2)
    if not inferior.any():inferior=encia[1,:,1]<-12
    caras_dentales=dat(g,b,piezas[esmalte]['indices']).reshape(-1,3)
    paladar=matriz('paladar') if 'paladar' in piezas else None
    f=dat(g,b,piezas['cabeza']['indices']).reshape(-1,3)
    v=cara[0,f]
    f=f[(abs(v[:,:,0]).min(1)<36)&(abs(v[:,:,1]-cara[0,a,1]).min(1)<25)&(v[:,:,2].max(1)>cara[0,a,2]-40)]
    fallos={}
    for nombre,pesos in [('reposo',[0,0,0,0,0]),('sonrisa',[0,.60,0,0,0]),('risa',[.19,.81,0,0,0]),('risa abierta',[.50,1,0,0,0]),('hablar',[.26,0,.1,.25,.12]),('bostezar',[.95,0,0,0,0])]:
        def deforma(q):return np.einsum('i,ijk->jk',np.array([1,*pesos]),q)
        v,d,e=map(deforma,(cara,dientes,encia))
        ancho=v[j,0]-v[i,0]
        if ancho>min(1.24*base,74) or (pesos[1]>.75 and abs(v[i,1]-v[j,1])>3):
            fallos.setdefault('separación o desnivel de comisuras',nombre)
        # Excluir el fondo interior de la boca. Comprobar la superficie externa del
        # labio, incluida la zona de contacto al cerrar, no toda sombra del paladar.
        q=np.concatenate([d,e[inferior]])
        x,y,z=q.T
        piel=frente(v,f,x,y)
        t=np.clip(abs(x)/max(ancho*.5,1),0,1)
        superior=v[a,1]*(1-t*t)+v[[i,j],1].mean()*t*t
        bajo=v[c,1]*(1-t*t)+v[[i,j],1].mean()*t*t
        sobre=(y>superior+1)|(y<bajo-1)|(abs(x)>ancho*.5)
        sale=(z>piel+.25)&np.isfinite(piel)
        if np.any((sobre&sale)[:len(d)]):fallos.setdefault('esmalte atraviesa el labio',nombre)
        visibles=((z>piel+.25)&(y>bajo+.4)&(y<superior)&(abs(x)<ancho*.46))[len(d):]
        if visibles.any():
            # Descontar la parte ocultada por el propio esmalte o la pared bucal.
            X,Y,Z=e[inferior][visibles].T
            tapa=frente(d,caras_dentales,X,Y)
            if paladar is not None:
                pared=dat(g,b,piezas['paladar']['indices']).reshape(-1,3)
                tapa=np.maximum(tapa,frente(deforma(paladar),pared,X,Y))
            if np.any(Z>tapa+.2):fallos.setdefault('encía inferior visible',nombre)
    return [f'{motivo} al evaluar {pose}' for motivo,pose in fallos.items()]
