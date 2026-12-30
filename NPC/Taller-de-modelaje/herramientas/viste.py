"""Agente completa: cuerpo, cabeza, uniforme y equipo como lista de piezas con material, UV y pesos."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from piel import *;import melena as ML;import uniforme as UN;from uniforme import *;from botas import bota
from fichero import ficha
SUAP=getattr(ficha,"suap",False)
ALZA=.020
CURVAS={};SITIO={}
def cabeza(x,pv,fp,pinta_piel=True):
    from peinado import peina
    ML.CP=ML.GOMA=np.zeros(3)
    oz=x[OJOS['l'],2].mean()
    anteriores=piezas[:];piezas.clear()
    peina(x,oz)
    for z in piezas:
        if z['n'] not in ('cejas','barba'):z['n']='pelo_'+z['n']
    piezas[:0]=anteriores
    ft=[FT[i] for i in np.where(G=='body')[0]]
    k5=[i for i,a in enumerate(fs) if W[a][:,[4,5]].sum()>.6];ca=[i for i in k5 if VT[ft[i]][:,0].min()>=CAJA[0]];de=[i for i in k5 if VT[ft[i]][:,0].min()<CAJA[0]]
    br=[i for i,a in enumerate(fs) if W[a][:,[*range(12,29),*range(35,52)]].sum()+.8*W[a][:,[11,34]].sum()>1.4 and np.mean([(x[a,2]-ML.MANGA).mean()])<0]
    for n,sel,m in(('piel',ca,'cabeza'),('boca',de,'cuerpo'),('brazos',br,'cuerpo')):
        uu=VT[np.concatenate([ft[i] for i in sel])];us=np.unique(np.concatenate([fs[i] for i in sel]));mp=-np.ones(len(x),int);mp[us]=np.arange(len(us));xs_=x.copy()
        if n=='brazos':      # dentro de la manga el brazo adelgaza: al moverse no asoma
            for s_ in(0,23):
                A_,B_=ML.EJES[11+s_],ML.EJES[12+s_];e_=u(B_-A_);k_=us[x[us,0]*(1 if s_ else -1)>0];r_=x[k_]-A_;ax=(r_@e_)[:,None]*e_;f_=paso(ML.MANGA-.030,ML.MANGA-.004,x[k_,2])*.30;xs_[k_]=A_+ax+(r_-ax)*(1-f_)[:,None]
        pon(n,xs_[us],[mp[fs[i]] for i in sel],m,uv_cabeza(uu) if m=='cabeza' else uu);piezas[-1]['w']=W[us];piezas[-1]['sub']=1;piezas[-1]['idx']=us
    for n,ru in(('ojos','eyes/high-poly/high-poly'),('pestanas','eyelashes/eyelashes02/eyelashes02')):a,f,t=complemento(U+ru+'.mhclo',x);pon(n,a,f,n,t,hueso=5)
    for n,ru in(('dientes','teeth/teeth_base/teeth_base'),('lengua','tongue/tongue01/tongue01')):a,f,t=complemento(U+ru+'.mhclo',x);pon(n,a,f,n,t,hueso=5)
ML.MANGA=1.30
def lado_de(S,th,z,yc):
    d=np.array([np.sin(th),-np.cos(th),0]);h=S.rayo(np.array([0,yc,z])+d*.45,-d)[0];return (np.hypot(h[0],h[1]-yc) if h is not None else np.nan)
def uniforme(x,q,x0):
    if getattr(ficha,'militar',False):
        from campamento import equipa
        return equipa(x,q,x0)
    zp=np.load(SAL+'polo.npz');fp=pickle.load(open(SAL+'polo.pkl','rb'));zq=np.load(SAL+'pantalon.npz');fq=pickle.load(open(SAL+'pantalon.pkl','rb'));pv=zp['v'].copy();qv=zq['v'];wp,wq=zp['w'],zq['w'];cin=float(zq['CIN']);ap=zp['a'];L=lazos(pv,fp);bz=lambda l:pv[l,2].mean()
    from liso import liso
    pv=liso(pv,fp,altura=q[11,2]-.125)
    apoyo=Sup(np.load(SAL+'maniqui.npy'),fs)
    for _ in range(4):
        d,h,nn=apoyo.dist(pv);k=(d<.0017)&(d>-.018)&(pv[:,2]>cin+.015)
        pv[k]=h[k]+nn[k]*.0018
    print('Apoyo del polo',int((apoyo.dist(pv)[0]<0).sum()))
    # El bajo apoya en el empeine y el talón, con holgura para las arrugas.
    qv=qv.copy()
    t=paso(.25,.035,qv[:,2])
    qv[:,2]=np.maximum(qv[:,2]+.057*t,.104)
    for lado in (-1,1):
        tob=q[8 if lado<0 else 31]
        i=qv[:,0]*lado>0
        qv[i,:2]=tob[:2]+(qv[i,:2]-tob[:2])*(1-.092*t[i,None])
    # El vuelo del polo descansa sobre el cinturón; lo que va metido por dentro se quita.
    zb=cin+.055;lib=ap[:,2]>cin-.040;lo=np.percentile(pv[(ap[:,2]>cin+.004)&(pv[:,2]<zb),2],.5);k=(zb-(cin-.003))/(zb-lo);bajo=pv[:,2]<zb;pv[bajo,2]=zb-(zb-pv[bajo,2])*k;print('vuelo',lo,k)
    F1=[a for a in fp if lib[list(a)].all()];Sq=Sup(qv,fq);Sp=Sup(pv,F1)
    pon('polo',pv,F1,'pique',caja_uv(pv,F1,.05,ap));piezas[-1]['w']=wp;pon('pantalon',qv,fq,'sarga',caja_uv(qv,fq,.05,zq['a']));piezas[-1]['w']=wq
    
    # Lo metido por dentro se mete de verdad: así el borde cortado no se ve nunca.
    met=ap[:,2]<cin+.004;c0=qv[(qv[:,2]>cin-.03)].mean(0);v_=pv[met]-c0;v_[:,2]=0;d_=u(v_);rq=np.array([(lambda h:np.hypot(*(h-c0)[:2]) if h is not None else .12)(Sq.rayo(np.array([c0[0],c0[1],cin-.012])+a*.45,-a)[0]) for a in d_]);pv[met,:2]=c0[:2]+d_[:,:2]*(rq-.004)[:,None];pv[met,2]=np.minimum(pv[met,2],cin-.002+(ap[met,2]-cin)*.8);Sp=Sup(pv,F1);piezas[0]['v']=pv
    # --- Puños
    ML.EJES=q;mang=sorted(L,key=lambda l:-abs(pv[l,0].mean()))[:2];ML.MANGA=np.mean([pv[l,2].mean() for l in mang])+.035
    for l in mang:
        p=alisa_lazo(remuestrea(pv[l],72),8);c=p.mean(0);s=np.sign(c[0]);e=u(q[34 if s>0 else 11]-q[35 if s>0 else 12]);Q=[]
        for h in(-.003,.003,.009,.016,.022,.024):
            r_=p+e*h;hh,nn,_=Sp.cerca(r_);o=u((r_-c)-((r_-c)@e)[:,None]*e);g=((hh-r_)*o).sum(1,keepdims=True);Q.append(r_+o*np.clip(g+.0017,.0008,.005) if h>.002 else r_+o*.0012)
        Q=np.stack(Q,1);V,f=lamina(Q,.0014,True,1);n_=np.cross(Q[1,0]-Q[0,0],Q[0,1]-Q[0,0])@(Q[0,0]-c)
        if n_<0:V,f=lamina(Q,.0014,True,-1)
        pon('puno',V,f,'canale',caja_uv(V,f,.05),ref='tela');dd_=((pv[:,None,:]-p[None,::3])**2).sum(2);jj=dd_.argmin(1);tapa=(wp[:,[11,12,34,35]].sum(1)>.6)&(dd_.min(1)<.034**2)&(((pv-p[::3][jj])@e)<.0205);F1[:]=[a for a in F1 if not tapa[list(a)].all()];piezas[0]['f']=F1;piezas[0]['uv']=caja_uv(pv,F1,.05,ap);costura('pespunte_puno',Sup(V,f),[np.concatenate([Q[:,4],Q[:1,4]])+0],'hilo')
    # --- Cuello
    l=max(L,key=bz);p=alisa_lazo(remuestrea(pv[l],96),10);i0=np.argmin(p[:,1]+.0*np.abs(p[:,0]));p=np.roll(p,-i0,0);p=p if p[24,0]>0 else np.roll(p[::-1],1,0);c=p.mean(0);n=len(p);s=np.arange(n)/n;fr=np.minimum(s,1-s)*2      # 0 delante, 1 detrás
    Sx=Sup(x,[a for a in fs if W[a][:,4:6].sum()+W[a][:,[3,10,33]].sum()>2]);sel=np.arange(2,n-1);p=p[sel];fr=fr[sel];o=u((p-c)*[1,1,0]);z=np.array([0,0,1.]);alt=np.interp(fr,[0,.10,.4,1],[.010,.017,.026,.030])[:,None];lar=np.interp(fr,[0,.05,.20,.5,1],[.056,.053,.040,.035,.033])[:,None];Q=[p-z*.004+o*.001,p+z*alt*.5-o*.001,p+z*alt-o*.0015];dn=Sx.dist(Q[2])[0][:,None];meter=np.clip(dn-.007,0,.016)*paso(.0,.18,fr)[:,None];Q[1]=Q[1]-o*meter*.45;Q[2]=Q[2]-o*meter*.9;sal=u(o*.62-z*.80+np.stack([0*fr,-.55*np.exp(-(fr/.10)**2),-.25*np.exp(-(fr/.12)**2)],1));top=Q[-1]
    Q+=[top+z*.0016+o*.003]
    for t in(.12,.35,.6,.8,.95,1.):Q.append(top+o*.0050+sal*lar*t)
    Q=np.stack(Q,1)
    for k_ in range(3):
        b=Q.reshape(-1,3);d,h,nn=Sx.dist(b);m=(d<.0035)&(np.abs(d)<.03);b[m]=(h+nn*.0036)[m];Q=b.reshape(Q.shape)
    b=Q[:,4:].reshape(-1,3);d,h,nn=Sp.dist(b);m=d<.0030;b[m]=(h+nn*.0030)[m];Q[:,4:]=b.reshape(Q[:,4:].shape)
    for _ in range(3):Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    V,f=lamina(Q,.0016);ii=len(sel)//2*Q.shape[1]+7
    if (V[ii]-V[ii+Q.shape[0]*Q.shape[1]])@o[len(sel)//2]<0:V,f=lamina(Q,.0016,False,-1)
    pon('cuello',V,f,'pino',caja_uv(V,f,.05),ref='tela');Sc=Sup(V,f);bor=Q[:,-2]*.6+Q[:,-3]*.4;costura('pespunte_cuello',Sc,[np.concatenate([Q[2:3,5],bor[2:-2],Q[-3:-2,5]])],'hilo')
    V,f=tubo(bor+o*.002,.00165,7);pon('cuello',V,f,'vivo',ref='tela')
    # --- Tapeta con botones
    zf=p[:,2].min()-.002;yy=p[:,1].min();lt=.102;Q=proyecta(Sp,(0,yy,zf-lt/2),(0,1,0),(0,0,1),.030,lt,7,26,.0012,k=5);V,f=lamina(Q,.0018,False,1)
    if (V[80]-V[80+182])[1]>0:V,f=lamina(Q,.0018,False,-1)
    pon('tapeta',V,f,'pino',caja_uv(V,f,.05),ref='tela');St=Sup(V,f);costura('pespunte_tapeta',St,[Q[1,:-1],Q[-2,:-1],Q[1:-1,1],Q[1:-1,4]],'hilo')
    for a in(.012,.049,.086):h=Q[3,round(25*(1-a/lt))];V,f=disco(h+[0,-.0017,0],np.array([0,-1.,0]),.0052,.0022);pon('boton',V,f,'boton',ref='tela')
    # --- Costuras de sisa y hombro
    for s_ in(-1,1):
        h=q[34 if s_>0 else 11];nx=u([s_,0,.22]);costura('sisa',Sp,corte(pv,F1,h+[s_*.004,0,0],nx,lambda c:s_*c.x>.10 and c.z>h[2]-.16),'hilo')
    # --- Emblemas
    def emblema(n,c,d,w,h,nx,ny,caja,Sup_=Sp,k=3,arr=(0,0,1),mat='bordado',sale=.0011):
        Q=proyecta(Sup_,c,d,arr,w,h,nx,ny,sale,k=k);f=rejilla(nx,ny);a=np.cross(Q[1,0]-Q[0,0],Q[0,1]-Q[0,0])@np.asarray(d);f=f if a<0 else [t[::-1] for t in f];pon(n,Q.reshape(-1,3),f,mat,uvr(nx,ny,caja,f),ref='tela')
    alto=q[11,2]-.063
    if SUAP:
        emblema('rotulo_pecho',(.087,-.15,alto-.013),(0,1,0),.098,.037,26,12,(0,0,800,300),sale=.0036)
        emblema('rotulo_espalda',(0,.10,alto-.035),(0,-1,0),.211,.209,35,38,(842,0,2042,1200),sale=.0038)
        A,B=q[34:36]
        emblema('escudo_manga',A+(B-A)*.29+[.05,0,0],(-1,.07,0),.057,.039,16,12,(0,400,780,930),arr=u(A-B),k=4,sale=.0034)
    else:
        emblema('rotulo_pecho',(-.082,-.15,alto),(0,1,0),.094,.042,26,12,(5,24,660,260),sale=.0032)
        emblema('placa',(.085,-.15,alto),(0,1,0),.055,.065,14,16,(1370,110,1930,810),sale=.0032)
        emblema('rotulo_espalda',(0,.10,alto+.012),(0,-1,0),.226,.095,40,18,(20,300,1130,757),sale=.0036)
        for s_ in (1,):
            A,B=q[34 if s_>0 else 11],q[35 if s_>0 else 12];c=A+(B-A)*.22;c=c+[s_*.05,0,0];emblema('escudo_manga',c,(-s_,.12,0.),.056,.035,16,12,(60,905,760,1365),arr=u(A-B),k=4,sale=.0032)
        for linea in corte(pv,F1,(0,0,alto-.046),(0,0,1),lambda c:abs(c.x)<abs(q[11,0])):
            if len(linea)>3:
                h,nn,_=Sp.cerca(np.asarray(linea));v_,f_=tubo(h+nn*.0008,.0011,5);pon('union',v_,f_,'hilo',ref='tela')
    # --- Cinturón
    yc=qv[(qv[:,2]>cin-.03),1].mean();nt=144;th=np.linspace(-pi,pi,nt,endpoint=False);z0,z1=cin-.043,cin+.003;R=np.array([[lado_de(Sq,t,z_,yc) for z_ in np.linspace(z0,min(z1,cin-.003),4)] for t in th]);R=np.where(np.isfinite(R),R,np.nanmedian(R));A=np.stack([R[:,:2].max(1),R[:,2:].max(1)],1)
    for _ in range(14):A=np.maximum((np.roll(A,1,0)+2*A+np.roll(A,-1,0))/4,A*.999-.0004) if _<10 else (np.roll(A,1,0)+2*A+np.roll(A,-1,0))/4
    rr=lambda t,z_:np.interp(t,np.r_[th,pi],np.r_[A[:,0],A[0,0]])*(1-(z_-z0)/(z1-z0))+np.interp(t,np.r_[th,pi],np.r_[A[:,1],A[0,1]])*(z_-z0)/(z1-z0);pt=lambda t,z_,e=0.:np.array([np.sin(t)*(rr(t,z_)+.0025+e),yc-np.cos(t)*(rr(t,z_)+.0025+e),z_]);nor=lambda t:u((pt(t+.03,cin-.02)-pt(t-.03,cin-.02))[[1,0,2]]*[-1,1,1])*(1)
    def norm(t):n_=nor(t);return n_ if n_@np.array([np.sin(t),-np.cos(t),0])>0 else -n_
    pf=[(0,0),(.0012,.0012),(.012,.0016),(.023,.0018),(.034,.0016),(.0448,.0012),(.046,0)];Q=np.array([[pt(t,z0+a,b) for a,b in pf] for t in th]);V,f=lamina(Q,.0036,True,1)
    if (V[3]-V[3+nt*7])@(Q[0,3]-[0,yc,Q[0,3,2]])<0:V,f=lamina(Q,.0036,True,-1)
    uvc=caja_uv(V,f,.03);pon('cinturon',V,f,'nailon',uvc,hueso=0);Sb=Sup(V,f);costura('pespunte_cinturon',Sb,[np.concatenate([Q[:,1],Q[:1,1]])+[0,0,.003],np.concatenate([Q[:,5],Q[:1,5]])-[0,0,.003]],'hilo');piezas[-1]['hueso']=0
    def marco(t):n_=norm(t);return np.stack([u(np.cross([0,0,1.],-n_)),-n_,[0,0,1.]],1)     # x tangente, -y hacia fuera
    def en(t,z_,e,v):return v@marco(t).T+pt(t,z_,.004+e)
    V,f=bloque(.058,.050,.0125,.004);pon('hebilla',en(0,cin-.020,.0045,V),f,'plastico',hueso=0)
    for a in(-.020,.020):V,f=bloque(.0055,.036,.004,.0015);pon('hebilla',en(0,cin-.020,.0115,V+[a,0,0]),f,'plastico',hueso=0)
    V,f=bloque(.020,.026,.003,.0012);pon('hebilla',en(0,cin-.020,.0112,V),f,'plastico2',hueso=0)
    for t in(-.62,.62,-2.35,2.35,3.14):V,f=bloque(.013,.056,.0035,.0012);pon('trabilla',en(t,cin-.020,.0018,V),f,'sarga',caja_uv(V,f,.05),hueso=0)
    # Funda de grilletes, porra extensible, guantes y radio
    if SUAP:
        SITIO['porra']=np.zeros(3)
    else:
        def bolsa(n,t,w,h,g,baja=.010,mat='cuero2'):
            V,f=bloque(w,h,g,.008);V[:,1]*=1+.12*(V[:,2]/h);pon(n,en(t,cin-.020-baja,g/2+.001,V),f,mat,caja_uv(V,f,.04),hueso=0);V,f=bloque(w*1.05,h*.46,g*.30,.004);V=V+[0,-g*.52,h*.29];pon(n+'_solapa',en(t,cin-.020-baja,g/2+.001,V),f,mat,caja_uv(V,f,.04),hueso=0)
            V,f=bloque(w*1.05,.006,g*1.06,.0028);V=V+[0,-g*.05,h*.515];pon(n+'_canto',en(t,cin-.020-baja,g/2+.001,V),f,mat,caja_uv(V,f,.04),hueso=0);c=en(t,cin-.020-baja,g/2+.001,np.array([[0,-g*.665,h*.13]]))[0];V,f=disco(c,norm(t),.0062,.003);pon('broche',V,f,'metal',hueso=0)
    
        t=1.28;a=np.linspace(0,1,18);SITIO['porra']=en(t,cin-.030,.021,np.zeros((1,3)))[0];V,f=tubo(np.stack([0*a,0*a,-.036+.073*a],1),np.interp(a,[0,.04,.9,1],[.015,.0175,.0185,.0195]),20);pon('porra_funda',en(t,cin-.030,.021,V),f,'cuero2',caja_uv(V,f,.04),hueso=0);V,f=tubo(np.stack([0*a,0*a,-.183+.31*a],1),.0132+.0007*np.sin(a*46),20);pon('porra',en(t,cin-.030,.021,V),f,'goma',caja_uv(V,f,.03),hueso=0);V,f=bloque(.036,.050,.010,.003);pon('porra_paso',en(t,cin-.020,.005,V),f,'cuero2',caja_uv(V,f,.04),hueso=0)
    t=-2.36;V,f=bloque(.058,.112,.033,.007);pon('radio',en(t,cin-.022,.021,V),f,'plastico',hueso=0);V,f=bloque(.044,.030,.003,.001);pon('radio',en(t,cin-.022,.021,V+[0,-.0172,.026]),f,'plastico2',hueso=0)
    for d_,h_,g_ in((-.018,.018,.0065),(.004,.012,.0055)):V,f=tubo([[d_,0,.054],[d_,0,.054+h_]],g_,14);pon('radio',en(t,cin-.022,.021,V),f,'goma',hueso=0)
    an=np.linspace(0,1,10);V,f=tubo(np.stack([.020+0*an,0*an,.052+.105*an],1),np.interp(an,[0,.2,1],[.0062,.0048,.0036]),12);pon('radio_antena',en(t,cin-.022,.021,V),f,'goma',hueso=0)
    if SUAP:
        SITIO['funda']=np.zeros(3)
    else:
        # --- Funda con pistola en la cadera derecha
        t=-pi/2-.10;base=pt(t,cin-.030);out=norm(t);M=np.array([[1,0,0],[0,0,-1],[0,1,0.]]);sit=np.array([base[0]-.034,base[1],cin-.066]);cY=np.array([0,.059,0]);SITIO['funda']=cY+sit
        for k_ in('funda','pistola'):
            for o in importa(ARMAS+k_+'_LOD0.glb'):
                if o.type!='MESH':continue
                mw=np.array(o.matrix_world);me=o.data;v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]
                if k_=='pistola':v=v+[.004,.012,.057]
                v=v@M.T+cY+sit;f=[tuple(a.vertices) for a in me.polygons];uvl=None
                if me.uv_layers.active:uvl=np.empty(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',uvl);uvl=uvl.reshape(-1,2)
                pon(k_,v,f,me.materials[0].name,uvl,hueso=0)
            for o in list(bpy.data.objects):
                if o.type in('MESH','EMPTY') and not o.name.startswith('_'):bpy.data.objects.remove(o)
        V,f=bloque(.010,.075,.052,.004);pon('funda_paso',V+[base[0]-.009,base[1],cin-.034],f,'cuero2',caja_uv(V,f,.04),hueso=0)
    # --- Pantalón: bolsillos de fuelle, bolsillos de cadera, costuras y bajos
    for s_ in(-1,1):
        hi=q[30 if s_>0 else 7];ca=q[29 if s_>0 else 6];zc=hi[2]+.165;yc_=(ca[1]*.55+hi[1]*.45)+.004;d=(-s_,.0,0)
        Q=proyecta(Sq,(s_*.16,yc_,zc),d,(0,0,1),.136,.176,16,20,.0,k=7);fu=.0062
        for sg in(1,-1):
            V,f=lamina(Q,fu,False,sg)
            if (V[170]-V[170+320])[0]*s_>0:break
        pon('bolsillo',V,f,'sarga',caja_uv(V,f,.05),ref='tela');Sk=Sup(V,f);n0=u(np.cross(np.gradient(Q,axis=0),np.gradient(Q,axis=1)));n0*=np.sign(n0[...,0:1]*s_);E=Q+n0*fu
        costura('pespunte_bolsillo',Sk,[E[1,1:-7],E[-2,1:-7],E[1:-1,1],E[7,1:-7],E[8,1:-7]],'hilo2')
        T_=(E+n0*.0012)[:,13:];T_=np.concatenate([T_[:1]+(T_[:1]-T_[1:2])*.35,T_,T_[-1:]+(T_[-1:]-T_[-2:-1])*.35]);V,f=lamina(T_,.0034,False,sg);pon('solapa',V,f,'sarga',caja_uv(V,f,.05),ref='tela');Sk=Sup(V,f);N_=np.pad(n0[:,13:],((1,1),(0,0),(0,0)),'edge');E2=T_+N_*.0034;costura('pespunte_solapa',Sk,[E2[1,:],E2[-2,:],E2[1:-1,1],E2[1:-1,-2]],'hilo2')
        for g_ in(3,14):V,f=disco(E2[g_,2],N_[g_,2],.0060,.0024);pon('boton',V,f,'boton',ref='tela')
        for z_,w_,h_,d_,y_ in [(cin-.097,.122,.014,(0,-1,0),.116),(hi[2],.094,.119,(0,1,0),hi[1]-.061)]:

            # El refuerzo sigue la curvatura del pantalón. Una cara evita solapes al diezmar.
            a=proyecta(Sq,(s_*.083 if h_<.02 else hi[0],y_,z_),d_,(0,0,1),w_,h_,16,15,.003,k=0)
            v_,f_=a.reshape(-1,3),rejilla(16,15)
            pon('refuerzo',v_,f_,'sarga',caja_uv(v_,f_,.05),ref='tela')
            costura('pespunte_bolsillo',Sq,[a[:,0],a[:,-1]],'hilo2')
        # bolsillo de cadera: boca inclinada
        l_=[];
        for a_ in np.linspace(0,1,24):
            Y=-.6;X_=s_*(.088+.062*a_**.8);Z_=cin-.050-.115*a_**1.5;h=Sq.rayo(np.array([X_,Y,Z_]),np.array([0,1.,0]))[0]
            if h is not None:l_.append(h)
        l_=np.array(l_);costura('boca',Sq,[l_,l_+[s_*-.006,0,-.003]],'hilo2');V,f=tubo(l_+[0,-.0006,0],.0013,6);pon('boca_canto',V,f,'sarga',caja_uv(V,f,.05),ref='tela')
        costura('lateral',Sq,corte(qv,fq,(0,yc_,0),(0,1,0),lambda c:c.x*s_>.12 and c.z<cin-.05 and not(zc-.10<c.z<zc+.10)),'hilo2')
    V,f=tubo(np.array([a for a in (Sq.rayo(np.array([.0,-.6,z_]),np.array([0,1.,0]))[0] for z_ in np.linspace(cin-.046,cin-.150,16)) if a is not None])+[0,-.0004,0],.0014,6);pon('bragueta',V,f,'sarga',caja_uv(V,f,.05),ref='tela')
    for l in sorted(lazos(qv,fq),key=lambda l:qv[l,2].mean())[:2]:
        p=alisa_lazo(remuestrea(qv[l],80),6);c=p.mean(0);Q=[]
        for h in(-.002,.006,.014,.022,.024):r_=p+[0,0,h];hh,nn,_=Sq.cerca(r_);o=u((r_-c)*[1,1,0]);g=((hh-r_)*o).sum(1,keepdims=True);Q.append(r_+o*np.clip(g+.0008,-.004,.006))
        Q=np.stack(Q,1)
        for sg in(1,-1):
            V,f=lamina(Q,.0013,True,sg)
            if (V[2]-V[2+400])@u((Q[0,2]-c)*[1,1,0])>0:break
        pon('bajo',V,f,'sarga',caja_uv(V,f,.05),ref='tela')
    for n,v,f,l_ in bota(x0,q-[0,0,ALZA]):pon('bota_'+n,v,f,n,caja_uv(v,f,.035),ref='cuerpo')
    return pv,F1,wp,qv,wq
def todo(pinta_piel=True):
    from ropa import persona as _p
    v,p,y,Q,q,x,dz=persona();xa=x+[0,0,ALZA];qa=q+[0,0,ALZA];pv,F1,wp,qv,wq=uniforme(xa,qa,x);cabeza(xa,pv,F1,pinta_piel)
    # Pesos: cada remate copia los de la tela (o el cuerpo) que tiene debajo.
    from mathutils.kdtree import KDTree
    def arbol(V):t=KDTree(len(V));[t.insert(a,i) for i,a in enumerate(V.tolist())];t.balance();return t
    # Pesos del polo suavizados: la axila reparte el giro y no se arruga a trozos.
    ev=vecinos(F1,len(pv));wp=wp.copy();me_=alisa(wp,ev,34,.6);km=paso(1.12,1.2,pv[:,2])[:,None];wp=wp*(1-km)+me_*km;wp/=np.maximum(wp.sum(1,keepdims=True),1e-9)
    # La manga es del brazo: se reconoce en la postura abierta, donde está separada del costado.
    apv=np.load(SAL+'polo.npz')['a']
    for h_ in(11,34):
        A_,B_=p[h_],p[h_+1];e_=u(B_-A_);t_=(apv-A_)@e_;ra=np.linalg.norm(apv-A_-t_[:,None]*e_,axis=1);km=paso(.040,.100,t_)*paso(.094,.078,ra);print('manga',h_,int((km>.5).sum()));km*=paso(.32,.23,t_) if getattr(ficha,'militar',False) else 1;wp*=(1-km)[:,None];wp[:,h_]+=km
    piezas[0]['w']=wp
    vt,wt=np.concatenate([pv,qv]),np.concatenate([wp,wq]);tt,tc=arbol(vt),arbol(xa[cuerpo])
    for z in piezas:
        n=len(z['v'])
        if 'w' in z:continue
        if z['n'] in('escudo_manga','puno','pespunte_puno'):z['w']=np.eye(54)[np.full(n,34 if z['v'][:,0].mean()>0 else 11)];continue
        w=np.zeros((n,54))
        if z['hueso'] is not None:w[:,z['hueso']]=1
        elif z['ref']=='pelo':c=paso(1.40,1.56,z['v'][:,2]);b=paso(1.30,1.42,z['v'][:,2]);w[:,5]=c;w[:,4]=(1-c)*b*.5;w[:,3]=(1-c)*(1-b*.5)
        else:
            t,ww=(tt,wt) if z['ref']=='tela' else (tc,W[cuerpo])
            for i,a in enumerate(z['v'].tolist()):
                for _,j,d in t.find_n(a,3):w[i]+=ww[j]/(d+1e-4)
            w/=w.sum(1,keepdims=True)
        z['w']=w
    for z in piezas:      # cuatro huesos por vértice, como en el juego
        w=z['w'].copy();w[w<np.sort(w,1)[:,-4:-3]]=0;z['w']=w/w.sum(1,keepdims=True)
    return piezas,dict(manga=float(np.mean([z['v'][:,2].min() for z in piezas if z['n']=='puno'])+.030),sitio_funda=SITIO['funda'],sitio_porra=SITIO['porra'],curvas=CURVAS,cp=ML.CP,goma=ML.GOMA,v=v,p=p,Q=Q,q=qa,x=xa,dz=dz)
