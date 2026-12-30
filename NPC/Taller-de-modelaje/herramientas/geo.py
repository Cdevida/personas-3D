"""Equipo de intervención. Cotas en metros sobre la prenda simulada y la línea pupilar."""
import numpy as np
from uniforme import lamina,caja_uv
from anat import paso
from fichero import ficha
import campamento,uip
from uip import prepara_equipo,terminado,ajusta_prendas

def materiales(T):
    uip.materiales(T)
    for nombre,color in [('boscoso',(.061,.062,.088)),('nylon',(.055,.055,.061)),('cincha',(.064,.062,.07)),('guante',(.043,.043,.049))]:
        T[nombre]=(color,*T[nombre][1:])
    T['punto']=((.024,.024,.029),.96,0,'trama_uip','nailon_n',.43)
    T['barba_uip']=((.112,.066,.044),.91,0,None,None,0)
    T['ceja_uip']=((.016,.009,.006),.93,0,None,None,0)
    T['placas']=((.034,.035,.041),.81,*T['placas'][2:])

def cejas(z,niv):
    # Un folículo completo ocupa cuatro pares de vértices.
    n={'LOD0':336,'LOD1':164,'LOD2':54}[niv]
    return dict(z,f=z['f'][:3*n])

def separables(glb,ap,pri,*args):
    campamento.separables(glb,ap,pri,*args)
    j=glb.j
    partes=[a for a in pri if a['extras']['nombre']=='pasamontañas']
    if partes:
        pri[:]=[a for a in pri if a not in partes]
        j['nodes'][0]['children'].append(len(j['nodes']))
        j['nodes'].append(dict(name='pasamontañas',mesh=len(j['meshes']),skin=0))
        j['meshes'].append(dict(name='pasamontañas',primitives=partes,weights=[0.]*17,extras=dict(targetNames=j['meshes'][0]['extras']['targetNames'])))

def finaliza(j):
    j['scenes'][0]['extras']['servicio']='GEO'
    for m in j['materials']:
        if ficha.barba and m["name"]=="mechon":m["alphaCutoff"]=.29
        if m['name'] in ('unidad','policia'):m['doubleSided']=False
        if m['name'] in ('canto','lente'):
            m['alphaMode']='BLEND'
            m['pbrMetallicRoughness']['baseColorFactor'][3]=.32 if m['name']=='canto' else .065
    for o in j['nodes']:
        if o['name']=='casco':o.pop('scale',None)

def equipa(P,E,niv,a,F,D,h,c,pieza,caja,hilo,aro,placa,texto):
    q=E['q']
    alta=niv in ('cine','LOD0')
    pasos=32 if alta else 16
    # Asentar la manga sobre la muñeca y repartir su volumen hasta el deltoides.
    polo=next(z for z in P if z['n']=='polo')
    v=polo['v']
    for j in (11,34):
        B,K,M=q[j:j+3]
        i=(polo['w'][:,j:j+3].sum(1)>.55)&(v[:,2]<B[2]-.044)
        Z=v[i,2]
        eje=np.stack([np.interp(Z,[M[2],K[2],B[2]],[M[k],K[k],B[k]]) for k in (0,1)],1)
        d=v[i,:2]-eje
        R=np.linalg.norm(d,axis=1)
        base=np.interp(Z,[M[2],K[2],B[2]],[.038,.052,.061])
        v[i,:2]=eje+d*(.42+.58*base/np.maximum(.012,R))[:,None]
        for z in P:
            if z['n']=='puno' and np.sign(z['v'][:,0].mean())==np.sign(B[0]):
                centro=z['v'].mean(0)
                z['v'][:]=(z['v']-centro)*[.87,.88,.72]+M+.084*(K-M)
    from sarga_geo import pliegues,bolsillo,cazoleta
    pliegues(P,q)
    F=max(F,-.178 if ficha.sexo=='M' else -.195)
    # Comprimir el paño oculto por el portaplacas sin arrastrar la manga.
    x,y,z=v.T
    zona=paso(h+.012,h-.071,z)*paso(c,c+.082,z)*paso(a+.035,a-.019,abs(x))*paso(.51,.12,polo['w'][:,[11,34]].sum(1))
    y+=zona*np.maximum(0,F+.031+.031*(x/a)**2-y)
    uip.cinturon(E,a,F,D,c,alta,pasos,aro,caja,hilo)
    E["sitio_porra"]=np.array([a+.018,.062,c-.044])
    n='chaleco'
    k=np.clip((h-c)/.396,.87,1.14)
    b=a*.97
    for s,y in ((-1,F),(1,D)):
        def peto(v):
            x,t,z=v.T
            x*=1-.29*paso(.050,.161,z)-.07*paso(-.095,-.178,z)
            t-=s*.021*(x/b)**2
        caja(n,[0,y-s*.014,(h+c+.055)/2],2*b,h-c-.039,.032,'nylon',3,.012,forma=peto)
        caja(n,[0,y-s*.038,h-.044],1.53*b,.135,.064,'nylon',3,.012)
        z=h-.083*k
        w=.16*k if s<0 else .19*k
        caja(n,[0,y+s*.006,z],w+.009,.107*k,.015,'borde')
        texto(n,0,y+s*.014,z+.023*k,w,.046*k,'policia',s)
        texto(n,0,y+s*.014,z-.024*k,w*.73,.049*k,'unidad',s)
        for i in range(5):
            x=b*np.linspace(-.97,.97,15)
            Z=c+.064+i*(z-.139*k-c)/4
            Y=y+s*(.005-.021*(x/b)**2+.001*(np.arange(len(x))%2))
            Q=np.stack([x,Y,x*0+Z],1)[:,None,:]+[[0,0,-.013],[0,0,.013]]
            placa(n,Q,3,'cincha',.0025,-s)
            if alta:
                for X,Y0 in zip(x[1::2],Y[1::2]):hilo(n,[[X,Y0+s*.003,Z+t] for t in (-.013,.013)],.00065,'borde',3,4)
    for g in (-1,1):
        for i in range(4):
            caja(n,[g*(b-.012),(F+D)/2,c+.072+i*.037],.024,.034,D-F-.025,'cincha')
        X=g*.095*k
        C=np.array([[X,F-.003,h-.052],[X,F+.012,h+.009],[X,-.083,h+.055],[X,-.036,h+.064],[X,.02,h+.06],[X,D-.015,h+.007],[X,D-.003,h-.06]])
        pieza(n,*lamina(C[:,None,:]+[[-.032,0,0],[.032,0,0]],.009,False,-1),'cincha',3)
        caja(n,[X,F+.007,h+.006],.072,.022,.029,'borde')
        caja(n,[X,F-.008,h+.006],.056,.012,.005,'nylon')
    for i in (-1,0,1):
        X=.071*k*i
        Z=(c+.047+h-.148*k)/2
        H=h-.148*k-c-.047
        caja(n,[X,F-.022,Z],.065*k,H,.046,'nylon',3,.008)
        for j in (-1,0,1):
            caja(n,[X,F-.047,Z+j*H*.31],.066*k,.027,.006,'cincha',3,.002)
        caja(n,[X,F-.031,Z+.48*H],.057*k,.029,.041,'guante')
        if alta:
            for l in (-1,1):hilo(n,[[X+.03*k*l,F-.051,Z+u*H] for u in (-.46,.46)],.00125,'borde')
    X,Y,Z=.115*k,F-.018,h-.066*k
    caja('radio',[X,Y,Z],.049,.101,.038,'guante')
    caja('radio',[X,Y-.02,Z],.042,.072,.005,'placas')
    for i in range(7):caja('radio',[X,Y-.024,Z+.018-i*.007],.035,.003,.004,'borde')
    hilo('radio',[[X+.012,Y,Z+t] for t in (.046,.059,.062,.157)],[.006,.006,.0035,.003],'borde')
    caja('radio',[X-.01,Y,Z+.052],.014,.017,.016,'borde')
    for g,j in [(-1,6),(1,29)]:
        L,T,A=q[j:j+3]
        bolsillo(L*.57+T*.43,g,j,.092,.146,pieza,hilo,alta,False)
        B,K=q[j+5:j+7]
        bolsillo(B*.57+K*.43,g,j+5,.063,.115,pieza,hilo,alta,True)
        for t in (-.09,.087):
            centro=T+t*((L-T) if t<0 else (T-A))/.4
            aro('rodilleras',centro,.071,.074,.031,'cincha',j if t>0 else j+1)
        cazoleta(T,j+1,pieza,alta)
        caja('cinturon',[g*.119,(D+F)*.5-.087,c],.061,.091,.042,'nylon',0,.007,g*.79)
    aro('cuello',[0,-.03,h+.044],.068,.077,.073,'boscoso',3)
    aro('cuello',[0,-.03,h+.069],.067,.076,.012,'nylon',3)
    for g in (-1,1):
        caja(n,[g*.091,F+.043,h+.007],.056,.058,.103,'nylon',3,.012)
        caja(n,[g*.091,-.041,h+.041],.057,.042,.148,'nylon',3,.012)
    cabeza(P,E,pasos,pieza,hilo,caja)

def cabeza(P,E,pasos,pieza,hilo,caja):
    from cuerpo import Sup,FC
    o=E['oz']
    q=E['q']
    n='pasamontañas'
    sup=Sup(E['x'],FC)
    # Abertura continua, con más muestras sobre el puente de la nariz.
    t=np.linspace(-np.pi,np.pi,pasos*2+1)
    t=t-.44*np.sin(t)
    seno,coseno=np.sin(t),np.cos(t)
    corte=np.argmin(abs(t-.87))
    fin=len(t)-1-corte
    centro=np.array([0,-.055,o])
    direcciones=np.stack([seno,-coseno,t*0],1)
    borde=-.022+.012*np.exp(-(t/.24)**2)+.019*paso(.64,.93,abs(t))
    superior=.034-.031*paso(.65,.94,abs(t))
    barba=ficha.barba
    filas=[]
    for h in [-.185,-.169,-.161,-.154,-.148,-.139,-.132,-.122,-.114,-.106,-.09,-.072,-.054,-.041,-.031,borde,superior,.049,.066,.081]:
        z=h+t*0
        base=centro+np.stack([t*0,t*0,z],1)
        radios=[]
        for d,b in zip(direcciones,base):
            p=sup.rayo(b+.185*d,-d)[0] if b[2]>o-.119-.016*barba else None
            radios.append(np.linalg.norm(p-b) if p is not None else .05)
        r=np.array(radios)
        # Redondear el tejido por encima de la boca y mantener la barbilla cubierta.
        suelo=np.interp(z,[-.185,-.15,-.13,-.11,-.066,0,.081],[.087,.078,.073,.065,.077,.081,.072])
        ancho=np.interp(z,[-.185,-.158,-.13,-.11,-.065,0,.081],[.06,.04,.027,.014,.006,.003,.001])
        r=np.maximum(r,suelo+ancho*np.maximum(0,-coseno))
        r=np.maximum(r,np.interp(z,[-.185,-.14,-.12,-.109,-.065,-.03,.03,.081],[.072,.061,.092,.102,.107,.099,.098,.075])*np.maximum(coseno,0))
        for i in range(3):r=np.maximum(r,(np.roll(r,1)+np.roll(r,-1))*.5)
        r+=.0045+.006*barba*paso(-.028,-.066,z)+.0023*np.sin(z*370+4*seno)*paso(-.098,-.144,z)
        filas.append(base+direcciones*r[:,None])
    Q=np.array(filas).transpose(1,0,2)
    if barba:
        # El punto salva el pabellón sin copiar las aristas del hélix.
        costado=Q[:,:17,0]
        lateral=paso(.55,.93,abs(seno))[:,None]
        radio=np.interp(Q[:,:17,2]-o,[-.185,-.14,-.111,-.085,-.055,-.032,-.01,.016,.034],
                         [.084,.079,.078,.084,.093,.099,.100,.096,.092])
        costado+=lateral*(radio*seno[:,None]-costado)
        for _ in range(3):
            Q[:,4:13,1]=.25*Q[:,3:12,1]+.5*Q[:,4:13,1]+.25*Q[:,5:14,1]
        Q[:,6:11,1]-=.003*paso(-.07,-.147,Q[:,6:11,1])
    for i in (fin,corte):Q[i,15:17]=Q[i,15:17].mean(0)+[[0,0,-.005],[0,0,.005]]
    # Cerrar la coronilla por encima del volumen de hebras cuando se retira el casco.
    a=np.linspace(.0,1.568,10)[None,:]
    R=np.cos(a)
    A=np.stack([(.094+.005*barba)*R*seno[:,None],-.052-(.121+.007*barba*np.maximum(coseno[:,None],0))*R*coseno[:,None],o+.042+.098*np.sin(a)+0*seno[:,None]],2)
    Q=np.concatenate([Q[:,:17],A],1)
    Q[:,17,0]*=.94
    Q[:,17,1]=-.052+(Q[:,17,1]+.052)*.94
    v=Q.reshape(-1,3)
    m=Q.shape[1]
    f=[(k,k+m,k+m+1,k+1) for i in range(len(t)-1) for l in range(m-1) if l!=15 or i<fin or i>=corte for k in [i*m+l]]
    pieza(n,v,f,'punto',5,caja_uv(v,f,.084))
    z=P[-1]
    cuello=paso(o-.113-.013*barba,o-.18,v[:,2])
    z['w'][:,5]=1-cuello
    z['w'][:,4]=cuello
    # Propagar la apertura mandibular y los visemas de la piel al tejido.
    piel=next(a for a in P if a['n']=='piel' and a['mat']=='cabeza')
    from mathutils.kdtree import KDTree
    arbol=KDTree(len(piel['v']))
    for i,p in enumerate(piel['v']):arbol.insert(p,i)
    arbol.balance()
    I=np.array([[a[1] for a in arbol.find_n(p,8)] for p in v])
    z['D']=piel['D'][I].mean(1)*(.87*paso(o-.023,o-.067,v[:,2])*paso(-.065,-.116,v[:,1])*(1-cuello))[:,None,None]
    orla=np.vstack([Q[fin:corte+1,15],Q[corte:fin-1:-1,16],Q[fin,15:16]])
    hilo(n,orla,.0018,'borde',5)
    # Protector transparente de una pieza, puente curvado y patillas.
    x=np.linspace(-.073,.073,pasos+1)
    y=-.165+.046*(x/.073)**2-.014*barba
    z=o-.019+.017*np.exp(-(x/.012)**2)+.006*(x/.073)**4
    L=np.stack([np.stack([x,y,z],1),np.stack([x,y,o+.028-.008*(x/.073)**4],1)],1)
    pieza('gafas',*lamina(L,.001),'lente',5)
    for i in range(2):hilo('gafas',L[:,i],.00145,'canto',5)
    if barba:
        for lado in (-1,1):
            hilo('gafas',[[lado*.009,y,o+h] for y,h in [(-.178,-.009),(-.171,-.006),(-.161,-.011)]],.0018,'canto',5)
    n='casco'
    a=np.linspace(-np.pi,np.pi,pasos*2+1)[:,None]
    u=np.linspace(0,1.569,pasos//2)[None,:]
    al=.044-.079*paso(-.15,-.98,np.cos(a))+.008*paso(.78,.32,abs(np.cos(a)))
    R=np.cos(u)**.83
    Q=np.stack([.105*R*np.sin(a),-.051-.131*R*np.cos(a),o+al+(.143-al)*np.sin(u)],2)
    v,f=lamina(Q,.007)
    pieza(n,v,f,'nylon',5,caja_uv(v,f,.16))
    hilo(n,Q[:,0],.004,'borde',5)
    caja(n,[0,-.185,o+.075],.052,.049,.012,'placas',5)
    caja(n,[0,-.193,o+.075],.029,.036,.012,'borde',5)
    for g in (-1,1):
        for d in (-1,1):hilo(n,[[.02*g,y,o+.075+.017*d] for y in (-.188,-.194)],.003,'roce',5)
        caja(n,[g*.014,-.198,o+.075],.005,.036,.005,'placas',5)
    caja(n,[0,.081,o+.016],.115,.042,.012,'guante',5)
    for g in (-1,1):
        hilo('gafas',[[g*.073,-.127-.014*barba,o+.016],[g*.088,-.09,o+.014],[g*.09,-.033,o+.008]],.003,'guante',5)
        X=.097*g
        hilo(n,[[x*g,-.048,o-.008] for x in (.073,.084,.105,.114)],[.035,.051,.05,.042],'borde',5,20)
        hilo(n,[[x*g,-.048,o-.009] for x in (.097,.114,.122,.125)],[.046,.044,.036,.018],'placas',5,20)
        caja(n,[X*1.28,-.05,o-.017],.009,.033,.066,'guante',5,.004)
        puntos=[[g*x,y,o+h] for x,y,h in [(.084,-.13,.052),(.103,-.097,.059),(.108,-.052,.062),(.105,-.006,.058),(.091,.018,.02),(.084,.028,-.014)]]
        hilo(n,puntos,.011,'borde',5)
        for t in np.linspace(-.1,-.01,7):
            caja(n,[g*.116,t,o+.062],.008,.014,.008,'placas',5,.002)
        for X,Y,Z in puntos[1::2]:hilo(n,[[X,Y,Z],[X+g*.013,Y,Z]],.004,'roce',5)
    hilo(n,[[.117,-.071,o-.03],[.108,-.118,o-.059],[.084,-.162-.011*barba,o-.065],[.043,-.19-.017*barba,o-.066],[.021,-.19-.017*barba,o-.066]],.0037,'borde',5)
    hilo(n,[[x,-.19-.017*barba,o-.066] for x in (.049,.045,.02,.016)],[.006,.013,.013,.005],'guante',5,12)

def vestir(P,E,niv):
    uip.vestir(P,E,niv)
    if not ficha.barba:return
    r=np.random.default_rng(12869)
    for z in P:
        if niv!="cuerpo" and z["n"] in ("piel","boca"):
            x,y,h=z["v"].T
            h-=.015*paso(.060,.121,abs(x))*paso(E["oz"]-.116,E["oz"]-.154,h)
        if z['n']=='barba' and z['mat']=='barba_uip':
            v=z['v'].reshape(-1,3,3)
            centro=v[:,:2].mean(1,keepdims=True)
            v[:,:2]=centro+.78*(v[:,:2]-centro)
            tono=r.uniform(.22,1.,(len(v),1))
            z['col']=np.repeat(tono,3,axis=0)*r.uniform([.80,.70,.63],[1.,1.,1.],(len(v),3)).repeat(3,axis=0)
        if z['n']=='cejas':
            z['mat']='ceja_uip'
        if z['n']=='pestanas':
            h=z['v'][:,2]-E['oz']
            z['v'][:,2]-=.55*np.maximum(0,h-.003)

def recogida(a,radio):
    # La capa de fuera se aplana en la sien y en la coronilla aun sin las puntas del nivel de cine.
    if not ficha.barba:return radio
    return np.maximum(radio,np.linalg.norm(a/[.084,.111,.111],axis=1))
