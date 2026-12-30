"""Arrugas de expresión con relieve: la malla se afina solo donde hacen falta y el surco va atado a cada gesto. En reposo no se ven."""
import numpy as np
from cuerpo import Sup,normales
def curvas(S,desfase=0):
    L=[];ap=lambda P:S.cerca(np.array(P,float)+[0,0,desfase])[0]
    def fino(P,n=40):P=np.array(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return np.stack([np.interp(np.linspace(0,d[-1],n),d,P[:,k]) for k in range(3)],1)
    for l in(1,-1):
        # patas de gallo: desiguales en largo y fuerza a cada lado
        for (an,lar,h,cu),m in zip(((30,.0125,.72,.10),(9,.0165,.98,.02),(-14,.0155,.92,-.10),(-36,.0115,.62,-.20)),(1,.94,1.05,.9) if l>0 else (.92,1.06,.95,1.05)):
            a=np.radians(an);w=np.linspace(.0050,.0050+lar*m,9);k=(w-w[0])/lar;L.append((fino(ap([[l*(.0440+.62*c*np.cos(a)),-.1315+.78*c*np.cos(a),1.6290+c*np.sin(a)+cu*lar*j*j] for c,j in zip(w,k)])),h/1000*m,.00062,dict(sonrisa=1.,entornar=.45)))
        # pliegues bajo el ojo
        for x0,x1,ba,h in((.0190,.0440,.0100,.50),(.0235,.0455,.0138,.33)):
            x=np.linspace(x0,x1,11);L.append((fino(ap([[l*c,-.150,1.6290-ba*np.sqrt(max(1-((c-.0305)/.0185)**2*.62,0))] for c in x])),h/1000,.00075,dict(sonrisa=1.,entornar=.4)))
        # surco de la nariz a la boca, ancho y suave
        L.append((fino(ap([[l*.0170,-.142,1.5990],[l*.0225,-.143,1.5950],[l*.0290,-.140,1.5870],[l*.0335,-.136,1.5775],[l*.0350,-.133,1.5680]])),.00062,.00125,dict(sonrisa=1.,disgusto=.7)))
        # lados del puente de la nariz
        for z,h in((1.6235,.32),(1.6190,.24)):L.append((fino(ap([[l*.0035,-.160,z+.0010],[l*.0070,-.155,z],[l*.0105,-.150,z-.0022]])),h/1000,.00065,dict(sonrisa=.8,disgusto=1.4)))
    return L
def distancia(V,P):
    d=np.linalg.norm(V[:,None]-P[None],axis=2);i=d.argmin(1);t=i/(len(P)-1);return d[np.arange(len(V)),i],t
def cerca_de(V,L,R):
    m=np.zeros(len(V),bool)
    for P,h,s,_ in L:
        c=np.nonzero(np.linalg.norm(V-P.mean(0),axis=1)<.035)[0]
        if len(c):m[c]|=distancia(V[c],P)[0]<R*s/.0007
    return m
def afina(z,L):
    """Parte solo los triángulos cercanos a cada arruga. Reparto exacto por aristas: ni caras de muchos lados ni grietas."""
    T,C=[],[];k=0
    v=z['v']
    for a in z['f']:
        g=1 if len(a)==4 and np.linalg.norm(v[a[1]]-v[a[3]])<np.linalg.norm(v[a[0]]-v[a[2]]) else 0;n=len(a)      # por la diagonal corta: en la oreja la larga deja picos
        for i in range(1,n-1):t=(g,(g+i)%n,(g+i+1)%n);T.append(tuple(a[q] for q in t));C.append(tuple(k+q for q in t))
        k+=len(a)
    T=np.array(T);U=np.asarray(z['uv'])[np.array(C)];at={q:z[q] for q in('v','w','D','NV')}
    for _ in range(5):
        v=at['v'];cen=v[T].mean(1);e=np.stack([T,np.roll(T,-1,1)],-1);l=np.linalg.norm(v[e[...,0]]-v[e[...,1]],axis=-1);m=cerca_de(cen,L,.0013)[:,None]&(l>.00118)|cerca_de(cen,L,.0032)[:,None]&(l>.0036)
        es=np.sort(e,-1);ke=es[...,0]*len(v)+es[...,1];par=np.unique(ke[m])
        if not len(par):break
        a,b=par//len(v),par%len(v);po=np.searchsorted(par,ke);po[po==len(par)]=0;hay=par[po]==ke;M=np.where(hay,po+len(v),-1)
        at={q:np.concatenate([x,(x[a]+x[b])/2]) for q,x in at.items()};NT,NU=[],[]
        for t,uu,mm in zip(T,U,M):
            n=(mm>=0).sum()
            if n==0:NT.append(t);NU.append(uu);continue
            r=0
            if n==1:r=int(np.argmax(mm>=0))
            elif n==2:r=(int(np.argmin(mm>=0))+1)%3
            t,uu,mm=np.roll(t,-r),np.roll(uu,-r,0),np.roll(mm,-r);h=[(uu[i]+uu[(i+1)%3])/2 for i in range(3)]
            if n==1:Q=[((t[0],mm[0],t[2]),(uu[0],h[0],uu[2])),((mm[0],t[1],t[2]),(h[0],uu[1],uu[2]))]
            elif n==2:Q=[((mm[0],t[1],mm[1]),(h[0],uu[1],h[1])),((t[0],mm[0],mm[1]),(uu[0],h[0],h[1])),((t[0],mm[1],t[2]),(uu[0],h[1],uu[2]))]
            else:Q=[((t[0],mm[0],mm[2]),(uu[0],h[0],h[2])),((mm[0],t[1],mm[1]),(h[0],uu[1],h[1])),((mm[2],mm[1],t[2]),(h[2],h[1],uu[2])),((mm[0],mm[1],mm[2]),(h[0],h[1],h[2]))]
            for x,y in Q:NT.append(np.array(x));NU.append(np.array(y))
        T,U=np.array(NT),np.array(NU)
    n=at['NV'];at['NV']=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);return dict(z,**at,f=[tuple(map(int,t)) for t in T],uv=U.reshape(-1,2),nor=None)
def surcos(z,L,nombres):
    """Suma el relieve a las expresiones: surco y dos lomos, que se apagan en las puntas."""
    v,n=z['v'],z['NV'];z['D']=z['D'].copy()
    for P,h,s,G in L:
        c=np.nonzero(np.linalg.norm(v-P.mean(0),axis=1)<.035)[0];d,t=distancia(v[c],P);ap=np.clip(np.sin(np.pi*np.clip(t*.92+.04,0,1)),0,1)**.7;p=(-np.exp(-(d/s)**2)+.42*np.exp(-((d-2.1*s)/(1.05*s))**2))*h*ap*(d<6*s)
        for k,w in G.items():z['D'][c,nombres.index(k)]+=n[c]*(p*w)[:,None]
    return z
