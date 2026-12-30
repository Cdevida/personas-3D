"""Camisa remangada y blusa de lino sobre el patrón simulado de cada persona."""
from patio_ropa import *
import patio_ropa as patio
from melena import cejas,cinta

def peina(x,oz):
    r=np.random.default_rng(907)
    guias=cejas(x,r,oz+ficha.ceja_z,ficha.pelos_ceja,True)[:,::2]
    v,caras,uv=cinta(guias,lambda p:p+[0,.1,0],ficha.ancho_ceja,.00007,r)
    pon('cejas',v,caras,'ceja',uv,hueso=5)
    if not ella:
        from plaza_rodete import monta
        monta(x,oz)
    else:
        from plaza_falda import melena
        melena(x,oz)
    return piezas

def materiales(T):
    patio.materiales(T)
    T['fondo_peinado']=((1,1,1),.76,0,'mechon_c',None,1)
    T['botón al tono']=((.85,.81,.72),.46,0,None,None,1)
    T['canalé']=(np.array(ficha.algodon)*.78,.85,0,'fibra','sarga_n',.34)
    T['napa']=((.154,.071,.036),.91,0,'fibra','cuero_n',.45)
    T['suela']=((.055,.031,.022),.86,0,None,None,1)
    if ella:
        T['sarga']=((1,1,1),.95,0,'flores','pique_n',.4)
        T['madera']=((.215,.065,.022),.59,0,None,None,1)

def camisa(q,cin,largo,curva_bajo,vueltas):
    v,f,w,_=patron('polo')
    e=vecinos(f,len(v))
    v=alisa(v,e,4,.48)
    x,y,z=v.T
    bordes=lazos(v,f)
    bajo=cin-largo
    for l in bordes:
        print('borde',len(l),v[l].mean(0))
    k=paso(cin+.16,cin-.05,z)
    a=np.arctan2(x,-y)
    radio=(.014+.004*np.cos(9*a+z*16))*k
    x+=radio*np.sin(a)
    y-=radio*np.cos(a)
    if ella:z+=k*(bajo-z.min()+curva_bajo*np.sin(a)**4)
    if ella:
        from plaza_falda import caida
        caida(v,q,cin,bajo)
    else:
        v,f,w=continuo(v,f,w,cin+.004,bajo)
        x,y,z=v.T
        z+=curva_bajo*paso(cin,bajo,z)*np.sin(np.arctan2(x,-y))**4
        z-=.062*paso(.046,.001,abs(x))*paso(-.065,-.099,y)*paso(q[11,2]-.06,q[11,2]+.051,z)
        bordes=lazos(v,f)
        e=vecinos(f,len(v))
    for l in bordes:
        if abs(x[l].mean())<.105:continue
        j=34 if x[l].mean()>0 else 11
        eje=u(q[j+1]-q[j])
        c=q[j]+eje*(.187 if ella else np.linalg.norm(q[j+1]-q[j])+.048)
        r=v[l]-c
        radial=u(r-(r@eje)[:,None]*eje)
        v[l]=c+radial*(.076 if ella else .056)
        w[l]=np.eye(54)[j if ella else j+1]
    fijado=np.zeros(len(v),bool)
    for l in bordes:fijado[l]=True
    v[:]=alisa(v,e,11,.48,fijado)
    prenda=pieza('polo',v,f,'punto')
    prenda['w']=w
    inicio=len(piezas)
    S=Sup(v,f)
    for l in bordes:
        if len(l)<16:continue
        c=alisa_lazo(remuestrea(v[l],64),2)
        manga=abs(c[:,0].mean())>.105
        cuello=c[:,2].mean()>q[11,2]-.1 and not manga
        if cuello and not ella:
            solapas(c,S)
            alto=c[:,2].min()
            for h in np.arange(alto-.091,bajo+.01,-.072):
                fin=max(h-.072,bajo+.014)
                proyeccion(S,'ribete',[(-.016,fin),(-.016,h),(.016,h),(.016,fin)],'canalé',.0016)
                if h-fin>.03:disco('ribete',curva(S,0,h-.024,False,.006),np.array([1.,0,0]),np.array([0.,0,1]),.005,.002,'botón al tono',m=12)
            h=q[11,2]-.103
            pts=[(.054,h-.108),(.054,h),(.155,h),(.155,h-.108)]
            proyeccion(S,'ribete',pts,'punto')
            cordon('ribete',linea(S,pts+[pts[0]],False,.005,10),.0011,'canalé')
            cordon('ribete',linea(S,[(-.174,h+.059),(0,h+.075),(.174,h+.059)],True,.003,28),.0016,'canalé')
            for lado in (-1,1):
                cordon('ribete',linea(S,[(lado*.018,h+.074),(lado*.013,h-.115)],True,.003,22),.0026,'punto')
        if manga:
            j=34 if c[:,0].mean()>0 else 11
            eje=u(q[j+1]-q[j])
            exterior=u(c-c.mean(0))
            for i in range(vueltas):
                b=c+exterior*(.004+i*.001)-eje*i*.027
                vv,g=lamina(np.stack([b-eje*.034,b-eje*.026+exterior*.003,b,b+eje*.003-exterior*.005],1),.0018,True)
                pieza('ribete',vv,g,'punto',j)
                cordon('ribete',np.vstack([b,b[0]]),.0016,'canalé',j)
        cordon('ribete',np.vstack([c,c[0]]),.0018,'canalé')
    hereda([(prenda,piezas[inicio:])])
    for parte in piezas[inicio:]:
        if parte['n']=='ribete' and abs(parte['v'][:,0].mean())>.195:
            parte['w'][:]=np.eye(54)[34 if parte['v'][:,0].mean()>0 else 11]
    if not ella:
        for parte in piezas:
            if parte['n']!='brazos':continue
            v=parte['v']
            for j in (12,35):
                d=u(q[j+1]-q[j])
                t=(v-q[j])@d
                k=(v[:,0]*q[j,0]>0)&(t<.055)
                v[k]+=(q[j]+d*t[k,None]-v[k])*(.52*paso(.055,.014,t[k]))[:,None]

def vestir(x,q,E):
    cin=q[0,2]+ficha.talle if ella else pinzas(q)[0]
    camisa(q,cin,ficha.largo_camiseta,ficha.curva_bajo,ficha.vueltas)
    if ella:
        for parte in piezas:
            if parte['n']=='brazos':
                v=parte['v']
                for j in (11,34):
                    d=u(q[j+1]-q[j])
                    t=(v-q[j])@d
                    k=(v[:,0]*q[j,0]>0)&(t<.198)
                    v[k]+=(q[j]+d*t[k,None]-v[k])*(.44*paso(.198,.146,t[k]))[:,None]
        from plaza_falda import conjunto
        conjunto(x,q,cin)
    else:
        pulsera(x,q)
        zapatillas(q)
        for z in piezas:
            if z['n']=='bota_cuero':
                h=z['v'][:,2]
                h+=.031*paso(.078,.104,h)
    E['saliente']=0.
def pulsera(x,q):
    j=12
    d=u(q[j]-q[j+1])
    o=q[j+1]+d*.039
    b=u(np.cross(d,[1,-.38,0]))
    e=np.cross(b,d)
    S=Sup(x,fs)
    filas=[]
    for t in np.arange(48)*pi/24:
        r=e*np.cos(t)+b*np.sin(t)
        fila=[]
        for z in [-.008,0,.008]:
            a=o+d*z
            p=S.rayo(a,r)[0]
            radio=.034 if p is None else np.clip((p-a)@r,.025,.048)
            fila.append(a+r*(radio+.002))
        filas.append(fila)
    v,f=lamina(np.array(filas),.002,True)
    pieza('joyas',v,f,'correa',j)
