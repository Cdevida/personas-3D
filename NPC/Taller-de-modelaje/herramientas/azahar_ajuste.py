"""Acabado del patrón simulado antes de reducir los niveles de juego."""
from cuerpo import np,vecinos,alisa,paso,u
from uniforme import lazos

def manga(piezas,q):
    prenda=next(z for z in piezas if z['n']=='polo')
    v,w=prenda['v'],prenda['w']
    f=np.array(prenda['f'])
    e=vecinos(f,len(v))
    # Distancia sobre el patrón hasta el dobladillo. No saltar entre brazo y costado.
    borde=np.zeros(len(v),bool)
    for indices in lazos(v,f):
        if abs(v[indices,0].mean())>.11:borde[indices]=True
    dist=np.where(borde,0.,1.)
    a,b=e.T
    largo=np.linalg.norm(v[a]-v[b],axis=1)
    for _ in range(68):
        np.minimum.at(dist,a,dist[b]+largo)
        np.minimum.at(dist,b,dist[a]+largo)
    dist=alisa(dist[:,None],e,9,.53,borde)[:,0]
    zona=paso(.197,.073,dist)
    liso=alisa(v,e,23,.59,borde)
    v+=(liso-v)*zona[:,None]
    for j in (11,34):
        lado=np.sign(q[j,0])
        eje=u(q[j+1]-q[j])
        def ensancha(p,k):
            t=(p-q[j])@eje
            r=p-q[j]-t[:,None]*eje
            R=np.linalg.norm(r,axis=1)
            meta=.047 if abs(q[j,0])<.17 else .056
            aumento=.001+.72*np.maximum(meta-R,0)-.5*np.maximum(R-meta-.005,0)
            p+=u(r)*(k*paso(.045,.116,t)*aumento)[:,None]
        k=(v[:,0]*lado>0)*zona
        ensancha(v,k*paso(.107,.034,dist))
        for z in piezas:
            if z['n']=='ribete' and z['v'][:,0].mean()*lado>.11:
                ensancha(z['v'],1.)
                z['w'][:]=np.eye(54)[j]
                z['NV']=None
        # La boca sigue al húmero. El refuerzo de axila se reparte hacia la clavícula y el pecho.
        brazo=paso(.164,.035,dist)
        b0=alisa((.49*brazo+.51*w[:,j])[:,None],e,24,.61,borde)[:,0]
        b0=np.maximum(b0,paso(.095,.035,dist))
        pesos=np.zeros_like(w)
        pesos[:,j]=b0
        pesos[:,j-1]=(1-b0)*.39
        pesos[:,3]=(1-b0)*.61
        w+=(pesos-w)*k[:,None]
    prenda['NV']=None
    print('Manga, vértices del dobladillo',borde.sum())

def caida(piezas,q,delgada=False):
    """Redistribuir el largo del patrón de punto entre la cadera y el pecho."""
    h=q[0,2]
    for z in piezas:
        if z['n'] not in ('polo','ribete'):continue
        v=z['v']
        if v[:,2].min()>h+.2:continue
        x,y,alto=v.T
        k=paso(h+.275,h+.155,alto)
        if z['n']=='polo':
            # Conservar el orden vertical de la tela sin volver a doblarla en la cintura.
            borde=np.zeros(len(v),bool)
            for l in lazos(v,z['f']):
                if alto[l].mean()<h+.06:borde[l]=True
            alto[borde]=h+.018+.002*np.sin(21*x[borde]+13*y[borde])
            e=vecinos(z['f'],len(v))
            liso=alisa(alto[:,None],e,55,.67,borde)[:,0]
            alto+=k*(liso-alto)
            w=z['w']
            fuerza=np.interp(alto-h,[.018,.032,.046,.061,.084,.127],[.392,.271,.175,.101,.103,.08])
            fuerza+=.041*paso(.093,.131,abs(x))*paso(h+.067,h+.037,alto)
            for j in (6,29):
                mezcla=paso(.034,.099,np.sign(q[j,0])*x)*paso(-.053,-.103,y)*paso(h+.132,h+.082,alto)
                delta=(fuerza-w[:,j])*mezcla
                w[:,j]+=delta
                w[:,0]-=delta
            w[:]=np.maximum(w,0)
            w/=w.sum(1,keepdims=True)
        t=alto-h
        ancho=np.interp(t,[.014,.078,.164,.245],[.192,.178,.157,.15])
        delante=np.interp(t,[.014,.084,.173,.25],[.169,.166,.166,.171])
        espalda=np.interp(t,[.014,.084,.173,.25],[.115,.091,.054,.047])
        if delgada:
            ancho=np.interp(t,[.014,.078,.164,.245],[.178,.162,.137,.144])
            delante=np.interp(t,[.014,.084,.173,.25],[.139,.143,.152,.168])
            espalda=np.interp(t,[.014,.084,.173,.25],[.104,.088,.05,.047])
        centro=(espalda-delante)*.5
        fondo=(espalda+delante)*.5
        a=np.arctan2(x/ancho,(y-centro)/fondo)
        # Tres pliegues quebrados, con recorridos distintos en el delantero y la espalda.
        pliegue=np.zeros_like(x)
        for i,b in enumerate((.072,.106,.157)):
            d=t-b-.016*np.sin(2.4*a+2*i)-.009*np.cos(a*4+i)
            pliegue+=.0048*(np.exp(-(d/.012)**2)-.58*np.exp(-((d+.015)/.01)**2))*(.58+.42*np.cos(a*3.1+i))
        X=(ancho+pliegue)*np.sin(a)
        Y=centro+(fondo+pliegue)*np.cos(a)
        x+=k*(X-x)*.95
        y+=k*(Y-y)*.95
        if z['n']=='polo':
            p=alisa(v,vecinos(z['f'],len(v)),6,.46,alto<h+.022)
            v+=(p-v)*k[:,None]
        z['NV']=None

def mechones(piezas,oz):
    """Abrir las guías de sien en abanico y juntar las puntas dorsales por grupos."""
    for z in piezas:
        if z['n']!='pelo_ondas':continue
        n=len(z['v'])//2-len(z['f'])
        v=z['v'].reshape(n,-1,2,3)
        m=v.shape[1]
        centro=v.mean(2)
        borde=v-centro[:,:,None,:]
        frente=centro[:,-1,1]<0
        lado=np.sign(centro[:,-1,0])[:,None]
        # Cada raíz mantiene su sitio. Distintos planos y fases evitan dos tirabuzones simétricos.
        r=np.random.default_rng(952+m)
        t=np.linspace(0,1,m)[None,:]
        d=oz-centro[:,:,2]
        grupo=r.uniform(0,1,(n,1))
        fase=grupo*4+lado*.43
        k=paso(-.016,.087,d)*frente[:,None]
        destino=.091+grupo*.031+.007*np.sin(39*d+fase)
        centro[:,:,0]+=k*(lado*destino-centro[:,:,0])
        centro[:,:,1]+=k*(.025*grupo*paso(.198,.12,d)-.003+.006*paso(.131,.218,d)+.004*np.cos(31*d+fase))
        centro[:,:,2]+=k*paso(.108,.203,d)*(.018*grupo-.006)
        # Reunir puntas cercanas y mantener una sección legible hasta los últimos milímetros.
        atras=np.where(~frente)[0]
        orden=atras[np.argsort(centro[atras,-1,0])]
        for indices in np.array_split(orden,42):
            media=centro[indices].mean(0)
            centro[indices,:,0]+=(media[:,0]-centro[indices,:,0])*.78*paso(.71,.99,t)
            centro[indices,:,2]+=(media[:,2]-centro[indices,:,2])*.63*paso(.77,1,t)
        escala=1+.64*paso(.73,.97,t)-.89*paso(.96,1,t)
        escala=escala*(1+frente[:,None]*paso(.02,.09,d)*.38)
        v[:]=centro[:,:,None,:]+borde*escala[:,:,None,None]
        # Evitar la zona de alfa discontinua del extremo del atlas.
        z['uv'][:,1]=.095+.905*z['uv'][:,1]
        z['col']*=np.array([1.04,.967,.99])

def eslabones(piezas):
    # Cada eslabón tiene diez secciones con cuatro puntos de alambre.
    for z in piezas:
        if z['n']!='joyas' or len(z['v'])!=40:continue
        v=z['v'].reshape(10,4,3)
        eje=v.mean(1)
        centro=eje[:-1].mean(0)
        largo=u(eje[0]-centro)
        delta=eje-centro
        axial=(delta@largo)[:,None]*largo
        v[:]=centro+(.95*axial+.61*(delta-axial))[:,None]+.75*(v-eje[:,None])
        z['NV']=None
