"""Apoyo de collares sobre la prenda terminada y corrección de la nuca."""
from uniforme import Sup,np,paso,u

def ajusta(P,q,ficha):
    h=q[4,2]
    piel=next(z for z in P if z['n']=='boca')
    v=piel['v']
    v[:,2]-=.027*paso(.037,.068,abs(v[:,0]))*paso(h+.06,h-.005,v[:,2])*paso(-.056,.002,v[:,1])
    piel['NV']=None
    soporte=[Sup(z['v'],z['f']) for z in P if z['n'] in ('boca','polo','ribete') and z['v'][:,2].max()>h-.06]
    def contacto(p):
        d=u([p[0],p[1]+.028,.105*paso(h-.1,h-.025,p[2])])
        dist=[]
        for s in soporte:
            a=s.rayo(p+d*.065,-d)[0]
            if a is not None:dist.append((a-p)@d)
        return d*np.clip(max(dist,default=0)+.0035+.0033*paso(-.074,-.028,p[1]),-.045,.045 if ficha.peinado=="platino" else .014)
    for z in P:
        if z['n']!='joyas' or z.get('hueso') is not None:continue
        v=z['v']
        if len(v)==40:
            v+=contacto(v.mean(0))
            if ficha.peinado=="platino":v[:,1]-=.006*paso(-.044,-.074,v[:,1].mean())
        elif len(v)==555:
            for fila in v.reshape(-1,5,3):fila+=contacto(fila.mean(0))
            if ficha.peinado=="platino":v[:,1]-=.006*paso(-.044,-.074,v[:,1])*paso(h-.100,h-.053,v[:,2])
        elif ficha.peinado=="platino" and len(v) in (12,96):
            # Apoyar la placa y la anilla en el delantero ya rectificado.
            for i in np.unique(v[:,2]):
                fila=v[:,2]==i
                v[fila]+=contacto(v[fila].mean(0))
        z['NV']=None

def menton(P,oz):
    from cuerpo import alisa,vecinos
    z=next(z for z in P if z['n']=='piel')
    v=z['v']
    x,y,h=v.T
    k=paso(.023,.039,abs(x))*paso(.065,.05,abs(x))*paso(-.063,-.102,y)*paso(.043,.061,oz-h)*paso(.114,.095,oz-h)
    v+=(alisa(v,vecinos(z['f'],len(v)),5,.53)-v)*k[:,None]

def remates(P,q,vaquero=False):
    # La banda del dobladillo sigue las alturas y pesos del paño tras la caída.
    from uniforme import lazos
    prenda=next(z for z in P if z['n']=='polo')
    v=prenda['v']
    borde=min(lazos(v,prenda['f']),key=lambda i:v[i,2].mean())
    for z in P:
        p=z['v']
        if z['n']=='ribete' and p[:,2].max()<q[0,2]+.09:
            for j,fila in enumerate(p.reshape(-1,6,3)):
                c=fila.mean(0)
                i=borde[np.linalg.norm(v[borde]-c,axis=1).argmin()]
                fila+=v[i]-c+[0,0,.0013]
                z['w'][6*j:6*j+6]=prenda['w'][i]
        if z['n'] in ('polo','ribete'):
            x,y,h=p.T
            y-=.012*paso(-.058,-.118,y)*paso(.09,.035,h-q[0,2])
        if vaquero:continue
        if z['n'].startswith('bota_'):
            j=z['hueso']
            d=u((q[j+1]-q[j])*[1,1,0])
            e=np.cross(d,[0,0,1.])
            t=(p-q[j])@d
            p+=e*((p-q[j])@e*.19*paso(.095,.175,t))[:,None]
            p[:,2]-=.011*paso(.032,.077,p[:,2])*paso(.032,.11,t)
            z['NV']=None

def tobillos(P,E):
    """Descubrir la piel real por encima del collarín, manteniendo sus pesos HM08."""
    from prendas import FC,W,UVc,recorta
    x=E['x']
    f=FC[(x[FC,2].max(1)>.067)&(x[FC,2].min(1)<.165)&(abs(x[FC,1]).mean(1)<.116)]
    i,g=recorta(f)
    uv=UVc.reshape(-1,4,2)[(x[FC,2].max(1)>.067)&(x[FC,2].min(1)<.165)&(abs(x[FC,1]).mean(1)<.116)]
    v=x[i].copy()
    for j in (8,31):
        a=E['q'][j]
        k=v[:,0]*a[0]>0
        v[k,:2]=a[:2]+(v[k,:2]-a[:2])*.81
    P.append(dict(n='brazos',v=v,f=g,w=W[i],mat='cuerpo',uv=uv.reshape(-1,2),ref=None,hueso=None,D=None,NV=None,nor=None,col=None))
    for z in P:
        p=z['v']
        if z['n'] in ('pantalon','costado'):
            p[:,2]+=.035*paso(.28,.11,p[:,2])
        if z['n'] in ('bota_cuero','bota_canto'):
            j=z['hueso']
            a=E['q'][j]
            t=(p-a)@u((E['q'][j+1]-a)*[1,1,0])
            k=paso(.054,.103,p[:,2])*paso(.111,.062,t)
            p[:,2]-=.017*k
            p[:,:2]+=(a[:2]-p[:,:2])*(k*.12)[:,None]

def sarga(P,q):
    # Aprovechar el propio tejido bajo el pespunte. La doble lámina reducida daba sombras negras.
    from cuerpo import alisa,vecinos
    P[:]=[z for z in P if not (z['n']=='bolsillos' and z['mat']=='sarga' and len(z['v'])==180)]
    for z in P:
        if z['n']!='pantalon':continue
        v=z['v']
        e=vecinos(z['f'],len(v))
        k=paso(.115,.031,abs(v[:,2]-q[7,2]))[:,None]
        v+=(alisa(v,e,17,.51)-v)*k
        z['NV']=None

def cintura(P,q):
    # Recoger el margen oculto bajo la camiseta al flexionar la cadera.
    from cuerpo import alisa,vecinos
    polo=next(z for z in P if z["n"]=="polo")
    v=polo["v"]
    x,y,h=v.T
    zona=paso(.11,.065,abs(x))*paso(-.085,-.14,y)*paso(.159,.102,h-q[0,2])
    liso=alisa(v,vecinos(polo["f"],len(v)),20,.52)
    v+=(liso-v)*zona[:,None]*[.62,1,.65]
    remates(P,q,True)
    for z in P:
        if z['n'] in ('pantalon','costado','bolsillos','bragueta'):
            x,y,h=z['v'].T
            y+=.034*paso(-.044,-.117,y)*paso(-.037,.056,h-q[0,2])
            z['NV']=None

def rodillas(P,q):
    # La simulación concentra tres veces más filas debajo de la rótula.
    # Redistribuir por conectividad y recuperar la sección de la pernera con pliegues oblicuos.
    from cuerpo import vecinos,alisa
    z=next(z for z in P if z['n']=='pantalon')
    v=z['v']
    e=vecinos(z['f'],len(v))
    base=alisa(v,e,115,.59)
    for j in (7,30):
        k=v[:,0]*q[j,0]>0
        h=base[k,2]
        t=h-q[j,2]
        peso=paso(.123,.057,abs(t))
        cx=np.interp(h,[.40,.49,.53,.60,.67],[.141,.131,.126,.118,.115])*np.sign(q[j,0])
        cy=np.interp(h,[.4,.46,.53,.61,.67],[-.022,-.029,-.047,-.045,-.042])
        ang=np.arctan2(base[k,1]-cy,base[k,0]-cx)
        fase=148*t+2.7*np.cos(ang+np.sign(q[j,0]))+1.6*np.sin(ang*3+47*t)
        pulso=.0025*np.sin(fase)*(.6+.4*np.sin(ang*2+32*t))
        radio=.057+.003*np.cos(2*ang+np.pi)+pulso
        nuevo=np.stack([cx+radio*np.cos(ang),cy+1.064*radio*np.sin(ang),h],1)
        v[k]+=(nuevo-v[k])*peso[:,None]
    z['NV']=None
