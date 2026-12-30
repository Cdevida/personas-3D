"""Polo y pantalón: patrón sacado del cuerpo, holgura, y simulación mientras los brazos bajan de la postura A al reposo."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from botas import *
import time
from fichero import SAL;os.makedirs(SAL,exist_ok=True)
ALZA=.020
def maniqui(v):
    """Cuerpo de apoyo de la tela: el mismo, con el tronco suavizado, como con ropa interior."""
    e=vecinos(FC,len(v));w=W[:,[0,1,2,3]].sum(1)+.6*W[:,[6,29]].sum(1);n=normales(v,FC);a=v.copy()
    J={k:v[i].mean(0) for k,i in juntas.items()};zp=J['neck'][2]*.55+J['spine-4'][2]*.0+J['pelvis'][2]*.45;busto=np.exp(-((v[:,2]-(J['l-shoulder'][2]-.115))/.075)**2)*(v[:,1]<J['neck'][1]-.05)
    for _ in range(46):
        b=alisa(a,e,1,.6);d=((b-v)*n).sum(1,keepdims=True);b=b-n*np.minimum(d+.0015+.0055*busto[:,None],0)
        a=a*(1-w[:,None].clip(0,1))+b*w[:,None].clip(0,1)
    if ficha and not ficha.busto:return a
    # Las copas mandan en el frente; en su borde el paso es gradual para no arrugar el patrón.
    c_,k_=copa(a[:,0],a[:,2]),copa_k(a[:,0],a[:,2]);m=(v[:,1]<-.03)&(W[:,[11,12,34,35]].sum(1)<.3)&(k_>0);t_=paso(0,.45,k_[m]);a[m,1]=np.minimum(a[m,1],a[m,1]*(1-t_)+(c_[m]+.004)*t_)
    return a
# Apoyo redondo del pecho: dos elipsoides lisos (la malla del cuerpo es basta y marcaría picos).
COPA=dict(x=.078,y=-.100,z=1.260,ax=.083,ay=.080,arriba=.115,abajo=.083,cae=2.4)
if ficha and ficha.busto:COPA.update(x=ficha.busto['x'],z=ficha.busto['z'],arriba=ficha.busto['arriba'],abajo=ficha.busto['abajo'],ax=ficha.busto['fuera'])
def copa(x,z):
    c=COPA;k=1-((np.abs(x)-c['x'])/c['ax'])**2-((z-c['z'])/np.where(z>c['z'],c['arriba'],c['abajo']))**2;return np.where(k>0,c['y']-c['ay']*np.sqrt(np.maximum(k,0))+c['cae']*np.maximum(z-c['z'],0)**2,9)
def hunde(a,al):
    if ficha and not ficha.busto:return a
    """En lo alto de la copa manda el elipsoide liso, no los vértices del cuerpo."""
    a=a.copy();c=copa(a[:,0]-al[0],a[:,2]-al[2]);m=(c<0)&(a[:,1]<-.06)&(W[:,[11,12,34,35]].sum(1)<.3);k=1-((np.abs(a[:,0])-COPA['x'])/COPA['ax'])**2-((a[:,2]-al[2]-COPA['z'])/COPA['abajo'])**2;m&=k>.35;a[m,1]=np.maximum(a[m,1],c[m]+.008);return a
def copa_k(x,z):c=COPA;return 1-((np.abs(x)-c['x'])/c['ax'])**2-((z-c['z'])/np.where(z>c['z'],c['arriba'],c['abajo']))**2
def copas():
    c=COPA;n,m=48,96;t=np.linspace(0,np.pi,n+1)[1:-1];g=np.arange(m)*2*np.pi/m;q=np.stack([np.outer(np.sin(t),np.cos(g)),-np.outer(np.cos(t),np.ones(m)),np.outer(np.sin(t),np.sin(g))],2).reshape(-1,3);q=np.concatenate([q,[[0,-1,0],[0,1,0]]])
    f=[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n-2) for j in range(m)]+[(len(q)-2,j,(j+1)%m) for j in range(m)]+[(len(q)-1,(n-2)*m+(j+1)%m,(n-2)*m+j) for j in range(m)]
    q=q*np.stack([np.full(len(q),c['ax']),np.full(len(q),c['ay']),np.where(q[:,2]>0,c['arriba'],c['abajo'])],1);q[:,1]+=c['cae']*np.maximum(q[:,2],0)**2;return [(q+[s*c['x'],c['y'],c['z']],f) for s in(-1,1)]
def puente(a,p):
    """La tela no entra bajo el pecho ni entre los dos lados: tiende un puente. Envolvente cóncava por gajos."""
    z0,z1=p[0][2]+.10,p[11][2]-.02;cy=p[2][1];brazo=W[:,[11,12,34,35]].sum(1)
    m=(a[:,2]>z0)&(a[:,2]<z1)&(brazo<.3)&(np.abs(a[:,0])<p[34][0]+.02);r=np.hypot(a[:,0],a[:,1]-cy);t=np.arctan2(a[:,0],-(a[:,1]-cy))
    nt,nz=72,40;ti=np.linspace(-np.pi,np.pi,nt,endpoint=False);zi=np.linspace(z0,z1,nz);S=Sup(a,fs);R=np.zeros((nt,nz))
    for i,th in enumerate(ti):
        d=np.array([np.sin(th),-np.cos(th),0])
        for k,z in enumerate(zi):h,_,_=S.rayo(np.array([0,cy,z])+d*.0,d);R[i,k]=np.hypot(h[0],h[1]-cy) if h is not None else np.nan
    R=np.where(np.isfinite(R)&(R<.20),R,np.nan);R=np.where(np.isnan(R),np.nanmedian(R),R);H=R.copy()
    for i in range(nt):    # de arriba abajo
        q=R[i];e=q.copy()
        for k in range(nz):
            for j in range(k+2,nz):
                L=q[k]+(q[j]-q[k])*(np.arange(k,j+1)-k)/(j-k);e[k:j+1]=np.maximum(e[k:j+1],L)
        H[i]=q+(e-q)*.70*np.exp(-(ti[i]/1.05)**4)
    fr=np.exp(-(ti/.95)**2)
    for k in range(nz):    # entre un lado y otro, por delante
        x=H[:,k]*np.sin(ti);y=H[:,k]*np.cos(ti);o=np.argsort(ti);e=H[:,k].copy()
        A=np.nonzero(np.abs(ti)<1.25)[0]
        for u_ in A:
            for w_ in A:
                if w_-u_<2:continue
                n=np.arange(u_,w_+1);den=np.sin(ti[w_]-ti[u_]);rr=H[u_,k]*H[w_,k]*den/(H[u_,k]*np.sin(ti[n]-ti[u_])+H[w_,k]*np.sin(ti[w_]-ti[n]));e[n]=np.maximum(e[n],rr)
        H[:,k]=H[:,k]+(e-H[:,k])*.90
    D=np.maximum(H-R,0)
    # El tórax ya tiene continuidad sobre el esternón. Un rayo lateral que sale
    # del tronco no debe arrastrar el costado hasta la envolvente del brazo.
    if ficha and not ficha.busto:D=np.minimum(D,.008)
    for _ in range(3):D=(np.roll(D,1,0)+2*D+np.roll(D,-1,0))/4;D[:,1:-1]=(D[:,:-2]+2*D[:,1:-1]+D[:,2:])/4
    fi=(t+np.pi)/(2*np.pi)*nt;i0=np.floor(fi).astype(int)%nt;fx=fi-np.floor(fi);fz=np.clip((a[:,2]-z0)/(z1-z0)*(nz-1),0,nz-1.001);k0=fz.astype(int);fz=fz-k0;i1=(i0+1)%nt
    d=(D[i0,k0]*(1-fx)+D[i1,k0]*fx)*(1-fz)+(D[i0,k0+1]*(1-fx)+D[i1,k0+1]*fx)*fz;d=d*m*paso(z0,z0+.04,a[:,2])*paso(z1,z1-.04,a[:,2]);b=a.copy()
    b[:,0]+=d*np.sin(t);b[:,1]-=d*np.cos(t);return b
def ruido3(q,lon,semilla):
    r=np.random.default_rng(semilla);k=r.normal(0,1,(26,3));k/=np.linalg.norm(k,axis=1,keepdims=True);k*=2*np.pi/(lon*r.uniform(.7,1.5,(26,1)));return np.sin(q@k.T+r.uniform(0,6.28,26)).sum(1)/np.sqrt(13)
def holgura(v,f,S,aire,k,w=.6,fijo=None,tope=None):
    """Alisa la prenda y la empuja fuera del cuerpo: tiende puentes como la tela."""
    e=vecinos(f,len(v))
    for i in range(k):
        v=alisa(v,e,2,w,fijo);d,h,n=S.dist(v);a=aire if np.isscalar(aire) else aire(v);v=v+n*np.maximum(0,a-d)[:,None]
    return v
def polo(v,p,S):
    n=normales(v,FC);w=np.array([W[a].mean(0) for a in FC]);c=v[FC].mean(1)
    T=w[:,[0,1,2,3,10,33,4]].sum(1);B=w[:,[11,34]].sum(1);ante=w[:,[12,35]].sum(1);pier=w[:,[6,29]].sum(1)
    base=p[4];zc=p[0][2]
    si=((T+B)>.45)&(ante<.35)&(c[:,2]>zc-.10)&(c[:,2]<base[2]+.075)&(pier<.75)
    if getattr(ficha,"militar",False):si|=(ante+w[:,[13,36]].sum(1)>.32)
    i,f=recorta(FC[si]);a=v[i]+n[i]*.007
    a,f=subdivide(a,f,1)
    # Cuello: corte inclinado, más bajo por delante. Mangas a medio bíceps y bajo recto.
    a,f=corta(a,f,base+[0,-.020,.006],u(np.array([0,-.50,1.])))
    for s,g in((0,-1),(23,1)):
        A,Bz=p[11+s],p[12+s];d=u(Bz-A);m=A+(Bz-A)*.56
        if getattr(ficha,"militar",False):d=u(p[13+s]-Bz);m=p[13+s]-.014*d
        # Solo afecta al brazo: el tronco queda del otro lado del plano.
        a,f=corta_manga(a,f,m,d,g*(abs(A[0])+.012))
    a,f=corta(a,f,[0,0,zc-.055],[0,0,-1])
    def aire(q):
        z=q[:,2];t=np.exp(-((z-(zc+.13))/.10)**2);x=.0065+.010*t
        if hasattr(ficha,"torax"):
            # Holgura lateral entre la sisa y la cintura, sin pinza bajo el pectoral.
            alto=p[11,2]-z
            x+=.007*paso(.088,.21,alto)*paso(zc+.07,zc+.145,z)*paso(.07,.125,abs(q[:,0]))
        for s in(0,23):
            A,Bz=p[11+s],p[12+s];L=np.linalg.norm(Bz-A);d=u(Bz-A);r=(q-A)@d/L;lat=np.abs(q[:,0])>abs(A[0])+.005;x=np.where(lat,.006+.0085*paso(.12,.56,r),x)
            if getattr(ficha,"militar",False):x+=lat*.008*paso(.26,.8,r)*paso(1.94,1.63,r)
        return x
    a=holgura(a,np.array(f),S,aire,10) if len({len(x) for x in f})==1 else holgura_mixta(a,f,S,aire,30)
    return a,f
def corta_manga(v,f,punto,normal,x0):
    import bmesh
    b=bmesh.new();b.from_mesh(nueva_malla(v,f));vs=[a for a in b.verts if a.co.x*np.sign(x0)>abs(x0)];S_=set(vs)
    fa=[a for a in b.faces if all(q in S_ for q in a.verts)];ed=[a for a in b.edges if all(q in S_ for q in a.verts)]
    bmesh.ops.bisect_plane(b,geom=vs+ed+fa,plane_co=Vector(punto),plane_no=Vector(normal),clear_outer=True);m=bpy.data.meshes.new('y');b.to_mesh(m);b.free()
    q=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',q);return q.reshape(-1,3),[tuple(p.vertices) for p in m.polygons]
def aristas(f):
    s=set()
    for a in f:
        for i in range(len(a)):s.add(tuple(sorted((a[i],a[(i+1)%len(a)]))))
    return np.array(sorted(s))
def holgura_mixta(v,f,S,aire,k,w=.55,final=2):
    e=aristas(f);b=np.unique(bordes(f))
    for i in range(k):
        q=v.copy();v=alisa(v,e,2,w)
        # Los bordes se alisan solo a lo largo de sí mismos.
        q=alisa(q,bordes(f),2,.5);v[b]=q[b]
        d,h,n=S.dist(v);a=aire(v) if callable(aire) else aire;v=v+n*np.maximum(0,a-d)[:,None]
    return v
def pantalon(v,p,S,bt):
    n=normales(v,FC);w=np.array([W[a].mean(0) for a in FC]);c=v[FC].mean(1);zc=p[0][2]
    si=(w[:,[0,1,6,7,8,29,30,31]].sum(1)>.5)&(c[:,2]<zc+.115)&(c[:,2]>.075)
    i,f=recorta(FC[si]);a=v[i]+n[i]*.008;a,f=subdivide(a,f,1)
    CIN=zc+.082
    a,f=corta(a,f,[0,-.0,CIN],u(np.array([0,.06,1.])));a,f=corta(a,f,[0,0,.136],[0,0,-1])
    # Pernera recta: de la rodilla abajo no sigue la pantorrilla.
    g=np.where(a[:,0]>0,1.,-1.);z=a[:,2]
    for s,sg in((23,1),(0,-1)):
        m=(np.sign(a[:,0])==sg);H,K,T=p[6+s],p[7+s],p[8+s]
        ej=np.stack([np.interp(z,[T[2],K[2],H[2]],[T[k],K[k],H[k]]) for k in(0,1)],1);ej[:,1]+=np.interp(z,[T[2],K[2],H[2]],[.012,.006,0]);r=a[:,:2]-ej;R=np.linalg.norm(r,axis=1)
        meta=np.interp(z,[.09,.20,K[2]-.05,K[2]+.06,H[2]-.16,H[2]-.04],[.073,.073,.074,.077,.083,.0]);pe=paso(H[2]-.02,H[2]-.17,z)
        # Donde el muslo es más ancho manda el muslo más una holgura.
        nuevo=np.maximum(R+.004+.006*pe,meta);k=(1+(nuevo/np.maximum(R,1e-4)-1)*pe)*m+(~m);a[:,:2]=ej*m[:,None]+r*k[:,None]*m[:,None]+a[:,:2]*(~m)[:,None]
    ai=lambda q:np.where(q[:,2]>zc-.04,.0065,.010)
    a=holgura_mixta(a,f,S,ai,7,.45)
    a[:,0]=np.where((np.abs(a[:,0])<.004)&(a[:,2]<zc-.14),np.sign(a[:,0]+1e-9)*.004,a[:,0])
    return a,f,CIN
def densa(a,f,k):
    a,f=subdivide(a,f,k);return a,f
def pesos_de(a,f,v,k=6):
    """Pesos de la prenda: los de la piel más cercana, difundidos por la tela."""
    S=Sup(v,fs);h,_,j=S.cerca(a);w=np.zeros((len(a),54));P=FC[j];d=1/(np.linalg.norm(v[P]-h[:,None],axis=2)+1e-4)**2;d/=d.sum(1,keepdims=True)
    w=(W[P]*d[...,None]).sum(1);e=aristas(f);w=alisa(w,e,k,.6);return w/w.sum(1,keepdims=True)
def campo(mallas,h=.0025,ancho=9):
    """Campo de distancia unido de varias mallas cerradas o casi."""
    import openvdb;t=openvdb.createLinearTransform(h);g=None;lo=np.min([m[0].min(0) for m in mallas],0)-.04;hi=np.max([m[0].max(0) for m in mallas],0)+.04
    o=np.floor(lo/h).astype(int);n=np.ceil(hi/h).astype(int)-o;A=np.full(tuple(n),ancho*h,'f')
    for v,f in mallas:
        f=[a for a in f];tr=np.array([a for a in f if len(a)==3],'u4').reshape(-1,3);cu=np.array([a for a in f if len(a)==4],'u4').reshape(-1,4)
        G_=openvdb.FloatGrid.createLevelSetFromPolygons(np.asarray(v,'f'),triangles=tr if len(tr) else None,quads=cu if len(cu) else None,transform=t,halfWidth=ancho);B=np.full(tuple(n),ancho*h,'f');G_.copyToArray(B,ijk=tuple(map(int,o)));A=np.minimum(A,B)
    return A,o*h,h
def cierra(v,f):
    """Tapa los agujeros (cuello, boca, ojos) para que haya dentro y fuera."""
    import bmesh
    b=bmesh.new();b.from_mesh(nueva_malla(v,f));bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary],sides=0);bmesh.ops.triangulate(b,faces=[q for q in b.faces if len(q.verts)>4]);m=bpy.data.meshes.new('z');b.to_mesh(m);b.free()
    q=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',q);return q.reshape(-1,3),[tuple(p.vertices) for p in m.polygons]
def restricciones(rep,f,k_est,k_ciz,k_flex):
    e=aristas(f);A=[(e,k_est)];q=np.array([a for a in f if len(a)==4]);A.append((np.concatenate([q[:,[0,2]],q[:,[1,3]]]),k_ciz))
    # Flexión: vértices opuestos a través de cada arista compartida, a dos pasos.
    from collections import defaultdict
    d=defaultdict(list);[d[tuple(sorted((a[i],a[(i+1)%len(a)])))].append((k,i)) for k,a in enumerate(f) for i in range(len(a))]
    x=[]
    for (a,b),c in d.items():
        if len(c)==2 and len(f[c[0][0]])==4 and len(f[c[1][0]])==4:
            for p_ in(a,b):
                o=[]
                for k,i in c:
                    F_=f[k];j=F_.index(p_);o.append(F_[(j+1)%4] if F_[(j-1)%4] in(a,b) else F_[(j-1)%4])
                x.append(tuple(sorted(o)))
    x=np.array(sorted(set(x)));A.append((x,-k_flex));r=np.concatenate([np.rec.fromarrays([a[:,0].astype('i4'),a[:,1].astype('i4'),np.linalg.norm(rep[a[:,0]]-rep[a[:,1]],axis=1).astype('f4'),np.full(len(a),k,'f4')]) for a,k in A])
    np.random.default_rng(3).shuffle(r);return r
def teje(nombre,x,f,rep,pin,grosor,C_,par,cuadros=160,sub=12,propia=0,mu=.6,amort=2.2,gp=.0030,sube=20):
    import struct,subprocess
    A,o,h=C_;K=restricciones(rep,f,*par);w=1/(.00004+0*x[:,0]);w=np.where(pin>.5,0,w*0+1.).astype('f')
    with open(SAL+nombre+'.bin','wb') as F_:
        F_.write(struct.pack('8i',len(x),len(K),cuadros,sub,propia,0,0,0));F_.write(np.array([1/60,9.81,mu,amort,gp,sube]+[0]*10,'f').tobytes());F_.write(x.astype('f').tobytes()+w.tobytes()+np.broadcast_to(np.asarray(grosor,'f'),(len(x),)).astype('f').tobytes()+K.tobytes())
        F_.write(np.array(A.shape,'i4').tobytes()+np.array(o,'f').tobytes()+np.array([h],'f').tobytes()+A.astype('f').tobytes()+np.zeros(len(x),'i4').tobytes())
    r=subprocess.run([SAL+'tela',SAL+nombre+'.bin',SAL+nombre+'.sal'],capture_output=True,text=True);print(nombre,len(x),r.stdout.strip().replace(chr(10),' | ')[-600:],r.stderr,flush=True)
    os.remove(SAL+nombre+'.bin');return np.fromfile(SAL+nombre+'.sal','f').reshape(-1,3).astype(float)
def confecciona(que,fino=1):
    t0=time.time();v,p,y,Q,q,x,dz=persona();al=np.array([0,0,ALZA]);BT=bota(x,q);M0=maniqui(v)+al;pa=p+al;M0=hunde(puente(M0,pa),al) if que=='polo' else M0;S=Sup(M0,fs)
    qa=q+al;pl=lambda a,w:deforma(a,w,pa,Q,posar(pa,Q))-[0,0,dz]
    Mr=pl(M0,W);cm=[cierra(Mr,fs)];w3=np.eye(54)[3]
    CO=[(pl(a_+al,np.tile(w3,(len(a_),1))),f_) for a_,f_ in copas()] if que=='polo' and ficha.busto else []
    zc=pa[0][2];CIN=zc+.082
    if que=='polo':
        a,f=polo(M0,pa,S);a,f=densa(a,f,fino);w=pesos_de(a,f,M0);x0=pl(a,w);zz=a[:,2];rep=a.copy()
        rep[:,2]-=np.interp(zz,[CIN-.03,CIN+.03,CIN+.22],[.012,.008,0]);r_=np.abs(a[:,0])<pa[34][0]+.03;pc=(.74 if hasattr(ficha,"torax") else .42)*np.exp(-((zz-pa[11,2]+.14)/.106)**4)*paso(.0,-.07,a[:,1])*paso(.2,.14,np.abs(a[:,0])) if not ficha.busto else np.exp(-((zz-ALZA-BUSTO['z']-.005)/.115)**4)*paso(.0,-.05,a[:,1])*paso(pa[34][0]+.03,pa[34][0]-.02,np.abs(a[:,0]));rep[:,:2]*=np.where(r_,1.013-.016*pc,1.)[:,None]
        rep=rep+np.stack([ruido3(a,.085,i) for i in(4,5,6)],1)*(.0016+.0022*np.exp(-((zz-CIN-.07)/.09)**2)+.002*(~r_))[:,None]*(1-pc)[:,None];bo=np.unique(bordes(f));cu=bo[(a[bo,2]>pa[4][2]-.09)&(np.abs(a[bo,0])<.10)];pin=(zz<CIN-.028)*1.;pin[cu]=1.
        # Lo que va metido se ajusta al cuerpo.
        y_=teje(que,x0,f,rep,pin,.0022,campo(cm+CO),(1e-7,2.5e-6,PAR.get('fp',2e-6)),PAR.get('n',170),propia=1)
        kt=(paso(CIN+.05,CIN+.12,zz)*.7)[:,None];ev=vecinos(f,len(y_));y_=y_+kt*(alisa(y_,ev,5,.5)-y_)
        # Planchado del delantero: la tela tensa no guarda pliegues sueltos ahí.
        Sm=[Sup(Mr,fs)]+[Sup(*c_) for c_ in CO];ev=vecinos(f,len(y_));k=pc[:,None]
        for _ in range(int(PAR.get('pl',26))):
            y_=y_+k*(alisa(y_,ev,2,.6)-y_);
            for s_ in Sm:g,_,m_=s_.dist(y_);y_=y_+m_*(np.maximum(.0035-g,0)*(g>-.02)*paso(0,.15,pc))[:,None]
    else:
        a,f,CIN=pantalon(M0,pa,S,BT);a,f=densa(a,f,fino);w=pesos_de(a,f,M0);x0=pl(a,w);zz=a[:,2];rep=a.copy()
        rep[:,2]-=np.interp(zz,[.09,.30,.50,.70,CIN],[.052,.036,.022,.010,0]);am=.0045*np.exp(-((zz-pa[30][2])/.10)**2)+.0045*np.exp(-((zz-.17)/.09)**2)+.0030*np.exp(-((zz-pa[29][2]+.03)/.09)**2)+.0012;rep=rep+np.stack([ruido3(a*[1,1,1.5],.075,i) for i in(1,2,3)],1)*am[:,None];pin=(zz>CIN-.020)*1.
        bm=[cierra(v_,f_) for n_,v_,f_,l_ in BT if (n_=='cuero' and len(v_)>3000)]
        y_=teje(que,x0,f,rep,pin,.0046,campo(cm+bm),(1e-7,1.5e-6,PAR.get('ft',3e-6)),PAR.get('n',190),propia=1,mu=.7)
    np.save(SAL+'maniqui.npy',Mr)
    np.savez(SAL+que+'.npz',v=y_,x0=x0,a=a,w=w,CIN=CIN,rep=rep)
    import pickle;pickle.dump(f,open(SAL+que+'.pkl','wb'));print(que,'LISTO',round(time.time()-t0,1))
PAR={k:float(z) if '.' in z or 'e' in z else int(z) for k,z in (a.split('=') for a in sys.argv if '=' in a)}
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);confecciona(sys.argv[sys.argv.index('--')+1],PAR.get('fino',1))
