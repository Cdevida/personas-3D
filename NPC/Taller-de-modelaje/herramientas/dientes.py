"""Dentadura propia: 24 dientes modelados uno a uno sobre la encía de HM08, con anchos y altos de una boca adulta sana."""
import numpy as np
def islas(z):
    pa=list(range(len(z['v'])))
    def r(i):
        while pa[i]!=i:pa[i]=pa[pa[i]];i=pa[i]
        return i
    for f in z['f']:
        for k in f[1:]:pa[r(k)]=r(f[0])
    g=np.array([r(i) for i in range(len(pa))]);return [np.nonzero(g==k)[0] for k in np.unique(g)]
# ancho, alto, fondo en el cuello, fondo en el borde, subida del borde y punta (mm), del centro hacia atrás
ARRIBA=[(8.3,9.9,6.6,2.0,0,0),(6.5,8.8,6.0,1.9,.55,0),(7.4,9.6,7.4,2.8,.10,.9),(6.9,8.3,8.4,5.4,.75,.6),(6.7,7.8,8.6,5.8,1.05,.4),(9.4,7.2,10.,8.0,1.35,.2)]
ABAJO=[(5.3,6.9,5.6,1.8,0,0),(5.8,6.9,5.8,1.9,.05,0),(6.7,7.4,7.0,2.6,-.15,.8),(6.9,6.9,7.4,5.0,.30,.5),(7.0,6.7,8.0,5.8,.45,.3),(10.,6.4,9.6,8.0,.8,.2)]
def pieza(w,h,dc,db,punta,n=16,m=10):
    """Un diente: x a lo ancho, y fondo (0 = cara de delante), z desde el borde (0) hacia la raíz. En mm."""
    s=np.r_[0,.025,.075,.16,np.linspace(.28,1.2,m-4)];a=np.linspace(0,2*np.pi,n,endpoint=False);V=[]
    sg=lambda x,p:np.sign(x)*np.abs(x)**p
    for k in s:
        an=w/2*np.interp(k,[0,.025,.075,.16,.32,1,1.2],[.80,.91,.965,.99,1,.84,.76]);fo=np.interp(k,[0,.025,.075,.16,.5,1,1.2],[.45*db,.78*db,.95*db,1.05*db,.5*(db+dc),dc,.95*dc])
        fr=-.42*np.sin(np.pi*min(k,1.)**.8)+(.30 if k==0 else .10 if k<.03 else 0)+2.4*max(k-.86,0)/.34;x=an*sg(np.cos(a),.62);y=fr+fo/2+fo/2*sg(np.sin(a),.80);q=np.abs(x)/(w/2)
        V.append(np.stack([x,y,k*h+(1-min(k/.5,1))*(punta*q**1.3+.55*q**7)],1))
    V=np.concatenate(V);F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)];c=len(V);V=np.r_[V,[V[:n].mean(0)]];F+=[(c,(j+1)%n,j) for j in range(n)];return V,F,np.r_[np.repeat(s,n),0]
def fila(T,x0,y0,zi,arriba,a,b):
    V,F,C=[],[],[];k=0;t=np.linspace(0,1.5,4000);cx,cy=a*np.sin(t),y0+b*(1-np.cos(t));L=np.r_[0,np.cumsum(np.hypot(np.diff(cx),np.diff(cy)))]*1000
    for l in(1,-1):
        d=0
        for w,h,dc,db,su,pu in T:
            p=np.interp(d+w/2,L,t);d+=w;q,f,s=pieza(w*.988,h,dc,db,pu);tx,ty=a*np.cos(p),b*np.sin(p);m=np.hypot(tx,ty);tx,ty=tx/m,ty/m          # tangente y, hacia dentro, su normal
            g=q/1000;P=np.stack([a*np.sin(p)+g[:,0]*tx-g[:,1]*ty,y0+b*(1-np.cos(p))+g[:,0]*ty+g[:,1]*tx,(zi+su/1000+g[:,2]) if arriba else (zi-su/1000-g[:,2])],1);P[:,0]=P[:,0]*l+x0
            V.append(P);F+=[tuple(i+k for i in (e if (l>0)==arriba else e[::-1])) for e in f];k+=len(P)
            C.append(np.stack([np.interp(s,[0,.12,.6,1.05],c) for c in([.93,.985,1.,.97],[.945,.985,.985,.90],[.97,.985,.955,.79])],1))
    return np.concatenate(V),F,np.concatenate(C)
def dentadura(z,abrir):
    """Separa la encía y pone los dientes nuevos en su sitio. Las expresiones se llevan con el movimiento medido en los antiguos."""
    I=islas(z);I.sort(key=len);enc=I[-1];I=I[:-1];v=z['v'];h=np.linalg.norm(z['D'][:,abrir],axis=1);lim=h.max()*.35;S=np.concatenate([i for i in I if h[i].mean()<=lim]);B=np.concatenate([i for i in I if h[i].mean()>lim]);O=[]
    if len(I)==32 and any(np.min(abs(v[idx,0]))>=.006 for idx in (S,B)):
        # Descontar la compensación del labio y la mandíbula introducida al abrir.
        # En HM08 los dieciséis dientes fijos apenas se desplazan antes del ajuste.
        d=z['D'][:,abrir]
        quietos=np.linalg.norm(d-[0,-.0005,-.0015],axis=1)
        orden=sorted(I,key=lambda i:quietos[i].mean())
        S,B=np.concatenate(orden[:16]),np.concatenate(orden[16:])
    for idx,T,ar,a,b in((S,ARRIBA,True,.0254,.051),(B,ABAJO,False,.0243,.050)):
        q=v[idx];c=np.abs(q[:,0])<.006;zi=q[c,2].min() if ar else q[c,2].max();V,F,C=fila(T,0,q[:,1].min()+(0 if ar else .0011),zi,ar,a,b)
        M=np.c_[q-q.mean(0),np.ones(len(q))];co=np.linalg.lstsq(M,z['D'][idx].reshape(len(q),-1),rcond=None)[0];D=(np.c_[V-q.mean(0),np.ones(len(V))]@co).reshape(len(V),-1,3)
        O.append(dict(z,n='esmalte',mat='esmalte',v=V,f=F,uv=np.zeros((sum(map(len,F)),2)),w=np.repeat(z['w'][:1],len(V),0),D=D,col=C,nor=None,NV=None))
    k=np.zeros(len(v),bool);k[enc]=True;ok=np.array([k[f[0]] for f in z['f']]);qu=np.repeat(ok,[len(f) for f in z['f']]);nu=-np.ones(len(v),int);nu[enc]=np.arange(len(enc))
    g=dict(z,v=v[enc],f=[tuple(int(nu[i]) for i in f) for f,s in zip(z['f'],ok) if s],uv=np.asarray(z['uv'])[qu],w=z['w'][enc],D=z['D'][enc],nor=None,NV=None);return [g]+O

def marfil(piezas,ojos):
    """Sombra en los cantos interdentales y bajo el labio, sobre las dos filas preparadas."""
    from fichero import ficha
    contraste=.065 if getattr(ficha,"militar",False) or getattr(ficha,"civil",False) else .30 if getattr(ficha,'suap',False) else .58
    filas=[z for z in piezas if z['n']=='esmalte']
    arriba,abajo=sorted(filas,key=lambda z:z['v'][:,2].mean(),reverse=True)
    for z in piezas:
        if z['n']=='piel':
            x,y,h=z['v'].T
            mejilla=np.exp(-((abs(x)-.038)/.017)**2-((h-ojos+.030)/.016)**2)*np.clip((-y-.058)/.046,0,1)
            z['D']=z['D'].copy()
            z['D'][:,8]+=mejilla[:,None]*[0,-.0012,.0027]
        elif z['n']=='dientes':
            z['v']=z['v']+[0,.0036,0]
            x,y,h=z['v'].T
            k=np.clip((h-arriba['v'][:,2].min())/.005,0,1)*np.clip((-.116-y)/.025,0,1)
            z['col']=np.array([.062,.028,.026])+k[:,None]*[.50,.34,.29]
            z['D']=z['D'].copy()
            inferior=z['v'][:,2]<arriba['v'][:,2].min()
            z['D'][inferior,8]=[0,.004,-.0063]
            z['D'][~inferior,8]=[0,-.0009,-.0020]
        elif z['n']=='esmalte':
            sup=z is arriba
            v=z['v'].copy()
            sombra=np.ones(len(v))
            for j,idx in enumerate(islas(z)):
                p=v[idx]
                centro=p.mean(0)
                eje=np.linalg.svd(p[:16]-p[:16].mean(0),full_matrices=False)[2][0]
                if getattr(ficha,"suap",False) or getattr(ficha,"militar",False) or getattr(ficha,"civil",False):
                    v[idx]+=(.069 if getattr(ficha,"militar",False) or getattr(ficha,"civil",False) else .034)*((p-centro)@eje)[:,None]*eje
                lateral=abs((p-centro)@eje)
                lateral/=max(lateral.max(),1e-6)
                altura=abs(p[:,2]-centro[2])
                raiz=np.clip((p[:,2]-centro[2])*(1 if sup else -1)/.006,0,1)
                sombra[idx]=(1-contraste*lateral**4)*(1-.53*raiz)*(1-.41*(abs(centro[0])/.025)**2)*(.98-.025*(j%3))
            v[:,1]+=.003 if sup else .005
            if sup:v[:,2]+=.0001+.0018*(v[:,0]/.023)**2
            else:v[:,2]-=.0043
            z['v']=v
            z['D']=z['D'].copy()
            z['D'][:,8]=[0,0,-.0012] if sup else [0,.001,-.0060]
            z['D'][:,7]=[0,0,0] if sup else [0,.005,-.022]
            z['col']=z['col']*sombra[:,None]*(.405 if sup else .19)*[1.,.945,.84]
    # Fondo palatino curvado tras las dos arcadas, antes de la cara interior del cuello.
    x=np.linspace(-.029,.029,11)
    y=arriba['v'][:,1].min()+.014+.009*(x/.029)**2
    z0=arriba['v'][:,2].min()
    v=np.concatenate([np.stack([x,y,np.full_like(x,z0+h)],1) for h in (-.032,-.018,-.003,.014,.021)])
    f=[(i,i+1,i+12,i+11) for i in range(44) if i%11!=10]
    piezas.append(dict(arriba,n='paladar',mat='paladar',v=v,f=f,col=None,nor=None,NV=None,sub=False,D=None,
                       w=np.repeat(arriba['w'][:1],len(v),0),uv=np.zeros((4*len(f),2))))
