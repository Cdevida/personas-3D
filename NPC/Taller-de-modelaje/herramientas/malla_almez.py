"""Revisión sobre preparado.pkl. Salida intermedia sin instalar en el visor."""
import sys,os,pickle
sys.path.insert(0,os.path.dirname(__file__))
from azahar_juego import *
from cuerpo import vecinos,alisa

def cara(P,oz,ella):
    for z in P:
        n=z['n']
        if n not in ('piel','ojos','pestanas','cejas'):continue
        v=z['v']
        x,y,h=v.copy().T
        a=abs(x)
        t=h-oz
        frente=paso(-.085,-.12,y)
        if n=='cejas':
            if not ella:
                # Reconstruir el borde con la dispersión de cada pelo.
                r=np.random.default_rng(413)
                v[:,2]+=np.repeat(r.normal(0,.00115,len(v)//8),8)
                v[:,2]-=.001*paso(.026,.046,a)
                v[:,1]-=.00055
            continue
        ojo=frente*paso(.004,.017,a)*paso(.064,.046,a)*paso(.024,.009,abs(t))
        if n=='ojos':ojo=np.ones_like(t)
        v[:,0]+=np.sign(x)*ojo*((a-(.033 if ella else .030))*(.074 if ella else .119)+(.0016 if ella else .0007))
        v[:,2]+=ojo*t*(.095 if ella else .147)
        if n=='piel':
            e=vecinos(z['f'],len(v))
            liso=alisa(v,e,5,.56)
            entre=paso(.023,.011,a)*paso(.007,.018,t)*paso(.056,.035,t)*frente
            v[:,1]+=entre*(liso[:,1]-v[:,1])*.68
            if not ella:
                mejilla=np.exp(-((a-.043)/.023)**2-((t+.052)/.032)**2)*paso(-.079,-.108,y)
                v[:,0]+=.0019*np.sign(x)*mejilla
                v[:,1]-=.0038*mejilla
                pliegue=paso(.016,.029,a)*paso(.052,.031,a)*paso(-.030,-.058,t)*paso(-.099,-.078,t)*frente
                v[:,1]+=(liso[:,1]-y-.0022)*pliegue*.82
                extra=alisa(v,e,10,.5)
                v[:,1]+=(extra[:,1]-v[:,1])*pliegue*.76
                # Curvatura continua desde la comisura al carrillo.
                objetivo=-.164+.024*(a/.050)**2+.005*((t+.066)/.029)**2
                visible=paso(.004,-.001,y-objetivo)
                v[:,1]+=(objetivo-v[:,1])*pliegue*.76*visible
                labio=paso(.031,.017,a)*paso(.019,.009,abs(t+.071))*paso(-.112,-.141,y)
                v[:,2]+=(t+.071)*labio*.17
                v[:,1]-=.0011*labio
        z['NV']=None

def ropa(P,q):
    # El delantero desciende hasta el centro de la cadera y conserva el contorno del bajo.
    for z in P:
        n=z['n']
        if n in ('polo','ribete'):
            v=z['v']
            x,y,h=v.T
            t=h-q[0,2]
            k=paso(.216,.015,t)
            x*=1-.119*k
            y+=.016*k*paso(-.062,-.14,y)
            h-=.087*k
            z['NV']=None
        if n=='joyas' and len(z['v'])==40:
            v=z['v'].reshape(10,4,3)
            eje=v.mean(1)
            c=eje[:-1].mean(0)
            largo=u(eje[0]-c)
            delta=eje-c
            axial=(delta@largo)[:,None]*largo
            v[:]=c+(.94*axial+1.25*(delta-axial))[:,None]+.70*(v-eje[:,None])
            z['NV']=None

def une(P):
    from exporta import piel_junta
    if not any(z['n']=='boca' for z in P):return piel_junta(P)
    a,b=[next(z for z in P if z['n']==n) for n in ('piel','boca')]
    _,i,j=np.intersect1d(a['idx'],b['idx'],return_indices=True)
    for k in ('v','w','D'):
        b[k][j]=a[k][i]
    piel_junta(P)
    if ficha.peinado=='platino':
        x,y,h=a['v'].T
        z=h-mirada
        peso=paso(.014,.025,abs(x))*paso(.052,.037,abs(x))*paso(-.033,-.055,z)*paso(-.092,-.074,z)*paso(-.10,-.14,y)
        n=a['NV']
        n[:]=u(n+(alisa(n,vecinos(a['f'],len(n)),9,.52)-n)*peso[:,None]*.87)
    return P

def colgar(P,q):
    from uniforme import lazos
    from civil_ropa import mapa
    z=next(z for z in P if z['n']=='polo')
    v=z['v']
    borde=min(lazos(v,z['f']),key=lambda i:v[i,2].mean())
    # Coordenadas armónicas de la parte inferior para deshacer pinzas invertidas de la simulación.
    h=q[0,2]
    base=v.copy()
    fijo=base[:,2]>h+.186
    fijo[borde]=True
    a,b=vecinos(z['f'],len(v)).T
    i,j=np.r_[a,b],np.r_[b,a]
    k=~fijo[i]
    i,j=i[k],j[k]
    grados=np.bincount(i,minlength=len(v))
    libre=grados>0
    for eje in range(3):
        t=base[:,eje].copy()
        for _ in range(450):
            t[libre]=np.bincount(i,t[j],minlength=len(v))[libre]/grados[libre]
        base[:,eje]=t
    x,y,alto=base.T
    t=alto-h
    ang=np.arctan2(x,y+.036)
    pliegue=.0035*np.sin(t*91+2*np.sin(ang*3+12*t)+ang)*np.cos(ang*4-12*t)
    ancho=np.interp(t,[-.10,.01,.17],[.180,.169,.158])
    fondo=np.interp(t,[-.10,.01,.17],[.141,.135,.119])
    centro=np.interp(t,[-.10,.01,.17],[-.016,-.024,-.042])
    destino=np.stack([(ancho+pliegue)*np.sin(ang),centro+(fondo+pliegue)*np.cos(ang),alto],1)
    v+=(destino-v)*paso(.18,.065,t)[:,None]
    # Acompañar la subida del muslo desde la mitad de la cadera.
    lateral=paso(-.065,.065,v[:,0])
    fuerza=np.interp(t,[-.072,-.046,-.016,.03,.075,.132],[.71,.56,.42,.25,.125,.02])
    exterior=paso(.065,.112,abs(v[:,0]))*paso(-.04,-.090,v[:,1])*paso(.122,.032,t)
    fuerza+=.103*exterior
    v[:,1]-=.010*exterior
    w=z['w']
    w0=np.zeros_like(w)
    w0[:,0]=1-fuerza
    w0[:,6]=(1-lateral)*fuerza
    w0[:,29]=lateral*fuerza
    peso=paso(.142,.044,t)*paso(.04,-.055,v[:,1])
    w+=(w0-w)*peso[:,None]
    z['uv']=mapa(v,z['f'])
    for p in P:
        if p['n']=='ribete' and p['v'][:,2].max()<h+.06:
            for j,fila in enumerate(p['v'].reshape(-1,6,3)):
                c=fila.mean(0)
                angulo=np.arctan2(c[0],c[1]+.036)
                i=borde[np.cos(ang[borde]-angulo).argmax()]
                fila+=v[i]-c+[0,0,.0013]
                p['w'][6*j:6*j+6]=z['w'][i]
        if p['n'] in ('pantalon','bragueta','bolsillos','costado'):
            # Dejar margen para la flexión en los paños ocultos.
            m=p['v']
            m[:,0]*=1-.099*paso(h-.165,h-.046,m[:,2])
            m[:,1]*=1-.23*paso(h-.145,h-.053,m[:,2])
            p['NV']=None

def prepara_nivel(modo):
    P,E,A=pickle.load(open(SAL+'preparado.pkl','rb'))
    global mirada
    mirada=E['oz']
    cara(P,E['oz'],ficha.sexo=='M')
    if ficha.peinado=='platino' and modo!='cuerpo':
        import apoyo_barrio
        original=apoyo_barrio.cintura
        def modifica(P,q):
            original(P,q)
            ropa(P,q)
            colgar(P,q)
        apoyo_barrio.cintura=modifica
    import azahar_juego
    azahar_juego.piel_junta=une
    ex.Glb=Civil
    ex.SALE=os.environ['TMPDIR']
    ex.canesu=lambda z,q:[z]
    def nombre_civil(z):
        n=z['n']
        if n in ('polo','ribete'):return 'camiseta'
        if n in ('pantalon','bragueta','bolsillos','costado'):return 'vaquero'
        if n.startswith('bota_'):return 'zapatillas'
        if n in ('joyas','riñonera'):return n
        return nombre(z)
    ex.nombre=nombre_civil
    materiales(TAB)
    escribe(nivel(P,E,modo,A),E,A,modo)

if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prepara_nivel(sys.argv[sys.argv.index('--')+1])
