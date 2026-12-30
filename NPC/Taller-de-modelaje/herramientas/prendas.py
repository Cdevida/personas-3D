"""Prendas independientes y división exacta del canesú tras reducir la malla."""
from mats import *
from deporte import deportiva
def interior(P,E):
    x=E['x'];q=E['q']
    salida=[z for z in P if z['n'].startswith('pelo') or z['n'] in ('piel','ojos','pestanas','barba','cejas','dientes','esmalte','lengua','uña')]
    def añade(n,v,f,w,uv=None):
        salida.append(dict(n=n,v=v,f=f,w=w,mat=n if n!='brazos' else 'cuerpo',uv=uv,ref=None,hueso=None,D=None,NV=None,nor=None,col=None))
    tapada=deportiva(x,q,añade)
    for z in salida:
        if z['n']=='tirantes':
            v=z['v'];k=paso(q[11,2]-.14,q[11,2]-.055,v[:,2])
            for _ in range(3):
                d,h,n=Sup(x,fs).dist(v);v+=n*(k*np.clip(.006-d,0,.012))[:,None]
    cara=(UVc.reshape(-1,4,2)[:,:,0].min(1)>=CAJA[0])&(W[FC][:,:,[4,5]].sum((1,2))>.6)
    i,f=recorta(FC[~(tapada|cara)])
    añade('brazos',x[i],f,W[i],UVc.reshape(-1,4,2)[~(tapada|cara)].reshape(-1,2))
    return salida

def canesu(z,q):
    # Recorte lineal a la altura de la costura, manteniendo las UV por esquina.
    altura=q[11,2]-.109
    v=z['v']
    nivel=np.minimum(v[:,2]-altura,abs(q[11,0])+.004-abs(v[:,0])-.22*(v[:,2]-q[11,2]))
    return divide(z,nivel,'pino','pique')

def bandas(z,q):
    if z['n']=='polo':
        altura=q[11,2]-.229
        cortes=[(altura,'fluor'),(altura-.042,'reflectante')]
    elif z['n']=='pantalon':
        cortes=[(.354,'sarga'),(.307,'reflectante'),(.26,'sarga'),(.213,'reflectante')]
    else:return [z]
    salida=[]
    for h,material in cortes:
        arriba,z=divide(z,z['v'][:,2]-h,material,z['mat'])
        salida.append(arriba)
    return salida+[z]

def divide(z,nivel,positivo,negativo):
    v=z['v']
    piezas=[]
    for signo,mat in [(1,positivo),(-1,negativo)]:
        caras=[];tex=[];j=0;interp={};pesos=[]
        for a in z['f']:
            uv=z['uv'][j:j+len(a)];j+=len(a);f=[];T=[]
            for l,y in enumerate(a):
                x=a[l-1]
                if (nivel[x]>=0)!=(nivel[y]>=0):
                    t=nivel[x]/(nivel[x]-nivel[y])
                    clave=min(x,y),max(x,y)
                    if clave not in interp:interp[clave]=len(v)+len(pesos);pesos.append((x,y,t))
                    f.append(interp[clave]);T.append(uv[l-1]*(1-t)+uv[l]*t)
                if (nivel[y]>=0)==(signo>0):f.append(y);T.append(uv[l])
            if len(f)>2:caras.append(f);tex.extend(T)
        i,j=np.unique(np.concatenate(caras),return_inverse=True)
        nuevo=dict(z,mat=mat,uv=np.array(tex),f=np.split(j.ravel(),np.cumsum(list(map(len,caras)))[:-1]))
        for k in ('v','w','D','NV'):
            if z.get(k) is not None:
                a=z[k];nuevo[k]=np.concatenate([a,np.array([a[x]*(1-t)+a[y]*t for x,y,t in pesos])])[i]
        piezas.append(nuevo)
    return piezas

def uñas(P,E):
    import dorso
    p=E['p']
    dorso.unas(E['x'],E['q'],p,articulaciones(E['v'])[1],E['Q'])
    dedos=[14+s+3*k+2 for s in (0,23) for k in range(5)]
    for o in bpy.data.objects:
        if not o.name.startswith('uña'):continue
        v=np.array([a.co[:] for a in o.data.vertices])
        i=min(dedos,key=lambda k:np.linalg.norm(E['q'][k]-v.mean(0)))
        P.append(dict(n='uña',v=v,f=[tuple(a.vertices) for a in o.data.polygons],mat='uña',w=np.eye(54)[[i]*len(v)],ref=None,hueso=i,nor=None,col=None,uv=None))

def mechon(z,nivel):
    # Reducir guías completas y muestras longitudinales, nunca cortar las puntas.
    if nivel=='cine':return z
    escalon=int(nivel[-1]);f=np.asarray(z['f'])
    if f.shape[1]==4 and (z['mat'] in ('mechon','mechon_f') or z['n']=='pelo_hebras'):
        cantidad=len(z['v'])//2-len(f)
        m=len(z['v'])//2//cantidad
        fuerte=z['n'] in ('pelo_base','pelo_moño','pelo_degradado','pelo_patillas')
        proporcion=([.82,.38,.21] if fuerte else [.44,.16,.052])[escalon]
        if z['n']=='pelo_hebras':proporcion=[.26,.07,.015][escalon]
        if z['n']=='pelo_hebras' and m==21:proporcion=[.86,.5,.13][escalon]
        if z['n']=='pelo_moño':proporcion=[1,.72,.36][escalon]
        n=max(1,int(cantidad*proporcion))
        k=min(m,([16,8,4] if z["n"]=="pelo_moño" else [7,4,3])[escalon])
        if escalon==2 and not fuerte:k=2
        if getattr(ficha,'militar',False) and z['n'] in ('pelo_recogido','pelo_partido','pelo_onda','pelo_frontal','pelo_sien','pelo_nuca'):
            largo=z['n'] in ('pelo_recogido','pelo_partido')
            n=max(1,int(cantidad*([.58,.33,.18] if largo else [.46,.21,.067])[escalon]))
            k=min(m,([8,7,6] if largo else [7,5,4])[escalon])
        if getattr(ficha,'oficio','')=='GEO' and z['n']=='pelo_hebras' and m==6:n=max(1,int(cantidad*[.90,.35,.08][escalon]))
        if getattr(ficha,'militar',False) and not ficha.barba and z['n']=='pelo_hebras' and m==7 and cantidad==388:n=[350,160,20][escalon]
        if getattr(ficha,'suap',False):
            n=max(1,int(cantidad*([.61,.27,.11] if z['n']!='pelo_hebras' else [.28,.09,.024])[escalon]))
            k=min(m,[11,6,4][escalon])
            if z["n"]=="pelo_bucle frontal":
                k=min(m,[22,11,10][escalon])
                if escalon==2:n=max(1,int(cantidad*.31))
            if z["n"]=="pelo_ondas interiores" and escalon==2:n=max(1,int(cantidad*.19))
            if z["n"]=="pelo_rizo":k=min(m,[16,7,4][escalon])
            if z["n"]=="pelo_recogido":n=max(1,int(cantidad*[.89,.44,.2][escalon]))
            if z["n"]=="pelo_hebras" and m==6:n=max(1,int(cantidad*[1,.4,.1][escalon]))
        if getattr(ficha,'oficio','')=='GEO' and ficha.barba and escalon==0:
            # En pelo corto interesa cubrir la coronilla con más raíces.
            k=min(m,4)
            n=max(1,int(cantidad*(.46 if z['n']=='pelo_hebras' else .94)))
        if getattr(ficha,'corte_ab',None)=='canas' and z['n']=='pelo_base' and escalon==0:
            # Conservar la capa interior completa al exportar. Los saltos dejan la coronilla descubierta.
            return z
        if getattr(ficha,'corte_fila',None)=='rizos':
            from matiz_fila import muestras_rizo
            n,k=muestras_rizo(n,m,cantidad,escalon,z['n'])
        i=np.linspace(0,cantidad-1,n).round().astype(int)
        j=np.linspace(0,m-1,k).round().astype(int)
        ix=np.arange(len(z['v'])).reshape(cantidad,m,2)[i][:,j]
        v=z['v'][ix];c=v.mean(2,keepdims=True)
        v=c+(v-c)*min(1.6 if z["n"]=="pelo_hebras" else 2.3,(cantidad/n)**.68)
        if getattr(ficha,'oficio','')=='GEO' and ficha.barba and escalon==0 and z['n']!='pelo_hebras':
            v=c+(v-c)*1.32
        if getattr(ficha,'militar',False) and escalon==2 and z['n'] in ('pelo_recogido','pelo_partido','pelo_onda','pelo_nuca'):
            v=c+(v-c)*1.44
        a=2*(np.arange(n)[:,None]*k+np.arange(k-1))
        caras=np.stack([a,a+1,a+3,a+2],2).reshape(-1,4)
        ix=ix.ravel()
        z=dict(z,v=v.reshape(-1,3),f=caras)
        for campo in ('uv','nor'):
            if z[campo] is None:continue
            u0=np.empty((cantidad*m*2,z[campo].shape[1]));u0[f.ravel()]=z[campo];z[campo]=u0[ix][caras.ravel()]
    else:
        paso_=([4,18,95] if z['n']=='barba' else [4,16,70])[escalon]
        sel=np.arange(0,len(f),paso_)
        ix,caras=recorta(f[sel]);z=dict(z,v=z['v'][ix],f=caras,nor=None,uv=None)
    for campo in ('col','w','D','NV'):
        if z.get(campo) is not None:z[campo]=z[campo][ix]
    return z

def delantero(piezas,q):
    """El punto descansa en la parte alta del tórax y cuelga hasta el cinturón."""
    if ficha.busto:return
    alto=q[11,2]
    base=q[0,2]+.082
    profundidad=getattr(ficha,'torax',(ficha.altura*85,))[0]*.001
    lateral=abs(q[11,0])
    for p in piezas:
        if p['n'] not in ('polo','rotulo_pecho','rotulo_espalda','placa','tapeta','pespunte_tapeta','union','boton'):continue
        v=p['v'].copy()
        x,y,h=v.T
        a=abs(x)
        t=(alto-h)/(alto-base)
        k=paso(.015,.25,t)*paso(1,.90,t)*paso(-.065,-.127,y)*paso(lateral*.94,lateral*.52,a)
        # Una sección ancha sin cúpulas separadas. Integrar el bordado con el tejido.
        r=a/lateral
        fondo=-profundidad-np.interp(t,[0,.24,.31,.6,.94,1],[.002,.013,.013,.010,.008,.004])
        fondo+=.023*r**2+.047*r**4
        if p['n']!='polo':fondo-=.004 if p['n']!='boton' else .008
        y+=k*(fondo-y)*.94
        if hasattr(ficha,'ajuste_costado'):
            # Ajustar la holgura de la sisa hacia abajo, dejando libre la manga.
            peso=paso(.17,.48,t)*paso(1.05,.86,t)*paso(.08,.18,a)*paso(.25,.205,a)
            libre=paso(.55,.14,p['w'][:,11]+p['w'][:,34])
            x-=np.sign(x)*ficha.ajuste_costado*peso*libre
            if p['n']=='polo':
                # Quitar pequeñas pinzas del patrón cerca de la sisa sin suavizar la costura.
                zona=paso(.10,.145,a)*paso(.205,.165,a)*paso(.02,.16,t)*paso(.46,.31,t)*paso(-.065,-.1,y)
                y+=zona*(alisa(v,vecinos(p['f'],len(v)),6,.6)[:,1]-y)
            y+=.010*paso(.05,.23,t)*paso(.83,.56,t)*paso(.015,.078,y)
        p['v']=v
        p['NV']=None

def remate(P,E):
    """Acerca al cilindro del brazo el puño deformado por el roce con la axila."""
    # En la postura abierta el pliegue interior y el costado se separan en X.
    # Medir por radio del brazo arrastraba también el lado opuesto de la axila.
    polo=next(z for z in P if z['n']=='polo')
    abierta=np.load(SAL+'polo.npz')['a']
    for b in (11,34):
        x,y,h=(abierta-E['p'][b]).T
        x=x*np.sign(E['p'][b,0])
        w=polo['w']
        k=paso(-.095,-.046,x)*paso(-.215,-.146,h)*paso(.009,-.058,h)
        resto=w.copy();resto[:,b]=0
        total=resto.sum(1)
        resto[total<.001,3]=1
        resto/=np.maximum(resto.sum(1,keepdims=True),1e-8)
        f=paso(-.034,.046,x)
        polo['w']=w*(1-k[:,None])+k[:,None]*(resto*(1-f[:,None])+np.eye(54)[b]*f[:,None])
    for banda in [z for z in P if z['n']=='puno']:
        b=11 if banda['v'][:,0].mean()<0 else 34
        a,fin=E['q'][b:b+2];eje=u(fin-a)
        aro=banda['v'][:432].reshape(72,6,3)[:,0]
        altura=(aro-a)@eje
        centro=aro.mean(0)
        radio=aro-centro-((aro-centro)@eje)[:,None]*eje
        r=np.linalg.norm(radio,axis=1)
        # Centrar el borde en su propio lazo evita arrastrar el costado.
        destino=centro+u(radio)*(np.median(r)*.89+r*.14)[:,None]+.17*(altura-altura.mean())[:,None]*eje
        for z in P:
            if z['n'] not in ('polo','puno','pespunte_puno','sisa','escudo_manga','union'):continue
            v=z['v'].copy();h=(v-centro)@eje
            plano=v-centro-h[:,None]*eje
            t=np.linalg.norm(plano,axis=1)
            brazo=z['w'][:,b]
            k=paso(.101,.071,t)*paso(-.098,-.031,h)*paso(.63,.98,brazo)
            if z['n'] in ('puno','pespunte_puno'):k=paso(.128,.096,t)
            i=np.where(k>0)[0]
            if not len(i):continue
            afinidad=np.exp(180*(u(plano[i])@u(radio).T-1))
            delta=afinidad@(destino-aro)/np.maximum(afinidad.sum(1,keepdims=True),1e-8)
            v[i]+=k[i,None]*delta
            if z['n']=='puno':
                # Solapar los extremos de la manga y doblar el borde hacia el brazo.
                fila=np.tile(np.arange(len(v)//2)%6,2)
                v+=(fila==5)[:,None]*(-eje)*.006
                v-=(fila==0)[:,None]*u(plano)*.003
                v[len(v)//2:]-=(fila[len(v)//2:]==0)[:,None]*u(plano[len(v)//2:])*.010
            z['v']=v;z['NV']=None
            peso=k[:,None]**2
            z['w']=z['w']*(1-peso)+np.eye(54)[b]*peso
        piel=next(z for z in P if z['n']=='brazos')
        v=piel['v'].copy();h=(v-a)@eje
        radial=v-a-h[:,None]*eje
        limite=np.median(altura)
        peso=paso(limite+.046,limite-.004,h)*paso(.68,.92,piel['w'][:,b])
        v-=radial*(peso*.095)[:,None]
        piel['v']=v;piel['NV']=normales(v,piel['f'])
        piel['w']=piel['w']*(1-peso[:,None])+peso[:,None]*np.eye(54)[b]
    for z in P:
        if z['n']!='polo':continue
        x,y,h=z['v'].T
        a=abs(x);t=h-E['q'][0,2]-.083
        # Dos pequeñas ondulaciones oblicuas mueren en la cintura.
        f=paso(.01,.06,t)*paso(.23,.075,t)*paso(.08,.14,abs(y))*paso(.19,.13,a)
        z['v'][:,1]+=np.sign(y)*f*(.0038*np.sin(107*t+36*x)+.0027*np.sin(73*t-39*a+8*x))
    # El pespunte auxiliar de la sisa cruza el hueco al levantar el brazo.
    # Mantener la unión real de tejidos y asentar su hilo en los pesos del pecho.
    P[:]=[z for z in P if z['n']!='sisa']
    for z in P:
        if z['n']=='union':
            z['w']=np.eye(54)[np.full(len(z['v']),3)]

def entalla(P,E):
    """La clavícula mantiene la altura. La manga cae desde el acromion."""
    for z in P:
        if z['n'] not in ('polo','puno','pespunte_puno','escudo_manga','brazos','union','placa','rotulo_pecho','rotulo_espalda'):continue
        v=z['v'].copy()
        x,y,h=v.T
        a=abs(x);d=E['q'][11,2]-h
        k=paso(.286,.186,d)
        if z['n']=='brazos':
            x-=np.sign(x)*(.008 if ficha.sexo=='H' else .004)*paso(.435,.175,d)
            z['v']=v
            continue
        if ficha.sexo=="H":
            x-=np.sign(x)*k*(.024*paso(.191,.298,a)+.006*paso(.128,.265,a))
            h-=paso(.092,.23,a)*paso(.083,-.005,d)*(.006 if getattr(ficha,"suap",False) else .026)
            y-=(y-E['q'][11,1])*.092*paso(.17,.245,a)*k
        else:
            x-=np.sign(x)*.013*paso(.195,.266,a)*k
        z['v']=v
        if z['n']=='polo':z['NV']=None

def accesorios(P,E):
    """Sitúa el conjunto rígido en la tangente del cinto. El ancla gira con la funda."""
    cinto=next(z['v'] for z in P if z['n']=='cinturon')
    h=cinto[:,2].mean()
    centro=np.array([0,(cinto[:,1].min()+cinto[:,1].max())/2,h])
    def apoyo(g):
        v=cinto-centro
        a=np.arctan2(v[:,0],-v[:,1])
        return centro+v[np.argsort(abs(a-g))[:14]].mean(0)
    giro=.795
    c,s=np.cos(giro),np.sin(giro)
    a,b=np.cos(.38),np.sin(.38)
    R=np.array([[c,-s,0],[s,c,0],[0,0,1.]])@np.array([[1.,0,0],[0,a,-b],[0,b,a]])
    base=apoyo(-.86)
    antes=E['sitio_funda']
    despues=base+R@[-.035,.030,-.022]
    E['sitio_funda']=despues
    E['giro_funda']=R
    origen=E['sitio_porra']
    final=apoyo(1.02)+[.021,-.015,-.004]
    E['sitio_porra']=final
    for z in P:
        n=z['n'];v=z['v'].copy()
        if n in ('pistola','funda'):
            v=(v-antes)@R.T+despues
        elif n=='funda_paso':
            v=(v-v.mean(0))*[2.4,.74,.72]
            v=v@np.array([[c,s,0],[-s,c,0],[0,0,1]])+base+[-.01,-.01,-.004]
        elif n.startswith('porra'):
            v+=final-origen
            if n=='porra':
                # Acabados redondeados y estrías de goma en el tramo visible.
                perfil=[(-167,8),(-165,13),(-161,15),(-145,15),(-143,14),(-141,15),(-32,15),(28,15)]
                for altura in range(31,83,7):
                    perfil.extend([(altura,14.7),(altura+3,16.3)])
                perfil.extend([(86,16),(90,13),(92,9),(93,4)])
                h,r=np.asarray(perfil).T*.001
                v,f=tubo(final+np.stack([0*h,0*h,h],1),r,18)
                z.update(f=f,w=np.repeat(z['w'][:1],len(v),0),uv=caja_uv(v,f,.03),NV=None,nor=None)
            if n=='porra_funda':v[:,2]=final[2]+(v[:,2]-final[2])*.81
            if n=='porra_paso':v[:,1]-=.003
        elif n=='hebilla':
            v[:,0]*=1.33
            v[:,1]-=.004
            z['mat']='hebilla_servicio' if np.ptp(v[:,0])>.05 else 'plastico'
            if np.ptp(v[:,0])<.015:v[:,2]=h+(v[:,2]-h)*1.24
        else:continue
        z['v']=v

def calzado(P,E):
    """La caña entra en la pernera. El bajo sube sobre las lazadas y cae detrás."""
    for z in P:
        n=z['n']
        if not (n.startswith('bota_') or n in ('bajo','pantalon','lateral')):continue
        v=z['v'].copy()
        tob=E['q'][np.where(v[:,0]<0,8,31)]
        xy=v[:,:2]-tob[:,:2];h=v[:,2].copy()
        if n.startswith('bota_'):
            if n=='bota_cordón':
                a=v.reshape(-1,6,3)
                a[:]=a.mean(1,keepdims=True)+(a-a.mean(1,keepdims=True))*1.36
                v[:,1]-=.0032
                xy=v[:,:2]-tob[:,:2]
            k=paso(.123,.193,h)
            xy[:,0]*=1.10-.31*k
            xy[:,1]*=1-.26*k
            v[:,2]+=np.minimum(h/.034,1)*.005*paso(.18,.06,h)
        else:
            f=paso(.285,.157,h)
            radio=np.linalg.norm(xy,axis=1)
            frente=paso(.0,-.055,xy[:,1])
            objetivo=.064+.009*frente+.002*np.sin(78*h+xy[:,0]*45)
            xy*=((1-f*.78)+f*.78*objetivo/np.maximum(.001,radio))[:,None]
            v[:,2]+=f*(.004+.024*frente+.47*(.125-h))
        v[:,:2]=xy+tob[:,:2]
        z['v']=v;z['NV']=None


def estabiliza_manga(z,q):
    # Detectar saltos locales contra la media del anillo topológico, sin mezclar
    # la axila con el costado aunque en reposo queden a menos de un milímetro.
    v=z['v']
    zona=(v[:,2]>q[11,2]-.242)&(abs(v[:,0])>.088)
    a=np.concatenate(z['f'])
    b=np.concatenate([np.roll(f,1) for f in z['f']])
    i,j=np.r_[a,b],np.r_[b,a]
    m=zona[i]
    i,j=i[m],j[m]
    cuenta=np.bincount(i,minlength=len(v))
    w=z['w'].copy()
    for it in range(4):
        media=np.zeros_like(w)
        np.add.at(media,i,w[j])
        media/=np.maximum(cuenta,1)[:,None]
        salto=abs(w-media).max(1)
        if it==0:print('Atípicos de manga',int(((cuenta>0)&(salto>.16)).sum()))
        k=paso(.035,.16,salto)*(cuenta>0)
        w+=(media-w)*k[:,None]*.88
    w[w<.002]=0
    z['w']=w/np.maximum(w.sum(1,keepdims=True),1e-10)
    return z

def bajo_polo(P,E):
    """Retirar el extremo del trapecio que queda bajo la costura, también en torsión."""
    for z in P:
        if z['n'] in ('piel','boca') and z['mat'] in ('cuerpo','cabeza'):
            v=z['v'].copy()
            k=paso(.044,.075,abs(v[:,0]))*paso(.11,.056,v[:,2]-E['q'][11,2])
            v[:,2]-=.034*k
            v[:,1]-=(v[:,1]+.03)*.17*k
            z['v']=v
        if z['n']=='polo' and getattr(ficha,'ajuste_puno',0):
            for banda in (p for p in P if p['n']=='puno'):
                centro=banda['v'].mean(0)
                b=11 if centro[0]<0 else 34
                eje=u(E['q'][b+1]-E['q'][b])
                d=z['v']-centro
                h=d@eje
                radial=d-h[:,None]*eje
                k=paso(-.065,-.011,h)*paso(.093,.071,np.linalg.norm(radial,axis=1))*paso(.38,.76,z['w'][:,b])
                # Suavizar el pliegue interior y meter el extremo bajo el elástico.
                limite=.050-ficha.ajuste_puno
                exceso=np.maximum(0,np.linalg.norm(radial,axis=1)-limite)
                z['v']-=u(radial)*(k*exceso)[:,None]
                vecinos_polo=vecinos(z['f'],len(z['v']))
                z['v']+=k[:,None]*(alisa(z['v'],vecinos_polo,5,.55)-z['v'])
                z['w']+=k[:,None]*(np.eye(54)[b]-z['w'])
        if z['n']=='tapeta':z['mat']='fluor'
        if z['n']=='puno':
            v=z['v'].copy()
            b=11 if v[:,0].mean()<0 else 34
            eje=u(E['q'][b+1]-E['q'][b])
            d=v-v.mean(0)
            v+=.044*(d-(d@eje)[:,None]*eje)
            z['v']=v
        if z['n']=='cuello':
            v=z['v'].copy()
            k=paso(.02,.057,abs(v[:,0]))*paso(-.065,-.1,v[:,1])
            v[:,2]-=.011*k
            z['v']=v

def afina_recogido(P,oz):
    """Estrechar en la raíz y variar la caída de las puntas sin desplazar la goma."""
    if getattr(ficha,'sien_derecha',False):
        gomas=[z for z in P if z['n']=='pelo_goma']
        P[:]=[z for z in P if z is not gomas[-1]]
        goma=gomas[0]
        v=goma['v'].copy()
        v[:,0]*=.81
        v[:,2]=oz-.041+.81*(v[:,2]-oz+.041)
        v[:,1]=.030+(v[:,1]-.027)*1.36
        goma['v']=v
        # Apoyar las patillas sobre el temporal y escalonar la longitud junto al trago.
        patilla=next(z for z in P if z['n']=='pelo_patillas')
        pares=patilla['v'].copy().reshape(-1,4,2,3)
        x,y,h=pares[:,0].mean(1).T
        t=np.linspace(0,1,4)[None,:,None]
        k=((x<0)*paso(-.096,-.085,y)*paso(-.047,-.060,y))[:,None,None]
        r=np.random.default_rng(42)
        pares[:,:,:,2]-=k*t*r.uniform(.003,.012,(len(x),1,1))
        pares[:,:,:,1]+=k*t*r.uniform(-.002,.007,(len(x),1,1))
        pares[:,:,:,0]-=.0012*k*t
        patilla['v']=pares.reshape(-1,3)
    for z in P:
        if not z['n'].startswith('pelo_'):continue
        v=z['v'].copy()
        if z['n'] in ('pelo_recogido','pelo_nacimiento','pelo_flequillo','pelo_patillas','pelo_partido'):
            n=len(v)//2-len(z['f'])
            par=v.reshape(n,-1,2,3)
            eje=par.mean(2,keepdims=True)
            t=np.linspace(0,1,par.shape[1])
            k=.08+.92*paso(0,.29,t)
            if z['n']=='pelo_flequillo':
                k*=.82
                eje[:,:,:,2]+=np.sin(np.arange(n)*7.3)[:,None,None]*np.sin(t*np.pi)[None,:,None]*.002
            par[:]=eje+(par-par.mean(2,keepdims=True))*k[None,:,None,None]
            if z.get('col') is not None:
                z['col']=z['col'].copy()
                z['col'].reshape(n,-1,2,3)[:]*=(.78+.48*(1-k))[None,:,None,None]
        if z['n'] in ('pelo_coleta','pelo_hebras'):
            x,y,h=v.T
            k=paso(.035,.06,y)*paso(.035,.019,abs(x))*paso(.039,.08,oz-h)
            y-=.016*k
            h-=.011*k
        z['v']=v

def repara_pliegue(z,q):
    """Deshacer pliegues vueltos por la simulación sin alisar el resto del pecho."""
    v=z['v'].copy()
    f=np.asarray(z['f'])
    centro=v[f].mean(1)
    zona=(centro[:,2]>q[11,2]-.235)&(centro[:,2]<q[11,2]-.061)&(centro[:,1]<-.069)
    # Comparar con el entorno de cada cara, no con la normal del propio pliegue.
    referencia=alisa(z['NV'],vecinos(f,len(v)),12,.55)[f].mean(1)
    def vueltas():
        a,b,c,d=v[f].transpose(1,0,2)
        return zona & (np.minimum((np.cross(b-a,c-a)*referencia).sum(1),(np.cross(c-a,d-a)*referencia).sum(1))<=0)
    mal=vueltas()
    if not mal.any():return
    peso=np.zeros(len(v))
    peso[np.unique(f[mal])]=1
    e=vecinos(f,len(v))
    for _ in range(7):
        np.maximum.at(peso,e[:,0],peso[e[:,1]]*.86)
        np.maximum.at(peso,e[:,1],peso[e[:,0]]*.86)
    peso=paso(.11,.48,peso)
    for vuelta in range(6):
        v+=(alisa(v,e,6,.68)-v)*peso[:,None]
        if vuelta>=3 and not vueltas().any():break
    print('Caras vueltas en el pecho',mal.sum(),'→',vueltas().sum())
    z['v']=v
    z['NV']=normales(v,f)
