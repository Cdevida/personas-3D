"""Ajustes sobre el patrón preparado. El cuerpo y el peinado se conservan."""
from plaza_ropa import *
from exporta import normales_suaves

def ceja(P,E):
    z=next(z for z in P if z['n']=='cejas')
    v=z['v']
    x,y,h=v.T
    t=np.clip((abs(x)-.011)/.049,0,1)
    # La cola se afina y baja hacia la sien. Mantener el relieve de cada fibra.
    arco=.012+.007*np.sin(t*pi*.94)-.003*t**6
    piel=Sup(E['x'],fs)
    antes=piel.cerca(v)[0]
    h[:]=E['oz']+arco+(h-E['oz']-.0145)*(.53-.15*t)
    despues=piel.cerca(v)[0]
    y+=despues[:,1]-antes[:,1]-.0004
    TAB['ceja']=((.092,.043,.023),.88,0,None,None,1)

def cuentas(P,E,blusa):
    madera=[z for z in P if z['mat']=='madera']
    hilo,*bolas=madera
    piel=Sup(E['x'],fs)
    lino=Sup(blusa['v'],blusa['f'])
    a=np.arange(len(bolas))*2*pi/len(bolas)
    # Desde fuera hacia la clavícula. En la nuca el apoyo es casi horizontal.
    d=u(np.stack([np.sin(a),-np.cos(a),.78+.48*np.sin(a)**2],1))
    o=np.stack([.087*np.sin(a),-.035-.093*np.cos(a),1.386-.057*np.maximum(np.cos(a),0)**2],1)
    p=[]
    for b,r in zip(o,d):
        impactos=[s.rayo(b+.061*r,-r)[0] for s in (piel,lino)]
        c=max((i for i in impactos if i is not None),key=lambda i:i@r)
        p.append(c+.009*r)
    p=np.array(p)
    for j in range(12):
        p+=.22*(np.roll(p,1,0)+np.roll(p,-1,0)-2*p)-.0007*d
        for superficie in (piel,lino):
            h,n,_=superficie.cerca(p)
            delta=p-h
            lado=np.where((delta*d).sum(1)<0,-1.,1.)
            distancia=np.linalg.norm(delta,axis=1)*lado
            p+=u(delta)*lado[:,None]*np.maximum(0,.0078-distancia)[:,None]
    # Igualar los intervalos del hilo en longitud de arco.
    p=remuestrea(p,len(bolas))
    for z,b in zip(bolas,p):
        z['v']+=b-z['v'].mean(0)
    hilo['v'],hilo['f']=tubo(np.vstack((p,p[0])),.0017,6)
    hilo['NV']=normales_suaves(hilo)
    for s in (piel,lino):
        print('Distancia a superficie',np.round(np.linalg.norm(s.cerca(p)[0]-p,axis=1)*1000,1))

def dobladillos(P,z,q):
    # Corte a ras del puño con un solo pespunte. El canto vuelve hacia dentro.
    v=z['v']
    P[:]=[a for a in P if not(a['n']=='ribete' and abs(a['v'][:,0].mean())>.14)]
    inicio=len(piezas)
    for borde in lazos(v,z['f']):
        if abs(v[borde,0].mean())<.14:continue
        j=34 if v[borde,0].mean()>0 else 11
        eje=u(q[j+1]-q[j])
        centro=q[j]+eje*.196+[.018*np.sign(eje[0]),0,0]
        t=(v-centro)@eje
        radial=u(v-centro-t[:,None]*eje)
        k=paso(-.098,-.018,t)*paso(.43,.88,z['w'][:,j])
        k[borde]=1
        destino=centro+np.minimum(t,0)[:,None]*eje+radial*.075
        destino[borde]=centro+radial[borde]*.075
        v+=k[:,None]*(destino-v)
        borde_nuevo=alisa_lazo(v[borde],3)
        v[borde]=borde_nuevo
        c=alisa_lazo(remuestrea(borde_nuevo,72),2)
        r=u(c-centro)
        a=c-.016*eje+r*.0014
        vv,g=lamina(np.stack([a,c+r*.0012,c-r*.002],1),.0008,True)
        pieza('ribete',vv,g,'punto',j)
        cordon('ribete',np.vstack([a,a[0]]),.00076,'canalé',j)
        normal=u(c-c.mean(0))
        c-=normal*.00025
        cordon('ribete',np.vstack([c,c[0]]),.0015,'punto')
    nuevas=piezas[inicio:]
    del piezas[inicio:]
    hereda([(z,nuevas)])
    for a in nuevas:
        a['D']=None
        a['NV']=normales_suaves(a)
    P.extend(nuevas)

def lino(P,E,modo):
    ceja(P,E)
    if modo=='cuerpo':return
    TAB['punto']=((.87,.831,.769),1.,0,'fibra','pique_n',.17)
    TAB['canalé']=TAB['punto']
    z=next(z for z in P if z['n']=='polo')
    v=z['v']
    x,y,h=v.T
    peso=paso(1.283,1.173,h)*paso(.864,1.065,h)*paso(-.123,-.204,y)
    perfil=np.interp(h,[.88,1.06,1.145,1.18,1.23,1.283],[-.26,-.255,-.251,-.238,-.187,-.149])
    y+=peso*(perfil+.92*x*x+.0022*np.sin(106*x+6*h)-y)*.8
    # El paño puentea los entrantes de la sisa sin invadir el brazo.
    liso=alisa(v,vecinos(z['f'],len(v)),26,.54)
    v+=paso(.078,.158,abs(x))[:,None]*paso(1.32,1.21,h)[:,None]*paso(1.02,1.135,h)[:,None]*(liso-v)
    z['NV']=normales_suaves(z)
    dobladillos(P,z,E["q"])
    z["NV"]=normales_suaves(z)
    cuentas(P,E,z)
    # La blusa acompaña el muslo elevado para que la falda no emerja por el vientre.
    for parte in P:
        if parte['n']=='pantalon':
            x,y,h=parte['v'].T
            k=paso(.481,.716,h)*paso(.116,-.089,y)
            parte['w']+=.63*k[:,None]*(np.eye(54)[0]-parte['w'])
        if parte['n'] not in ('polo','ribete'):continue
        x,y,h=parte['v'].T
        w=parte['w']
        k=paso(.997,.712,h)*paso(.038,-.131,y)
        lado=paso(-.084,.084,x)
        w+=k[:,None]*(np.eye(54)[6]*(1-lado[:,None])+np.eye(54)[29]*lado[:,None]-w)*.39
