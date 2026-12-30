"""Protecciones comunes UIP. Patronaje en metros, +Z arriba, -Y delante."""
from uniforme import *
from fichero import ficha
from campamento import guante as prepara_equipo,terminado
import campamento,confeccion
from anat import paso

def materiales(T):
    campamento.materiales(T)
    for k,color,r in [('boscoso','202334',.91),('nylon','25262d',.87),('cincha','28292f',.73),('guante','27282d',.55),('borde','191a20',.62),('placas','2e2f35',.63),('roce','46464c',.48),('casquete','18233e',.19),('cristal','d4e4eb',.19),('canto','91a3ae',.29),('fluor','eff72a',.67),('cuero','24252b',.48),('ante','28292f',.57),('cordón','29282c',.8),('ojal','43444a',.42),('suela','191a20',.75),('acero','a2a3a6',.32)]:
        normal='sarga_n' if k=='boscoso' else 'nailon_n' if k in ('nylon','cincha','guante') else 'cuero_n' if k in ('cuero','ante') else None
        T[k]=(tuple((i/255)**2.2 for i in bytes.fromhex(color)),r,.62 if k in ('ojal','acero') else 0,None,normal,.23)
    for k,c,r,tex,norm,fu in [
        ('boscoso','272836',.97,'trama_uip','sarga_n',.41),
        ('nylon','343439',.87,'trama_uip','nailon_n',.56),
        ('cincha','3b3a3f',.79,'trama_uip','nailon_n',.58),
        ('guante','303036',.76,'molde_uip','cuero_n',.32),
        ('cuero','303036',.89,'molde_uip','cuero_n',.65),
        ('ante','323236',.89,'trama_uip','nailon_n',.55),
        ('suela','202024',.94,None,None,0),
        ('placas','414147',.62,'molde_uip','cuero_n',.14),
        ('laminado','555458',.73,'faja_uip','nailon_n',.24),
        ('casquete','141825',.27,None,None,0),
        ('canto','adc2ce',.36,None,None,0),
        ('tablero','ffffff',.39,'policarbonato',None,0)]:
        T[k]=(tuple((i/255)**2.2 for i in bytes.fromhex(c)),r,0,tex,norm,fu)
    T['ribete']=((.10,.10,.113),.76,0,'ribete','ribete_n',.92)
    T['barba_uip']=((.013,.008,.006),.81,0,None,None,0)
    T['ceja_uip']=((.023,.014,.010),.83,0,None,None,0)
    for k in ('policia','unidad','estrellas'):T[k]=((1.,1.,1.),.78,0,k,'nailon_n',.11)

def ajusta_prendas(P,E,niv):
    q=E['q']
    for z in P:
        if z['n']=='polo':
            # El mono conserva las mangas largas. Distinguirlas por el patrón
            # original, incluso cuando la axila y el pecho se tocan.
            v=z['v'];w=z['w']
            for j in (11,34):
                b,k,m=q[j:j+3]
                i=(w[:,j:j+3].sum(1)>.55)&(v[:,2]<b[2]-.107)
                h=v[i,2]
                eje=np.stack([np.interp(h,[m[2],k[2],b[2]],[m[l],k[l],b[l]]) for l in (0,1)],1)
                r=v[i,:2]-eje
                limite=np.interp(h,[m[2],m[2]+.06,k[2]-.08,k[2]+.03,b[2]-.12],[.037,.043,.051,.056,.065])
                pliegue=.002*np.sin(134*h+42*r[:,0]+21*r[:,1])
                rad=np.linalg.norm(r,axis=1)
                factor=paso(b[2]-.107,b[2]-.158,h)
                forma=eje+u(r)*(.14*np.minimum(rad,.07)+.86*(limite+pliegue))[:,None]
                v[i,:2]+=(forma-v[i,:2])*factor[:,None]
                t=paso(k[2]+.056,k[2]-.052,h)
                w[i]*=(1-factor)[:,None];w[i,j]+=factor*(1-t);w[i,j+1]+=factor*t
            z['NV']=None
        if z['n']=='pantalon':confeccion.perneras(z,q)

def bajo_tirante(piezas,alto):
    """Margen interior en el trapecio al levantar el brazo del escudo."""
    for z in piezas:
        if z['n'] not in ('piel','boca','brazos'):continue
        x,y,h=z['v'].T
        zona=paso(.067,.097,abs(x))*paso(.197,.155,abs(x))
        zona*=paso(-.065,.017,h-alto)*paso(.139,.090,h-alto)
        z['v'][:,2]-=.019*zona

def vestir(P,E,niv):
    for z in P:
        if z['n']=='barba':
            v=z['v'].reshape(-1,3,3)
            c=v[:,:2].mean(1)
            v[:,:2]=c[:,None]+(v[:,:2]-c[:,None])*1.34
            if z['mat']=='ceja':z['mat']='barba_uip'
        if z['n']=='cejas' and not ficha.barba:
            z['mat']='ceja_uip'
    if niv=='cuerpo':return
    from bota_negra import flexiona
    flexiona(P,E['q'],niv)
    q=E['q'];h=q[11,2];c=q[0,2]+.073;oz=E['oz']
    if getattr(ficha,'fila_uip',False) and ficha.sexo=='H':bajo_tirante(P,h)
    alta=niv in ('cine','LOD0');lejos=niv=='LOD2'
    lados=8 if alta else 6
    pasos=32 if alta else 20 if not lejos else 12
    ligera=ficha.oficio=='UIP' and niv.startswith('LOD')
    if ligera:
        from ligera_uip import secciones,exterior as sin_fondo
        pasos,lados=secciones(niv)
    a=q[34,0]-.013
    # Mano y guante comparten las aristas y pesos tras la reducción de cada nivel.
    mano=next(z for z in P if z['n']=='brazos')
    guante=next(z for z in P if z['n']=='guantes' and z['mat']=='guante')
    from cuerpo import normales
    f=mano['f']
    v=mano['v']
    normal=normales(v,f)
    exterior=v+.0028*normal
    guante.update(v=exterior,f=f,w=mano['w'].copy(),uv=caja_uv(exterior,f,.038),D=None,NV=None,nor=None)
    P[:]=[z for z in P if not(z['n']=='guantes' and z['mat']=='borde')]
    # Al oponer el pulgar se invierte el pliegue interior de la falange.
    # El forro cubre esa cara con los mismos cuatro pesos que su piel.
    zona=mano['w'][:,[14,15,37,38]].sum(1)>.085
    caras=[t for t in f if zona[list(t)].any()]
    if caras:
        # Desplazar cada paño en bloque para que la costura no se invierta
        # si dos vértices contiguos quedan en lados opuestos del pliegue.
        i,t=recorta(caras)
        for eje in np.vstack([np.eye(3),-np.eye(3)]):
            P.append(dict(guante,v=v[i]+.00046*eje,f=t,w=mano['w'][i],uv=None,mat='guante'))
    for z in P:
        if z['n']=='puno':
            j=12 if z['v'][:,0].mean()<0 else 35
            z['w'][:]=np.eye(54)[j]
            z['D']=None
        if z['n']!='pantalon':continue
        v=z['v']
        for sign,d in [(-1,0),(1,23)]:
            l,t,b=q[[6+d,7+d,8+d]]
            i=(v[:,0]*sign>0)&(v[:,2]<l[2])
            Z=v[i,2]
            eje=np.stack([np.interp(Z,[b[2],t[2],l[2]],[b[k],t[k],l[k]]) for k in (0,1)],1)
            r=v[i,:2]-eje
            limite=np.interp(Z,[.15,.22,.33,.49,t[2],t[2]+.12,l[2]-.1,l[2]],[.053,.052,.059,.067,.07,.073,.089,.115])
            R=np.linalg.norm(r,axis=1)
            pliegue=.0042*np.sin(106*Z+2*np.sin(42*r[:,0])+r[:,1]*25)+.0023*np.sin(159*Z-51*r[:,0]+np.sin(74*Z))
            k=paso(l[2],l[2]-.09,Z)
            objetivo=limite+pliegue+.32*np.clip(R-limite,-.024,.012)
            v[i,:2]=eje+u(r)*((1-k)*R+k*objetivo)[:,None]
        z['NV']=None
    def pieza(n,v,f,m,j,uv=None):
        v=np.asarray(v)
        if uv is None and m in ('nylon','guante','cincha','placas','borde'):uv=caja_uv(v,f,.18)
        P.append(dict(n=n,v=v,f=f,w=np.tile(np.eye(54)[j],(len(v),1)),uv=uv,mat=m,NV=None,D=None,hueso=j))
    def caja(n,C,w,h,d,m,j=3,r=.005,giro=0,forma=None):
        if forma:
            # La cara plana de un bisel no tiene muestras interiores para curvarla.
            # Anillos concéntricos desde el canto hasta el centro de cada cara.
            N=20 if alta else 8 if lejos else 12
            ang=np.arange(N)*2*pi/N
            def anillo(t,b):
                ex=.34 if n=='rodilleras' else .19
                base=lambda x:np.sign(x)*np.where(abs(x)<1e-6,0,abs(x))**ex
                return np.stack([base(np.cos(ang))*w*t/2,np.full(N,d*b/2),base(np.sin(ang))*h*t/2],1)
            v=np.vstack([anillo(t,b) for t,b in [(.42,-1),(.81,-1),(.95,-.91),(1,-.55),(1,.57),(.94,1),(.55,1)]])
            f=[]
            for l in range(6):
                for i in range(N):
                    a=l*N+i;b=l*N+(i+1)%N
                    f.append((a,a+N,b+N,b))
            f.extend([tuple(range(N)),tuple(range(7*N-1,6*N-1,-1))])
            forma(v)
        else:v,f=bloque(w,h,d,min(w*.44,h*.44,r),2 if alta and r>=.008 else 1)
        if giro:
            co,si=np.cos(giro),np.sin(giro)
            v=v@np.array([[co,si,0],[-si,co,0],[0,0,1]])
        pieza(n,v+C,f,m,j)
    def hilo(n,C,r,m,j=3,l=lados):
        pieza(n,*tubo(C,r,l),m,j)
    def aro(n,C,rx,ry,H,m,j,gr=.004):
        t=np.arange(pasos)*2*pi/pasos
        A=np.stack([rx*np.sin(t),-ry*np.cos(t),t*0],1)+C
        v,f=lamina(A[:,None,:]+[[0,0,-H/2],[0,0,H/2]],gr,True)
        if ligera:
            f=f[:pasos] if n=='rodilleras' else sin_fondo(v,f)
        pieza(n,v,f,m,j)
        if n=='rodilleras' and m in ('cincha','nylon') and not lejos:
            g=1 if C[0]>0 else -1
            X,Y,Z=C+[g*(rx+.005),0,0]
            caja(n,[X,Y,Z],.008,H+.006,.04,'borde',j,.003)
            caja(n,[X+.005*g,Y,Z],.004,H-.004,.026,'cincha',j,.001)
            for dy in (-.016,.016):caja(n,[X+.005*g,Y+dy,Z],.006,H,.004,'roce',j,.001)
            if alta and not ligera:
                for dz in (-.41,.41):hilo(n,np.vstack([A,A[:1]])*[1+gr/rx,1+gr/ry,1]-[C[0]*gr/rx,C[1]*gr/ry,-H*dz],.00086,'borde',j,4)
    def placa(n,Q,j,m='laminado',grosor=.005,signo=1):
        v,f=lamina(Q,grosor,False,signo)
        if ligera:
            f=sin_fondo(v,f)
            if n=='chaleco' and m=='laminado':m='ribete'
        a,b=Q.shape[:2]
        uv=np.stack(np.meshgrid(np.linspace(.001,.999,a),np.linspace(.001,.999,b),indexing='ij'),2).reshape(-1,2)
        pieza(n,v,f,m,j,np.vstack([uv,uv])[np.concatenate(f)])
        if alta and not ligera:
            borde=v[:a*b].reshape(Q.shape)
            linea=np.vstack([borde[:,0],borde[-1,1:],borde[-2::-1,-1],borde[0,-2::-1]])
            hilo(n,linea,.00165,'borde',j,5)
            if m=='laminado':
                hilo(n,borde[:,0]+[0,-.0009*signo,.001],.00075,'roce',j,4)

    def texto(n,x,y,z,w,H,m,s=-1,j=3):
        v=np.array([[x-s*b*w/2,y,z+t*H/2] for b,t in ((-1,-1),(1,-1),(1,1),(-1,1))])
        pieza(n,v,[(0,1,2,3)],m,j,np.array([[0,0],[1,0],[1,1],[0,1]]))
    # El paño simulado fija la profundidad de cada peto y la caída del cinturón.
    v=next(z['v'] for z in P if z['n']=='polo')
    m=v[(abs(v[:,0])<.115)&(v[:,2]>c)&(v[:,2]<h-.035),1]
    F,D=np.percentile(m,[.2,99.8])+[-.018,.017]
    print('Ancho y planos del chaleco',a*2,F,D,c,h)
    n='chaleco'
    if ficha.oficio=='GEO':
        from geo import equipa
        return equipa(P,E,niv,a,F,D,h,c,pieza,caja,hilo,aro,placa,texto)
    # Almohadilla de apoyo sobre los deltoides.
    for g in (-1,1):
        C=q[11 if g<0 else 34]
        hilo(n,[C+[0,t,.008] for t in (-.09,-.05,0,.05,.09)],[.004,.047,.058,.047,.004],'nylon',11 if g<0 else 34,16)
    for s,y in ((-1,F),(1,D)):
        def peto(V):
            x,t,z=V.T
            x*=1-.38*paso(.093,.207,z)-.13*paso(-.123,-.193,z)
            t-=s*.021*(x/a)**2
        caja(n,[0,y-s*.016,(h+c+.054)/2],2*a,h-c-.024,.036,'nylon',3,.015,forma=peto)
        z0=c+.063;al=(h-.143-z0)/4
        for i in range(4):
            w=(2*a-.036)*[.79,.96,1,1][i]
            # Chaflán lateral y filete del borde alto, sin diagonales en el brillo.
            l=np.array([-1,-.95,-.66,-.59,-.34,0,.34,.59,.66,.95,1])
            z=z0+(i+.50)*al-.021*np.clip((abs(l)-.59)/.36,0,1)
            y0=y+s*(.007-.013*l*l)
            borde=np.stack([w*l/2,y0,z],1)
            Q=borde[:,None,:]+[[0,.003*s,-al*.51],[0,-.001*s,al*.51]]
            Q[:,0,0]*=.81 if not i else .989
            placa(n,Q,3,signo=-s)
        for x,z,w,H,k in ([(-.052,h-.072,.139,.043,'policia'),(.071,h-.072,.078,.043,'unidad')]+([(.062,h-.111,.071,.027,'estrellas')] if ficha.capitan else []) if s<0 else [(0,h-.054,.205,.056,'policia'),(0,h-.107,.109,.04,'unidad')]):
            caja(n,[x,y+s*.004,z],w+.006,H+.006,.014,'borde')
            texto(n,x,y+s*.012,z,w,H,k,s)
    for g in (-1,1):
        for i in range(3):
            caja(n,[g*(a-.014),(F+D)/2,c+.082+i*.051],.023,.047,D-F-.046,'cincha',3,.008)
        C=[[g*.108,F+.014,h-.054],[g*.115,F+.036,h+.02],[g*.116,-.061,h+.071],[g*.116,.028,h+.065],[g*.105,D-.038,h+.015],[g*.101,D-.014,h-.056]]
        A=np.array(C)[:,None,:]+[[-.033,0,0],[.033,0,0]]
        pieza(n,*lamina(A,.012,False,-1),'cincha',3)
        caja(n,[g*.117,-.038,h+.069],.082,.025,.121,'nylon',3,.011)
    # Cuello vuelto con puntas a ambos lados de la abertura.
    for g in (-1,1):
        interior=np.array([[g*.009,F-.005,h+.01],[g*.054,-.112,h+.058],[g*.066,-.042,h+.078],[g*.051,.023,h+.075],[0,.055,h+.064]])
        exterior=np.array([[g*.057,F-.01,h-.022],[g*.092,-.123,h+.017],[g*.099,-.044,h+.045],[g*.075,.055,h+.044],[0,.088,h+.029]])
        if getattr(ficha,'solapas_uip',False):
            from recogido_uip import solapas
            interior,exterior=solapas(g,F,h)
        Q=np.stack([interior,.5*(interior+exterior)+[0,-.007,.008],exterior],1)
        if getattr(ficha,'solapas_uip',False):
            Q[:,1]=.5*(interior+exterior)+[0,-.002,.002]
            Q[0,1]+=[g*.010,-.004,.003]
            from recogido_uip import pie_cuello
            pieza('cuello',*lamina(pie_cuello(g,h),.003,False,-g),'boscoso',3)
        pieza('cuello',*lamina(Q,.004,False,-g),'boscoso',3)
        hilo('cuello',exterior,.0016,'cincha',3,5)
    # Remate de tela al borde de la sisa.
    for g in (-1,1):
        C=q[11 if g<0 else 34]
        hilo('chaleco',[C+[g*.03,y,z] for y,z in [(-.09,.008),(-.045,.047),(0,.055),(.045,.047),(.09,.008)]],.004,'borde',11 if g<0 else 34)
    cinturon(E,a,F,D,c,alta,pasos,aro,caja,hilo)
    # El centro de la radio queda 57 mm por debajo de los mandos.
    if ficha.capitan:
        X,Y,Z=.127,F-.018,h-.141
        caja('radio',[X,Y,Z],.052,.112,.036,'guante',3,.007)
        caja('radio',[X,Y-.02,Z+.012],.041,.051,.007,'borde')
        for i in range(5):caja('radio',[X,Y-.025,Z+.023-i*.006],.034,.002,.003,'roce')
        hilo('radio',[[X+.013,Y,Z+.052],[X+.013,Y,Z+.17]],.0033,'borde')
        caja('micro',[X,F+.013,h+.018],.052,.068,.039,'placas',3,.013)
        for i in range(5):caja('micro',[X,F-.008,h+.032-i*.008],.037,.004,.004,'borde')
        t=np.linspace(0,1,65)
        hilo('cable',np.stack([X+.012+.04*np.sin(pi*t)+.002*np.cos(80*t),F-.01-.022*t+.002*np.sin(80*t),h-.004-.122*t],1),.003,'guante')
    # Casquetes curvados en torno al eje largo del miembro. El borde interior
    # de la articulación queda libre, las cinchas siguen al segmento distal.
    def concha(j,C,w,H,d,giro,m='placas',n='rodilleras',b=.017):
        def bombeo(v):
            x,y,z=v.T
            y+=b*((2*x/w)**2+.48*(2*z/H)**2)
            x*=1-.29*(2*z/H)**4
            z*=1-.12*(2*x/w)**4
        caja(n,C,w,H,d,m,j,min(.020,d*.45),giro,bombeo)
    for s,g in ((0,-1),(23,1)):
        j=11+s;B,K,M=q[j:j+3];L,T,A=q[6+s:9+s]
        def entre(b,k,t):return b*(1-t)+k*t
        def fuera(C,giro,r):return C+np.array([np.sin(giro),-np.cos(giro),0])*r
        # Dos escamas con descenso continuo, filete perimetral y solape.
        for i in range(2):
            t=np.linspace(-1,1,13 if alta else 7)[:,None]
            l=np.linspace(0,1,6 if alta else 4)[None,:]
            ang=(-.33+i*.94)+l*1.22
            R=.081-i*.008-.021*t*t
            x=g*(R*np.sin(ang)-.004)
            y=(.105-.011*i)*t+0*l
            z=R*np.cos(ang)-.047*t**2-.01*i-.012
            Q=B+np.stack([x,y,z],2)
            pieza('chaleco',*lamina(Q,.008,False,-g),'placas',j)
            perfil=np.vstack([Q[0],Q[1:,-1],Q[-1,-2::-1]])
            hilo('chaleco',perfil,.0038,'borde',j)
        if g>0:
            C=entre(B,K,.377)+[.056,0,0]
            caja('parche',C,.009,.057,.086,'nylon',j)
            for dz,H,m in [(0,.025,'amarillo'),(-.019,.013,'rojo'),(.019,.013,'rojo')]:
                caja('parche',C+[.006,0,dz],.004,H,.078,m,j,.001)
        elif ficha.capitan:aro('parche',entre(B,K,.413),.068,.073,.064,'fluor',j)
        for t in (.72,):aro('rodilleras',entre(B,K,t),.062,.065,.038,'cincha',j)
        # Forro elástico continuo bajo la cazoleta, sin hueco al levantar el codo.
        for hueso,C in [(j,entre(B,K,.87)),(j+1,entre(K,M,.14))]:
            hilo('rodilleras',[C+(K-C)*f for f in (-.96,.14,1,1.9,2.25)],[.044,.052,.054,.043,.012],'boscoso',hueso,16)
        # Recubrimiento fino curvado sobre la base cosida.
        def panel(C,an,alto,angulo,hueso,ancho_abajo=1.,flecha=.012,desvio=(0,0),m='laminado'):
            x=np.array([-1,-.90,-.54,0,.54,.90,1])[:,None]
            z=np.array([-.5,.5])[None,:]
            co,si=np.cos(angulo),np.sin(angulo)
            U=x*an*.5*(1+(ancho_abajo-1)*(.5-z))
            V=flecha*x*x
            Z=z*alto*(1-.12*(abs(x)>.95))
            Q=C+np.stack([U*co-V*si+desvio[0]*Z,U*si+V*co+desvio[1]*Z,Z],2)
            placa('rodilleras',Q,hueso,m,.004)
        def cazoleta(C,rx,rz,angulo,hueso):
            N=(16 if alta else 12 if not lejos else 8) if ligera else 24 if alta else 16
            t=np.arange(N)*2*pi/N
            co,si=np.cos(angulo),np.sin(angulo)
            def anillo(r,d):
                X=rx*r*np.sin(t)
                return C+np.stack([X*co+d*si,X*si-d*co,rz*r*np.cos(t)],1)
            perfiles=[(.09,.018),(.48,.015),(.75,.010),(.83,.006),(.88,.001),(.93,.001),(.96,-.001),(1,-.007),(.99,-.012)]
            if ligera:perfiles=[perfiles[k] for k in (0,2,4,7,8)]
            v=np.vstack([anillo(*p) for p in perfiles])
            f=[(k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i) for k in range(len(perfiles)-1) for i in range(N)]
            f+=[tuple(range(N-1,-1,-1)),tuple(range(len(v)-N,len(v)))]
            pieza('rodilleras',v,f,'placas',hueso)
            if ligera:
                if not lejos:
                    # Filete de dos hileras en vez de un tubo macizo.
                    v=np.vstack([anillo(.88,.002),anillo(.98,-.002)])
                    pieza('rodilleras',v,[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)],'roce',hueso)
                return
            for r,d,m,radio in ((.93,.001,'roce',.0012),(.995,-.007,'borde',.003)):
                a0=anillo(r,d)
                hilo('rodilleras',np.vstack([a0,a0[:1]]),radio,m,hueso,5)
        giro=g*1.86
        cazoleta(fuera(K,giro,.058),.056,.059,giro,j+1)
        for t in (.32,.84):aro('rodilleras',entre(K,M,t),.059-.012*t,.061-.012*t,.03,'cincha',j+1)
        giro=g*.93
        C=fuera(entre(K,M,.59),giro,.055)
        desvio=((K[0]-M[0])/(K[2]-M[2])+g*.03,(K[1]-M[1])/(K[2]-M[2])-.033)
        panel(C,.106,.166,giro,j+1,.78,.021,desvio,'nylon')
        panel(fuera(C,giro,.005),.096,.154,giro,j+1,.78,.018,desvio,'placas')
        if alta:
            for a0 in (-.03,.03):
                hilo('rodilleras',[fuera(C,giro,.006)+[a0*np.cos(giro)+desvio[0]*z,a0*np.sin(giro)+desvio[1]*z,z] for z in (-.064,.065)],.0016,'roce',j+1,5)
        e=u(K-M)
        hilo('puno',[M+t*e for t in (-.016,-.009,.008,.038,.061,.079)],
             [.030,.036,.043,.045,.049,.043],'guante',j+1,pasos)
        # Cuatro escamas planas sobre un respaldo único.
        giro=g*.52
        for t in (.235,.601):
            aro('rodilleras',entre(L,T,t)+[0,-.004,0],.097-.025*t,.11-.042*t,.04,'cincha',6+s)
        C=fuera(entre(L,T,.421),giro,.099)
        desvio=((L[0]-T[0])/(L[2]-T[2])+g*.055,(L[1]-T[1])/(L[2]-T[2])-.087)
        panel(C,.137,.24,giro,6+s,.88,.015,desvio,'nylon')
        for i in range(4):
            dz=(i-1.5)*.056
            centro=fuera(C,giro,.007)+[dz*desvio[0],dz*desvio[1],dz]
            panel(centro,.107+i*.005,.054,giro,6+s,.993,.011,desvio)
        for t in (.10,.335,.65):
            aro('rodilleras',entre(T,A,t)+[0,.004,0],.077-.023*t,.081-.022*t,.04,'cincha',7+s)
        panel(T+[0,-.079,.001],.144,.158,0,7+s,.96,.027,(0,0),'nylon')
        cazoleta(T+[0,-.089,.004],.065,.066,0,7+s)
        C=entre(T,A,.437)+[0,-.079,0]
        desvio=((T[0]-A[0])/(T[2]-A[2]),(T[1]-A[1])/(T[2]-A[2])-.044)
        panel(C,.14,.262,0,7+s,.74,.032,desvio,'nylon')
        panel(C+[0,-.006,0],.131,.246,0,7+s,.73,.027,desvio,'placas')
        for lado in (-1,1):
            carril=np.array([[lado*(.041+.043*z)+desvio[0]*z,-.004+desvio[1]*z,z] for z in (-.102,0,.105)])
            hilo('rodilleras',carril+C,.0019,'borde',7+s)
            if alta:
                for z in (.097,-.094):
                    X=C+[lado*(.04+.04*z)+desvio[0]*z,-.006+desvio[1]*z,z]
                    hilo('rodilleras',[X,X+[0,-.003,0]],.0033,'roce',7+s)
        for z in (.206,.23):aro('rodilleras',[A[0],A[1],z],.061,.068,.025,'guante',7+s)
    # Calota, babero y pantalla, con eje independiente del casco.
    n='casco';e=np.linspace(-pi,pi,pasos*2+1)[:,None]
    t=np.linspace(0,pi/2-.012,pasos//2)[None,:]
    al=.038-.077*paso(.96,-.01,np.cos(e))
    rho=np.cos(t)**.86
    V=np.stack([.116*rho*np.sin(e),-.043-.14*rho*np.cos(e),oz+al+(.131-al)*np.sin(t)],2)
    f=rejilla(*V.shape[:2]);f=[a[::-1] for a in f]
    f.append(tuple(range(V.shape[1]-1,V.size//3,V.shape[1])))
    pieza(n,V.reshape(-1,3),f,'casquete',5)
    hilo(n,V[:,0],.0045,'borde',5)
    e=np.linspace(1.34,2*pi-1.34,pasos)[:,None]
    t=np.linspace(0,1,5)[None,:]
    Q=np.stack([(.106+.009*t)*np.sin(e),-.029+.049*t-(.128+.013*t)*np.cos(e),oz-.028-.082*t+.024*t*np.cos(e)+.004*t*np.sin(7*e)],2)
    from recogido_uip import recogido,cubrenuca
    if recogido(ficha) or getattr(ficha,'cubrenuca_uip',False):Q=cubrenuca(e,t,oz)
    pieza(n,*lamina(Q,.004,False,-1),'nylon',5)
    hilo(n,Q[:,-1],.004,'borde',5)
    for g in (-1,1):
        for r,x,m in [(.026,.109,'borde'),(.019,.122,'acero'),(.012,.128,'placas')]:
            hilo(n,[[g*x,-.043,oz+.038],[g*(x+.009),-.043,oz+.038]],r,m,5,pasos)
        C=np.array([[g*.093,-.055,oz],[g*.081,-.081,oz-.072],[g*.042,-.13,oz-.117],[0,-.139,oz-.122]])
        pieza(n,*lamina(C[:,None]+[[0,-.012,0],[0,.012,0]],.004),'guante',5)
    # Cierre bajo la barbilla.
    caja('casco',[0,-.139,oz-.122],.047,.015,.022,'borde',5)
    E['bisagra']=np.array([0,-.043,oz+.038])
    n='visera'
    e=np.linspace(-pi/2,pi/2,pasos+1)[:,None];t=np.linspace(0,1,4)[None,:]
    Q=np.stack([(.121+.003*t)*np.sin(e),-(.16+.032*t)*np.cos(e),t*(-.065-.085*np.cos(e)**.52)+0*e],2)+E['bisagra']
    pieza(n,Q.reshape(-1,3),rejilla(*Q.shape[:2]),'cristal',5)
    marco=Q[:,0,None,:]+[[0,0,-.007],[0,0,.006]]
    pieza(n,*lamina(marco,.002),'acero',5)
    hilo(n,Q[:,0]+[0,0,-.007],.0018,'borde',5)
    for i in (0,-1):hilo(n,Q[i],.002,'acero',5)
    hilo(n,np.vstack([Q[0],Q[1:,-1],Q[-1,-2::-1]]),.0014,'canto',5)
    if not ficha.escudo:return
    # Marco en coordenadas del asa. La dirección del antebrazo va hacia -X.
    n='escudo'
    E['asa']=q[36]+[-.031,-.04,-.071]
    # Tablero y vinilo se generan en coordenadas locales en separables.
    hilo(n,[[0,-.12,-.094],[0,-.019,-.082],[0,0,-.065],[0,0,.065],[0,-.019,.082],[0,-.12,.094]],.016,'guante',35,12)
    for signo in (-1,1):
        caja(n,[0,-.126,signo*.09],.051,.051,.041,'guante',35)
    # Bordes remachados de la abrazadera, con apoyo acolchado hacia el codo.
    # Entre 98 y 132 mm del asa pasa el protector al flexionar sin enganchar el codo.
    X=.115
    for g in (-1,1):
        caja(n,[X,-.123,.002+g*.098],.056,.049,.043,'guante',35)
    C=np.array([[X,-.125,-.096],[X,.038,-.094],[X,.109,-.092],[X,.137,-.078],[X,.146,-.054],[X,.146,-.017],[X,.135,.034],[X,.113,.074],[X,.086,.093],[X,-.124,.100]])
    pieza(n,*lamina(C[:,None]+[[-.017,0,0],[.017,0,0]],.006),'cincha',35)
    for g in (-1,1):hilo(n,C+[g*.016,0,0],.0024,'borde',35,5)
    caja(n,[X,-.047,-.099],.038,.013,.028,'roce',35)
    caja(n,[X,-.047,-.105],.032,.009,.021,'cincha',35)

def separables(glb,ap,pri,E,tam,G,R,q,esquinas,cuat):
    campamento.separables(glb,ap,pri,E,tam,G,R,q,esquinas,cuat)
    j=glb.j
    for nombre,h,clave in [('visera',5,'bisagra'),('escudo',35,'asa')]:
        if nombre not in ap:continue
        pos=G@E[clave]
        rot=np.eye(3) if h==5 else np.array([[0,0,-1],[0,1,0],[1,0,0.]])
        rr=G@R[h]
        pr=[]
        if nombre=='escudo':
            from escudo_talla import geometria
            for mat,(v,n,uv,t) in geometria(tam).items():
                at={k:glb.dato(a.astype('f'),tipo,34962,k=='POSITION') for k,a,tipo in
                    [('POSITION',v,'VEC3'),('NORMAL',n,'VEC3'),('TEXCOORD_0',uv,'VEC2')]}
                pr.append(dict(attributes=at,indices=glb.dato(t.ravel().astype('H'),'SCALAR',34963),
                               material=glb.material(mat,tam),extras=dict(nombre=nombre)))
        for mat,partes in ap[nombre].items():
            V=[];N=[];T=[];U=[];k=0
            for z in partes:
                i,n,uv,t=esquinas(z)
                v=z['v'][i]
                V.append(v-E[clave] if h==5 else v)
                N.append(n);T.append(t+k);U.append(uv);k+=len(v)
            def dato(x,tipo='VEC3',lim=False):return glb.dato(np.asarray(x,'f'),tipo,34962,lim)
            uv=np.concatenate(U)
            at=dict(POSITION=dato(np.concatenate(V)@G.T@rot,lim=True),NORMAL=dato(np.concatenate(N)@G.T@rot),TEXCOORD_0=dato(np.c_[uv[:,0],1-uv[:,1]],'VEC2'))
            pr.append(dict(attributes=at,indices=glb.dato(np.concatenate(T).ravel().astype('I' if k>65535 else 'H'),'SCALAR',34963),material=glb.material(mat,tam),extras=dict(nombre=nombre)))
        m=np.eye(4);m[:3,:3]=rot;m[:3,3]=pos
        extra=dict(hueso=h,reposo=m.tolist())
        if h==5:extra.update(anguloAbierta=-96,abierta=ficha.capitan)
        j['nodes'][2+h].setdefault('children',[]).append(len(j['nodes']))
        j['nodes'].append(dict(name=nombre,mesh=len(j['meshes']),rotation=cuat((rr.T@rot)[None])[0].tolist(),translation=(rr.T@(pos-G@q[h])).tolist(),extras=extra))
        j['meshes'].append(dict(name=nombre,primitives=pr))

def finaliza(j):
    j['scenes'][0]['extras'].update(servicio='UIP')
    for m in j['materials']:
        if m['name']=='tablero':m['alphaMode']='BLEND'
    for m in j['materials']:
        if m['name']=='policia':m['doubleSided']=False
        if m['name'] in ('cristal','canto'):
            m['alphaMode']='BLEND'
            m['pbrMetallicRoughness']['baseColorFactor'][3]=.061 if m['name']=='cristal' else .65
    for i,n in enumerate(j['nodes']):
        if n['name']=='casco':n.pop('scale',None)
        if n['name']=='porra' and 'mesh' in n:
            n['children']=[len(j['nodes'])]
            j['nodes'].append(dict(name='defensa',mesh=n.pop('mesh'),extras=n['extras']))
            j['meshes'][j['nodes'][-1]['mesh']]['name']='defensa'

def reposo_escudo(j,an):
    """Mantiene la presa calculada por el visor al reproducir el GLB fuera del juego."""
    import json
    from fichero import SAL
    from pathlib import Path
    if getattr(ficha,'fila_uip',False) and not Path(SAL+'apoyo.json').is_file():return
    with open(SAL+'apoyo.json') as f:apoyo=json.load(f)
    nodo=next(o for o in j['nodes'] if o['name']=='escudo')
    nodo.update(translation=apoyo['p'],rotation=apoyo['r'])
    for nombre,(t,lista,pesos) in an.items():
        if nombre in ('manos_a_la_espalda','firme_espalda'):continue
        for giros in lista:giros[34:52]=apoyo['q']
    # Referencia mundial para quien lee el anclaje sin reproducir el clip.
    from mathutils import Matrix,Quaternion
    padres={i:k for k,o in enumerate(j['nodes']) for i in o.get('children',[])}
    primera=an['reposo'][1][0]
    def mundo(i):
        n=j['nodes'][i]
        x,y,z,w=primera[i-2] if 2<=i<56 else n.get('rotation',[0,0,0,1])
        m=Matrix.Translation(n.get('translation',[0,0,0]))@Quaternion((w,x,y,z)).to_matrix().to_4x4()
        return mundo(padres[i])@m if i in padres else m
    nodo['extras']['reposo']=np.array(mundo(j['nodes'].index(nodo))).tolist()

def cejas(z,niv):
    # Conservar la línea y el extremo de cada pelo al reducir, sin soldar hebras.
    v=z['v'].reshape(-1,3,3,3)
    paso_={'LOD0':1,'LOD1':2,'LOD2':5}[niv]
    v=v[::paso_].copy()
    centro=v.mean(2,keepdims=True)
    v=centro+(v-centro)*(.62 if paso_==1 else .78)
    v=v.reshape(-1,3)
    caras=np.array([[0,2,5,3],[3,5,8,6]])
    f=(np.arange(len(v)//9)[:,None,None]*9+caras).reshape(-1,4)
    indices=(np.arange(0,len(z['v']),9*paso_)[:,None]+np.arange(9)).ravel()
    return dict(z,v=v,f=f,w=z['w'][indices],D=z['D'][indices],nor=None,NV=None,uv=None)


def cinturon(E,a,F,D,c,alta,pasos,aro,caja,hilo):
    # Cinturón, fijaciones y fundas.
    n='cinturon';rx=a+.009;ry=(D-F)/2-.015;cy=(D+F)/2-.014
    aro(n,[0,cy,c],rx,ry,.061,'nylon',0,.009)
    caja(n,[0,cy-ry-.012,c],.091,.066,.017,'borde',0)
    caja(n,[0,cy-ry-.023,c],.062,.047,.009,'placas',0)
    for g in (-1,1):
        for i in (.37,.81,1.56,2.4):
            caja(n,[g*(rx+.012)*np.sin(i),cy-(ry+.012)*np.cos(i),c],.022,.069,.009,'cincha',0,.003,g*i)
    for g in (-1,1):
        x=g*(rx+.013);y=cy+.017
        if g<0:
            E['sitio_funda']=np.array([x,y,c])
            caja('funda',[x,y,c-.073],.062,.177,.113,'nylon',0,.024)
            caja('funda',[x-.021,y,c-.038],.038,.108,.122,'guante',0,.015)
            caja('pistola',[x,y+.035,c+.026],.037,.057,.118,'borde',0,.013)
        elif ficha.oficio!="GEO":
            y+=.077
            E['sitio_porra']=np.array([x,y,c-.046])
            aro('porra_funda',[x,y,c-.004],.022,.022,.063,'nylon',0)
            hilo('porra',[[x,y,c+z] for z in (-.417,-.412,-.053,-.05,-.042,-.04,.086,.092)],[.012,.016,.016,.026,.026,.017,.017,.014],'guante',0,16)
            if alta:
                for z in np.arange(.0,.088,.009):hilo('porra',[[x,y,c+z],[x,y,c+z+.003]],.018,'borde',0)
    for g in (-1,1):
        x=.109+g*.006;y=cy-ry*.86-.019
        t=np.linspace(0,2*pi,pasos)
        hilo('grilletes',np.stack([x+.022*np.sin(t),y+.008*g*np.sin(t)+.0035*g,c-.052+.026*np.cos(t)],1),.0032,'acero',0)
        caja('grilletes',[x,y,c-.024],.013,.028,.009,'acero',0)
    caja('grilletes',[.111,y,c+.007],.019,.042,.022,'guante',0)
