"""Peinados largos con raya, hechos con mechones cerrados y con volumen (sin pelucas).
Cada mechón se guarda como una línea con ancho y grosor; el visor le da cuerpo."""
from pelo import *
def suaviza(G,n=3):
    for _ in range(n):H=G.copy();H[:,1:-1]=.25*G[:,:-2]+.5*G[:,1:-1]+.25*G[:,2:];G=H
    return G
def reparte(C,m):
    """Lleva cada línea a `m` puntos equidistantes."""
    s=np.linspace(0,1,m);o=[]
    for q in C:d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];o.append(np.stack([np.interp(s*d[-1],d,q[:,k]) for k in range(3)],1))
    return np.array(o)
def lazo(G,ch,ancho,grosor,r,tam=1.,punta=5.,raiz=.26,cierre=0.,giro=.5):
    """Cuerpo de los mechones: eje, lado, frente, medio ancho y medio grosor."""
    n,m,_=G.shape;s=np.linspace(0,1,m);_,f=ch.cerca(G.reshape(-1,3));f=f.reshape(G.shape);G=G+f*(.0014*(1-paso(0,.25,s)))[None,:,None];f=suaviza(f,4);t=norma(np.gradient(G,axis=1));f=norma(f-t*(f*t).sum(-1,keepdims=True));l=np.cross(t,f)
    g=(r.uniform(-giro,giro,n)[:,None]*s**1.3)[...,None];l,f=l*np.cos(g)+f*np.sin(g),f*np.cos(g)-l*np.sin(g)
    tam=(np.ones(n)*tam*r.uniform(.75,1.2,n))[:,None];per=(raiz+(1-raiz)*paso(-.02,.20,s))*np.maximum(np.maximum(1-s**punta,0)**.75,cierre)+.012
    return dict(c=G,l=l,f=f,a=ancho/2*tam*per,h=grosor/2*tam*per,z=r.random(n))
def junta(L):return {k:np.concatenate([q[k] for q in L]) for k in L[0]}
MELENAS={ # raya: metros desde el centro · fin: altura de las puntas · onda: (amplitud, longitud, desorden)
'liso':dict(raya=0.,fin=-.300,vol=.006),
'ondas':dict(raya=.026,fin=-.285,vol=.012,onda=(.0105,.105,.5)),
'capas':dict(raya=.010,fin=-.295,vol=.011,capas=True,onda=(.0045,.17,.7)),
'rizos':dict(raya=.018,fin=-.215,vol=.016,onda=(.0085,.040,6.3)),
'media':dict(raya=.024,fin=-.172,vol=.012,dentro=True,onda=(.006,.131,.72)),
'coleta':dict(raya=0.,fin=-.25,vol=.003,nudo=[0,.176,.088]),
'semi':dict(raya=0.,fin=-.295,vol=.007,nudo=[0,.186,.050],medio=True,onda=(.0050,.15,.6))}
CAPAS=[(.0170,.0330,.0085),(.0135,.0200,.0065),(.0125,.0100,.0042),(.0150,.0032,.0016)]
class Peine:
    def __init__(s,ch,k,elfa=False):
        s.elfa=elfa;s.ch=ch;s.k=k;x0=k['raya'];s.R=[]
        for y in np.linspace(-.012,.118,16):
            h=ch.b.ray_cast(Vector((x0*(1-.4*max(0,y)/.118),y,.3)),Vector((0,0,-1)))[0]
            if h:s.R.append(h[:])
        s.R=np.array(s.R)
    def oreja(s,q):
        # Las elfas llevan el pelo pegado bajo la oreja, que queda a la vista.
        return np.exp(-(((np.abs(q[:,0])-.075)/.05)**2+((q[:,1]-.080)/.034)**2+((q[:,2]-.018)/.040)**2)) if s.elfa else np.zeros(len(q))
    def cerca_raya(s,q):D=((q[:,None]-s.R[None])**2).sum(-1).argmin(1);return s.R[D]
    def cae(s,R,fin,capa,paso_=.009,maxi=62):
        """Del nacimiento a las puntas: se aleja de la raya, rodea la cara y cuelga."""
        n=len(R);c0=s.cerca_raya(R);lado=np.where(R[:,0]>=c0[:,0],1.,-1.);q=R.copy();C=[q.copy()];d=None;del_=(R[:,1]<.052)*1.
        for i in range(maxi):
            h,nn=s.ch.cerca(q);v=q-s.cerca_raya(q);v[:,0]+=lado*.012;v=norma(v);v=norma(v-nn*(v*nn).sum(1,keepdims=True));z=q[:,2];g=np.array([0,0,-1.])
            cu=paso(.075,-.005,z)[:,None];o=v*(1-cu)+g*(cu+.25)
            # Debajo de la oreja: unos mechones van al pecho y otros a la espalda.
            b=paso(-.03,-.10,z);o[:,1]+=b*np.clip(((.030*del_+.150*(1-del_))-q[:,1])*9,-.8,.8);o[:,0]+=b*np.clip((lado*np.where(del_>0,.080,np.abs(q[:,0])*.98)-q[:,0])*9,-.6,.6)
            o=norma(o);d=o if d is None else norma(d*.58+o*.42);q=q+d*paso_
            # Cortina a los lados de la cara: nada cruza los ojos ni las mejillas.
            z=q[:,2];xm=np.interp(z,[-.12,-.06,-.02,.02,.045,.068,.085],[.058,.062,.070,.069,.056,.030,.0]);cara=(q[:,1]<np.interp(z,[-.1,.0,.05],[.045,.050,.030]));falta=np.maximum(0,xm-lado*q[:,0])*cara;q[:,0]+=lado*falta*.45;q[:,1]+=falta*.25
            h,nn=s.ch.cerca(q);w=q-h;L=np.linalg.norm(w,axis=1);dn=np.where((w*nn).sum(1)<0,-L,L);al=s.k['vol']*paso(0,.07,(i+1)*paso_)*paso(-.20,-.02,z);al=(al+capa)*(1-.85*s.oreja(q))+.0012;q=q+nn*np.maximum(0,al-dn)[:,None];C.append(q.copy())
        C=np.stack(C,1);o=[]
        for c,f in zip(C,fin):
            b=np.nonzero(c[:,2]<f)[0];o.append(c[:max(5,b[0]+1) if len(b) else None])
        return o,del_,lado
    def recoge(s,R,capa,Q,paso_=.006,maxi=60,tira=True,via=None):
        """Peinado tirante hacia el nudo."""
        Q=np.array(Q);q=R.copy();C=[q.copy()];d=None;fin=np.full(len(R),maxi)
        c0=s.cerca_raya(R);lado=np.where(R[:,0]>=c0[:,0],1.,-1.)
        for i in range(maxi):
            _,nn=s.ch.cerca(q);v=Q-q;D=np.linalg.norm(v,axis=1)
            if via:   # Con raya: primero baja hacia la sien y luego va atrás, por encima de la oreja.
                g=paso(.045,.115,q[:,1])[:,None];pasa=np.stack([lado*.080,np.full(len(q),.088),np.full(len(q),.036)],1);v=norma(pasa-q)*(1-g)+norma(v)*g
            fin=np.where((D<.009)&(fin==maxi),i,fin);o=norma(v);o=norma(o-nn*(o*nn).sum(1,keepdims=True)*paso(.02,.05,D)[:,None]);o[:,0]+=tira*lado*.55*np.exp(-i/7)*(np.abs(R[:,0]-c0[:,0])<.03);d=norma(o) if d is None else norma(d*.5+o*.5);q=q+d*np.minimum(paso_,D*.7)[:,None]
            h,nn=s.ch.cerca(q);w=q-h;L=np.linalg.norm(w,axis=1);dn=np.where((w*nn).sum(1)<0,-L,L);al=capa+.0015+s.k['vol']*.5;q=q+nn*np.where(dn<al,al-dn,-(dn-al)*.7*paso(.030,.055,D))[:,None];C.append(q.copy())
        C=np.stack(C,1);cer=np.linalg.norm(C-(Q[:,None] if Q.ndim>1 else Q),axis=2).argmin(1);return [c[:max(5,min(f,g)+1)] for c,f,g in zip(C,fin,cer)]
def tras_oreja(G,c=.090,w=.027,L=.062):
    """Abre la melena de las elfas alrededor de la oreja sin que los mechones se crucen."""
    d=G[:,:,1]-c;z=G[:,:,2];i=np.abs(z-.020).argmin(1);sg=np.where(d[np.arange(len(G)),i]>=0,1.,-1.)[:,None];b=paso(.088,.056,z)*paso(-.055,-.012,z)*(np.abs(G[:,:,0])>.040);t=np.clip(d*sg,0,None);G=G.copy();G[:,:,1]=np.where(t<L,c+sg*(t+b*w*(1-t/L)+(1-b)*np.minimum(d*sg,0)),G[:,:,1]);return suaviza(G,2)
def fuera(G,ch,aire):
    """Ningún punto queda dentro de la cabeza, el cuello ni el pecho."""
    H=G.copy();q=H[:,1:].reshape(-1,3);h,nn=ch.cerca(q);w=q-h;L=np.linalg.norm(w,axis=1);d=np.where((w*nn).sum(1)<0,-L,L);s=np.tile(np.linspace(0,1,G.shape[1])[1:],len(G));H[:,1:]=(q+nn*np.maximum(0,aire*paso(0,.12,s)-d)[:,None]).reshape(len(G),-1,3);return H
def vecinos(G,grupo,k=6,fu=.55):
    """Ordena la melena: cada mechón se acerca al rumbo medio de los de su grupo."""
    H=G.copy()
    for g in np.unique(grupo):
        i=np.nonzero(grupo==g)[0]
        if len(i)<4:continue
        D=((G[i][:,None,0]-G[i][None,:,0])**2).sum(-1);j=np.argsort(D,1)[:,:min(k,len(i))];Z=G[i]-G[i][:,:1];H[i]=G[i][:,:1]+Z*(1-fu)+Z[j].mean(1)*fu
    return H
def ondula(G,on,r,ch,grupo):
    am,lo,des=on;n,m,_=G.shape;e=np.concatenate([np.zeros((n,1)),np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=-1),1)],1);_,f=ch.cerca(G.reshape(-1,3));f=suaviza(f.reshape(G.shape),4);t=norma(np.gradient(G,axis=1));f=norma(f-t*(f*t).sum(-1,keepdims=True));l=np.cross(t,f)
    fa=(2*np.pi*e/lo+grupo[:,None]*.9+r.uniform(-des/2,des/2,n)[:,None]);A=am*paso(.05,.15,e);return G+l*(A*np.sin(fa))[...,None]+f*(A*.75*(1+np.cos(fa)))[...,None]
def melena(P,T,U,N,ch,w,nom,r,separados,m=18,elfa=False):
    k=MELENAS[nom];pe=Peine(ch,k,elfa);Z=[];aros=[];Q=k.get('nudo');m=30 if nom=='rizos' else m
    for c,(dist,an,gr) in enumerate(CAPAS):
        R,_=separados(P,T,U,N,np.where(w>.45,w,0),dist*(1.1 if nom=='rizos' else 1),r);capa=.0016*c
        if Q:
            rec=(R[:,2]>(.052 if elfa else .035))|(R[:,1]<.03) if k.get('medio') else np.ones(len(R),bool)
            if rec.any():G=suaviza(reparte(pe.recoge(R[rec],capa,Q),12),2);Z.append((lazo(G,ch,an*.75,gr*.62,r,punta=9.,cierre=.45,giro=.15),12))
            R=R[~rec] if k.get('medio') else R[:0]
            if c in(1,2):   # Mechones sueltos que enmarcan la cara.
                F=np.array([[l*x,y,.2] for l in(1,-1) for x,y in((.040,.004),(.050,.014),(.058,.024))][c-1::2 if c==1 else 1]);F=ch.cerca(F*[1,1,.36])[0];C,_,_=pe.cae(F,r.uniform(-.13,-.07,len(F)),.004);Z.append((lazo(suaviza(reparte(C,m)),ch,.010,.004,r,punta=3.),m))
        if len(R):
            fin=k['fin']+r.uniform(-.012,.016,len(R))+(.008*c)
            if k.get('capas'):fin=fin+np.where(R[:,1]<.052,.13,.03)*r.random(len(R))*(c>0)+(R[:,1]<.03)*.05*(c>0)
            C,de,la=pe.cae(R,fin,capa)
            # Fuera los que se cuelan bajo la barbilla o dentro del cuello.
            si=np.array([not ((np.abs(q[:,0])<.050)&(q[:,1]<.052)&(q[:,2]<-.035)).any() and not ((np.abs(q[:,0])<.040)&(q[:,1]<.012)&(q[:,2]<.046)).any() for q in C]);C=[q for q,v in zip(C,si) if v];de,la=de[si],la[si];G=suaviza(reparte(C,m));gru=de*2+la;G=vecinos(G,gru)
            if k.get('onda'):G=ondula(G,k['onda'],r,ch,gru)
            if k.get('dentro'):s=np.linspace(0,1,m);G=G+np.stack([-la*.011,(1-de)*-.012+de*.006,0*la],1)[:,None]*(paso(.70,1.,s)**1.3)[None,:,None]
            if k.get('capas'):s=np.linspace(0,1,m);G=G+np.stack([la*.018,(1-de)*.012-de*.006,0*la],1)[:,None]*(paso(.80,1.,s)*(c>0))[None,:,None]
            if elfa:G=tras_oreja(G)
            G=fuera(G,ch,.0022+capa+gr*.25)
            Z.append((lazo(G,ch,an*(.62 if nom=='rizos' else 1),gr*(1.5 if nom=='rizos' else 1),r,punta=4. if c<2 else 2.6,giro=.35),m))
    if Q:   # Cola: sale del nudo, hace arco y cae por la espalda.
        n=70 if k.get('medio') else 150;an=r.uniform(0,6.28,n);ra=.011*np.sqrt(r.random(n));q=np.array(Q)+np.stack([np.cos(an)*ra,0*ra,np.sin(an)*ra],1);d=norma(np.stack([np.cos(an)*.28,np.full(n,.9),.45+np.sin(an)*.3 if not k.get('medio') else -.55+np.sin(an)*.2],1));C=[q.copy()];ab=np.stack([np.cos(an),0*an,np.sin(an)*0],1)
        for i in range(60):
            d=norma(d+np.array([0,-.035 if i>8 else 0,-.17])+ab*.012);q=q+d*.0075;h,nn=ch.cerca(q);w_=q-h;L=np.linalg.norm(w_,axis=1);dn=np.where((w_*nn).sum(1)<0,-L,L);q=q+nn*np.maximum(0,.004+.010*r.random()-dn)[:,None]*(i>3);C.append(q.copy())
        C=np.stack(C,1);C=[c[:max(6,np.nonzero(c[:,2]<f)[0][0]) if (c[:,2]<f).any() else None] for c,f in zip(C,k['fin']+r.uniform(-.02,.05,n))];G=suaviza(reparte(C,m));G=ondula(G,(.005,.14,1.2),r,ch,np.zeros(n));Z.append((lazo(G,ch,.017,.0075,r,punta=3.,raiz=.5),m))
        aros.append((np.array(Q)+[0,.004,0],np.array([0,.9,.45 if not k.get('medio') else -.3]),.0135))
    return Z,aros

# ---- Recogidos tirantes: todo el pelo va pegado hacia uno o dos nudos altos.
RECOGIDOS={'alta':dict(nudos=[[0,.150,.122]],largo=.330,cola='lisa'),'altatrenza':dict(nudos=[[0,.150,.122]],largo=.330,cola='trenza'),
'doscoletas':dict(nudos=[[.052,.128,.112],[-.052,.128,.112]],largo=.330,cola='lisa'),'mono':dict(nudos=[[0,.176,-.032]],cola='mono'),
'modelo':dict(nudos=[[0,.150,.112]],largo=.800,cola='lisa',onda=(.0130,.170,4.2),abre=.022,pasos=150,m=56,n=250,sueltos=True)}
def cae_cola(Q,d0,ch,k,r,n,largo,radio=.010,abre=.010):
    """Cola: sube desde el nudo, hace arco y cae hasta `largo` por debajo de los ojos."""
    an=r.uniform(0,6.28,n);ra=radio*np.sqrt(r.random(n));d0=norma(np.array(d0,float));u=norma(np.cross(d0,[1,0,0]));v=np.cross(d0,u);ab=u*np.cos(an)[:,None]+v*np.sin(an)[:,None];q=Q+ab*ra[:,None];d=norma(d0+ab*.16);C=[q.copy()];gr=r.uniform(.185,.215,n);aire=.006+.012*r.random(n)
    for i in range(k.get('pasos',95)):
        d=norma(d+np.array([0,0,-1.])*gr[:,None]*(i>2)+ab*k.get('abre',abre)*(i>3)*(i<30));q=q+d*.0075;h,nn=ch.cerca(q);w=q-h;L=np.linalg.norm(w,axis=1);dn=np.where((w*nn).sum(1)<0,-L,L);q=q+nn*np.maximum(0,aire-dn)[:,None]*(i>4);C.append(q.copy())
    C=np.stack(C,1);fin=-largo+r.uniform(-.015,.045,n);return [c[:np.nonzero(c[:,2]<f)[0][0]] if (c[:,2]<f).any() else c for c,f in zip(C,fin)]
def recogido(P,T,U,N,ch,w,nom,r,separados):
    k={**RECOGIDOS[nom],'raya':.016,'vol':.0016};pe=Peine(ch,k);Z=[];aros=[];Qs=np.array(k['nudos'],float);cen=np.array([0,.075,.030])
    for c,(dist,an,gr) in enumerate([(.017,.032,.006),(.014,.017,.004),(.014,.007,.0024)]):
        R,_=separados(P,T,U,N,np.where(w>.45,w,0),dist,r);qi=Qs[(R[:,0]<0).astype(int)] if len(Qs)>1 else np.repeat(Qs,len(R),0)
        G=suaviza(reparte(pe.recoge(R,.0008*c,qi,tira=True,via=True),14),2);Z.append((lazo(G,ch,an,gr,r,punta=9.,cierre=.5,giro=.08,raiz=.35),14))
    for Q in Qs:
        fu=norma(Q-cen);lado=np.sign(Q[0]);d0=norma(fu+np.array([.10*lado,.25,.05]))
        aros.append((Q+d0*.004,d0,.0125))
        if k['cola']=='lisa':
            n=k.get('n',190 if len(Qs)==1 else 120);m=k.get('m',26);o_=k.get('onda',(.0035,.16,1.));x_=1.35 if 'onda' in k else 1.
            for m_,(an,gr) in ((n//2,(.0190,.0080)),(n//2,(.0110,.0050)),(40,(.0035,.0018))):
                G=suaviza(reparte(cae_cola(Q,d0,ch,k,r,m_,k['largo']),m),1);G=ondula(G,o_,r,ch,np.zeros(m_));Z.append((lazo(G,ch,an*x_,gr*x_,r,punta=3.,raiz=.45),m))
        elif k['cola']=='trenza':
            m=110;C=suaviza(reparte(cae_cola(Q,d0,ch,k,np.random.default_rng(1),1,k['largo'],0.,0.),m),6)[0];_,f=ch.cerca(C);f=suaviza(f[None],12)[0];C=C+f*.012;t=norma(np.gradient(C,axis=0));f=norma(f-t*(f*t).sum(1,keepdims=True));l=np.cross(t,f);s=np.linspace(0,1,m);A=.0125*(1-.42*s)*paso(-.03,.06,s);G=[]
            for i in range(3):
                fa=2*np.pi*(s*9.5+i/3)
                for j in range(7):
                    a=2*np.pi*j/7;G.append(C+l*(A*np.sin(fa)+A*.36*np.cos(a))[:,None]+f*(A*.55*np.sin(2*fa)+A*.30*np.sin(a))[:,None])
            G=np.array(G);Z.append((lazo(G,ch,.0098,.0075,r,tam=1.,punta=30.,cierre=.45,giro=.0,raiz=.7),m));e=C[-1];aros.append((C[-4],t[-4],.0080))
            G=suaviza(reparte([e+np.cumsum(np.repeat(norma(np.array([0,0,-1.])+r.normal(0,.10,3))[None],8,0)*.0065,0) for _ in range(26)],8));Z.append((lazo(G,ch,.0070,.0032,r,punta=2.5,raiz=.6),8))
        else:   # Moño: mechones enrollados alrededor del nudo.
            u=norma(np.cross(d0,[1,0,0]));v=np.cross(d0,u);G=[];m=30;s=np.linspace(0,1,m)
            for i in range(120):
                a0=r.uniform(0,6.28);vu=r.uniform(.7,1.15)*2*np.pi;b=r.uniform(-.35,1.35)+.55*np.sin(np.pi*s)*r.uniform(-1,1);ra=.0195;gx=.0150*r.uniform(.90,1.04);th=a0+vu*s;rad=(ra+gx*np.cos(b*2.0))*(1-.10*s);G.append(Q+d0*.020+(u*np.cos(th)[:,None]+v*np.sin(th)[:,None])*rad[:,None]+d0*(gx*1.15*np.sin(b*2.0))[:,None])
            G=np.array(G);q=lazo(G,ch,.0125,.0055,r,punta=6.,raiz=.35,giro=.1);ce=Q+d0*.020;f=norma(G-ce);t=norma(np.gradient(G,axis=1));f=norma(f-t*(f*t).sum(-1,keepdims=True));q['c']=G;q['f']=f;q['l']=np.cross(t,f);Z.append((q,m));aros[-1]=(Q+d0*.003,d0,.0165)
    if k.get('sueltos'):   # Mechones ondulados que enmarcan la cara, como en la lámina.
        F=np.array([[l*x,y,z] for l in(1,-1) for x,y,z in((.022,-.006,.082),(.032,-.002,.080),(.041,.004,.077),(.049,.010,.074),(.056,.020,.074))]);F=ch.cerca(F)[0];L,_,_=pe.cae(F,r.uniform(-.150,-.050,len(F)),.006);Z.append((lazo(ondula(suaviza(reparte(L,22)),(.0085,.085,2.),r,ch,np.zeros(len(L))),ch,.0105,.0042,r,punta=3.),22))
    return Z,aros

# ---- Recogidos normales con trenza ancha: raya, algo de volumen y mechones sueltos junto a la cara.
TRENZADOS={'tespalda':dict(raya=0.,vol=.010),'tlado':dict(raya=-.024,vol=.011),'corona':dict(raya=0.,vol=.008),'tmono':dict(raya=.018,vol=.010)}
def curva_suave(p,m):
    """Curva continua que pasa por los puntos dados, repartida en `m` partes iguales."""
    p=np.array(p,float);q=np.concatenate([p[:1]*2-p[1:2],p,p[-1:]*2-p[-2:-1]]);C=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,24,endpoint=i==len(q)-3)[:,None];a,b,c,d=q[i-1:i+3];C.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return reparte([np.concatenate(C)],m)[0]
def separa(C,ch,aire,n=4):
    """Aparta la trenza de la piel sin perder la suavidad."""
    for _ in range(n):
        h,nn=ch.cerca(C);w=C-h;L=np.linalg.norm(w,axis=1);d=np.where((w*nn).sum(1)<0,-L,L);C=C+nn*np.maximum(0,aire-d)[:,None];C=suaviza(C[None],3)[0]
    return C
def trenza_ancha(C,f,ch,r,A,fin=.55,entra=.05,cierra=False):
    """Trenza de tres cabos llenos; cada cabo es un haz de mechones."""
    m=len(C);t=norma(np.gradient(C,axis=0));f=norma(f-t*(f*t).sum(1,keepdims=True));l=np.cross(t,f);s=np.linspace(0,1,m);e=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];vu=e[-1]/(A*3.7)
    if cierra:vu=round(vu)
    a_=A*(np.ones(m) if cierra else (1-(1-fin)*s**1.4)*paso(-entra,entra,s));G=[]
    for i in range(3):
        fa=2*np.pi*(s*vu+i/3)
        for j in range(9):
            b=2*np.pi*j/9;G.append(C+l*(a_*np.sin(fa)+a_*.44*np.cos(b))[:,None]+f*(a_*.40*np.sin(2*fa)+a_*.30*np.sin(b))[:,None])
    return lazo(np.array(G),ch,A*.72,A*.52,r,punta=40.,cierre=.75,giro=0.,raiz=.75)
def remate(e,t,ch,r,A,n=34,largo=.055):
    G=suaviza(reparte([e+np.cumsum(np.repeat(norma(t+np.array([0,0,-.5])+r.normal(0,.16,3))[None],9,0)*largo/9,0) for _ in range(n)],9));return lazo(G,ch,A*.55,A*.24,r,punta=2.4,raiz=.6)
def trenzado(P,T,U,N,ch,w,nom,r,separados,elfa=False):
    k=TRENZADOS[nom];pe=Peine(ch,k,elfa);Z=[];aros=[];pega=lambda p,a:(lambda h,nn:(h+nn*a)[0])(*ch.cerca(np.array([p],float)));m=150
    if nom=='corona':
        th=np.linspace(0,2*np.pi,m);cen=np.array([0,.088,.040]);C=[]
        for a in th:
            d=np.array([np.sin(a),np.cos(a),.42-.36*np.cos(a)]);d/=np.linalg.norm(d);C.append(ch.b.ray_cast(Vector(cen+d*.4),Vector(-d))[0][:])
        C=np.array(C);x=np.concatenate([C[:-1]]*3);x=suaviza(x[None],10)[0];C=np.concatenate([x[m-1:2*m-2],x[m-1:m]]);f=norma(C-cen);A=.0150;C=C+f*A*.60
    else:
        Q=pega({'tespalda':[0,.175,-.030],'tlado':[.058,.140,-.048],'tmono':[0,.178,-.012]}[nom],.012)
    for c,(dist,an,gr) in enumerate([(.0135,.0240,.0062),(.0105,.0150,.0046),(.0095,.0070,.0028)]):
        R,_=separados(P,T,U,N,np.where(w>.45,w,0),dist,r)
        if nom=='corona':D=((R[:,None]-C[None])**2).sum(-1).argmin(1);q=C[D]-f[D]*A*.45;via=None
        else:q=np.repeat(Q[None],len(R),0);via=True
        G=suaviza(reparte(pe.recoge(R,.0011*c,q,maxi=75,via=via),16),3);Z.append((lazo(G,ch,an,gr,r,punta=9.,cierre=.55,giro=.14,raiz=.30),16))
    if nom=='corona':Z.append((trenza_ancha(C,f,ch,r,A,cierra=True),m))
    elif nom=='tmono':
        d0=norma(np.array([0,.93,-.30]));u=np.array([1.,0,0]);v=np.cross(d0,u);A=.0125;th=np.linspace(0,2*np.pi*2.15,m);ra=.010+.0300*(th/th[-1])**.8;C=Q+d0*(.020-.012*(th/th[-1]))[:,None]+u*(np.cos(th)*ra)[:,None]+v*(np.sin(th)*ra)[:,None];Z.append((trenza_ancha(C,np.repeat(d0[None],m,0),ch,r,A,fin=.95),m))
    else:
        A=.0205
        if nom=='tespalda':C=curva_suave([Q,Q+[0,.012,-.045],Q+[0,.020,-.110],Q+[0,.030,-.190],Q+[0,.030,-.290]],m)
        else:C=curva_suave([Q,[.082,.095,-.092],[.088,.045,-.135],[.080,.000,-.190],[.072,-.020,-.250],[.068,-.022,-.315]],m)
        C=separa(C,ch,A*.80);C[0]=Q;_,f=ch.cerca(C);f=norma(suaviza(f[None],25)[0]);Z.append((trenza_ancha(C,f,ch,r,A),m));t=norma(np.gradient(C,axis=0));aros.append((C[-3],t[-3],A*.62));Z.append((remate(C[-1],t[-1],ch,r,A),9))
    # Mechones sueltos que enmarcan la cara.
    F=np.array([[l*x,y,.075] for l in(1,-1) for x,y in((.040,.002),(.048,.010),(.056,.020))]);F=ch.cerca(F)[0];L,_,_=pe.cae(F,r.uniform(-.105,-.045,len(F)),.004);Z.append((lazo(ondula(suaviza(reparte(L,18)),(.0045,.075,2.),r,ch,np.zeros(len(L))),ch,.0085,.0034,r,punta=3.),18))
    return Z,aros
