"""Boca HM08 en coordenadas de la cara acabada. Distancias en metros."""
import numpy as np

# Centro de ambos bermellones y extremos del mismo anillo de la boca.
HITOS=[474,523,3736,7185]

def gesto(piezas,x):
    centro=x[HITOS[:2]].mean(0)
    ancho=np.diff(x[HITOS[2:],0])[0]
    piel=next(z for z in piezas if z['n']=='piel')
    indices={v:i for i,v in enumerate(piel.get('idx',range(len(x))))}
    d=piel['D'][[indices[i] for i in HITOS]]
    # La expresión original abre la comisura de un lado más que la del otro.
    # Compensar el desnivel personal al sonreír, conservando el reposo.
    esquinas=x[HITOS[2:]]
    destino=np.tile(centro,(2,1))
    destino[:,0]+=[-.544*ancho,.544*ancho]
    destino[:,2]+=.0077
    destino[:,1]=(esquinas+d[2:,8])[:,1].mean()
    ajuste=destino-esquinas-d[2:,8]
    apertura=d[2:,7].copy()
    apertura[:,0]*=[-1,1]
    simetrica=apertura.mean(0)*np.array([[-1,1,1],[1,1,1]])
    for z in piezas:
        if z['n'] not in ('piel','barba','pestanas'):continue
        v=z['v']
        D=z['D']=z['D'].copy()
        X,Y,Z=(v-centro).T
        # Un solo pliegue suave. La barba acompaña la misma superficie.
        cerca=np.clip((.060-Y)/.033,0,1)
        for a,b,c in zip(esquinas,ajuste,simetrica-d[2:,7]):
            r=np.sum(((v-a)/[.017,.024,.016])**2,axis=1)
            D[:,8]+=np.exp(-r)[:,None]*b
            D[:,7]+=np.exp(-r)[:,None]*c
        mejilla=cerca*np.exp(-((abs(X)-.039)/.017)**2-((Z-.035)/.021)**2)
        D[:,8]+=mejilla[:,None]*[0,-.0012,.0030]
        labio=cerca*np.exp(-(X/.023)**4-(Z/.017)**2)
        D[:,8,2]+=labio*(np.clip(-D[:,7,2]/.022,0,1)*.0031-.00065)
        # Preservar el parpadeo y la mirada. No sumar dos cierres completos.
        ojo=np.clip((Z-.042)/.016,0,1)*cerca
        D[:,8]*=(1-.31*ojo[:,None])
        D[:,1]*=(1-.14*ojo[:,None])
    return centro,ancho

def superficie(base,nombre,v,col,abajo=False):
    m,n=v.shape[:2]
    f=[(j,j+1,j+1+n,j+n) for j in range((m-1)*n) if (j+1)%n]
    if abajo:f=[a[::-1] for a in f]
    v=v.reshape(-1,3)
    D=np.zeros((len(v),base['D'].shape[1],3))
    if abajo:
        D[:,7]=[0,.019,-.030]
        D[:,8]=[0,.0015,-.0048]
    return dict(base,n=nombre,mat=nombre,v=v,f=f,col=col.reshape(-1,3) if col is not None else None,
                D=D,uv=np.zeros((4*len(f),2)),w=np.repeat(base['w'][:1],len(v),axis=0),
                sub=False,NV=None,nor=None)

def arcada(base,centro,ancho,nivel,abajo):
    # La misma sección atraviesa cada contacto. Las estrías no cortan el borde.
    escala=np.clip(ancho/.057,.88,1.10)
    a=(.024 if abajo else .026)*escala
    b=.038*escala
    t=np.linspace(0,1.52,401)
    longitud=np.r_[0,np.cumsum(np.hypot(np.diff(a*np.sin(t)),np.diff(b*np.cos(t))))]
    cortes=np.cumsum([0,5.4,5.8,6.7,6.9,7,9] if abajo else [0,8.65,6.45,7.15,6.8,6.8,8.8])*escala*.001
    # Concentrar muestras en el contacto, no escalonar el borde incisal.
    if nivel=='LOD2':u=np.linspace(-6,6,19)
    else:
        paso=[0,.045,.12,.27,.5,.73,.88,.955] if nivel!='LOD1' else [0,.14,.5,.86]
        if nivel=='cine':paso=[0,.025,.06,.12,.22,.35,.5,.65,.78,.88,.94,.975]
        u=np.r_[np.concatenate([k+np.array(paso) for k in range(-6,6)]),6]
    ang=np.sign(u)*np.interp(np.interp(abs(u),np.arange(7),cortes),longitud,t)
    local=abs(u)-np.floor(abs(u))
    contacto=np.minimum(local,1-local)
    borde=np.exp(-(contacto/.052)**2)
    convexidad=np.sin(np.pi*local)**2
    s=1 if not abajo else -1
    x=a*np.sin(ang)
    y=b*(1-np.cos(ang))+.009+(.0027 if abajo else 0)
    # Centrales largos, laterales algo más cortos, canino suave y asimetría submilimétrica.
    variacion=np.interp(abs(u),np.arange(7),[-.23,.04,.32,.20,.43,.75,1.3])
    variacion+=.085*np.sin(u*2.7)+.043*np.sin(u*5.2)
    variacion+=.26*np.exp(-(contacto/.09)**2)-.18*convexidad
    if nivel=='LOD2':variacion*=.4
    h=s*((-.002 if not abajo else .006)+.001*(variacion+.94*(x/a)**2))
    # Interior, bisel incisal, frente convexo y raíz. Evitar caras de espaldas.
    perfil=[(.005,.007),(.002,.00065),(.001,0),(.00022,.00018),(0,.0007),(-.00026,.004),(.0001,.008),(.0011,.0116)]
    if nivel=='LOD1':perfil=[perfil[i] for i in (0,2,4,5,7)]
    if nivel=='LOD2':perfil=[perfil[i] for i in (0,2,5,7)]
    v=[];col=[]
    for fondo,alto in perfil:
        r=fondo+.00019*borde-.00024*convexidad+.000075*np.sin(u*3.1)
        if nivel=='LOD2':r=fondo
        v.append(np.stack([x-r*np.sin(ang),y+r*np.cos(ang),h+s*alto],1))
        surco=1-(.52 if nivel not in ('LOD1','LOD2') else .24 if nivel=='LOD1' else .04)*borde
        tono=surco*(1-.83*(x/a)**2)*np.interp(alto,[0,.002,.006,.0116],[.85,1,.96,.53])
        tono*=1+.025*np.cos(u*2.5)-.027*np.sin(u*4.8)
        if fondo>.0015:tono*=.58
        col.append(tono[:,None]*[.545,.517,.479]*(.42 if abajo else 1))
    esmalte=superficie(base,'esmalte',centro+np.array(v),np.array(col),abajo)
    encia=centro+np.array([np.stack([x*.95,y+.0025,h+s*alto],1) for alto in (.009,.014)])
    return esmalte,superficie(base,'dientes',encia,np.broadcast_to([.148,.045,.04],encia.shape),abajo)

def ajusta(piezas,x,nivel='LOD0'):
    centro,ancho=gesto(piezas,x)
    base=next(z for z in piezas if z['n'] in ('esmalte','dientes'))
    piezas[:]=[z for z in piezas if z['n'] not in ('esmalte','dientes','paladar')]
    for abajo in (False,True):piezas.extend(arcada(base,centro,ancho,nivel,abajo))
    for z in piezas:
        if z['n']=='lengua':
            z['D']=z['D'].copy()
            z['D'][:,7]=[0,.019,-.029]
            z['D'][:,8]=[0,.005,-.009]
    # Anillo interior HM08, de la línea media superior a la inferior y vuelta.
    # Prolongar el propio labio evita ver el escenario por detrás al bostezar.
    anillo=[537,7282,7283,7276,7277,11961,7278,7270,7269,7273,10398,7271,7272,
            10377,7274,7275,7281,7280,7279,540,534,535,536,530,529,3709,527,526,
            3730,528,524,525,533,5359,532,531,539,538,537]
    piel=next(z for z in piezas if z['n']=='piel')
    indices={v:i for i,v in enumerate(piel.get('idx',range(len(x))))}
    ix=[indices[i] for i in anillo]
    labio=x[anillo]
    fase=np.arange(len(ix))*np.pi/19
    profundidad=centro+np.stack([.45*ancho*np.sin(fase),.033+.004*np.sin(fase)**2,
                                  np.where(np.cos(fase)>0,.023,.014)*np.cos(fase)],1)
    # Dos bordes de mucosa se solapan por dentro en reposo. Al sonreír
    # recuperan el borde anatómico sin alterar los vértices de la cara.
    N=len(ix)
    sello=labio.copy()
    sello[:,1]+=.00065
    lado=np.sign(np.cos(fase))
    limite=centro[2]-.00145*lado+.0015*(labio[:,0]/.028)**2
    cierre=np.where(lado>0,np.minimum(limite-labio[:,2],0),np.maximum(limite-labio[:,2],0))
    sello[:,2]+=cierre
    fondo=superficie(base,'paladar',np.array([labio,sello,profundidad]),None)
    fondo['D'][:N]=piel['D'][ix]
    fondo['D'][N:2*N]=piel['D'][ix]
    fondo['D'][N:2*N,8,2]-=cierre
    fondo['D'][N:2*N,7,2]-=cierre*.78
    fondo['D'][2*N:,7]=((1-np.cos(fase))/2)[:,None]*[0,.018,-.028]
    fondo['f'] += [(2*N+i,2*N+i+1,3*N-2-i,3*N-1-i) for i in range(19)]
    fondo['uv']=np.zeros((4*len(fondo['f']),2))
    piezas.append(fondo)


def acabado(material):
    """Reflejo satinado sobre el marfil, con luz de rebote tenue."""
    p=material['pbrMetallicRoughness']
    if material['name'] in ('esmalte','esmalte_dental'):
        p['roughnessFactor']=.36
        material['emissiveFactor']=[.028,.024,.019]
    elif material['name']=='dientes':
        p.pop('baseColorTexture',None)
        p['roughnessFactor']=.84
