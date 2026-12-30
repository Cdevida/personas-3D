"""Bota de servicio: horma por función implícita, suela, puntera, lengüeta y cordones. Pie izquierdo; el derecho es su espejo."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cuerpo import *
import openvdb
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def bota(x,q):
    pie=x[cuerpo][(W[cuerpo][:,[31,32]].sum(1)>.5)]
    d=u((q[32]-q[31])*[1,1,0]);l=np.array([-d[1],d[0],0]);l=l if l[0]>0 else -l      # l: hacia fuera
    o=np.array([q[31][0],q[31][1],0]);loc=lambda a:np.stack([(a-o)@l,(a-o)@d,a[:,2]],1)
    P=loc(pie);y0,y1=P[:,1].min()-.007,P[:,1].max()+.011;L=y1-y0
    print('pie',P.min(0).round(3),P.max(0).round(3))
    t=np.linspace(0,1,13)
    # Contorno de la planta: borde de dentro y de fuera, de talón a puntera.
    fuera=np.array([.0,.022,.029,.031,.031,.033,.037,.042,.046,.046,.041,.029,.0]);dentro=np.array([.0,-.022,-.029,-.030,-.028,-.027,-.030,-.036,-.042,-.045,-.043,-.031,.0])
    fuera[1:-1]+=.003;dentro[1:-1]-=.003
    eje=np.array([0,0,0,0,.001,.002,.002,.001,-.001,-.003,-.005,-.007,-.008])
    alto=np.array([.060,.074,.090,.100,.106,.104,.096,.083,.071,.062,.057,.052,.038])
    cx=np.median(P[:,0])*0+.002
    SUELA=.028
    h=.0022;lo=np.array([-.075,y0-.02,-.004]);hi=np.array([.075,y1+.02,.225]);n=((hi-lo)/h).astype(int);g=[lo[i]+h*np.arange(n[i]) for i in range(3)]
    X,Y,Z=np.meshgrid(*g,indexing='ij');T=(Y-y0)/L
    f=lambda a:np.interp(T,t,a)
    a,b=(f(fuera)-f(dentro))/2,(f(fuera)+f(dentro))/2+f(eje)+cx;H=f(alto)
    dentroT=np.sqrt(np.clip(1-np.clip(np.abs(2*T-1),0,1)**7,1e-4,1));a=np.maximum(a,.004)*dentroT+1e-4
    zz=np.clip((Z-SUELA)/np.maximum(H-SUELA,.006),0,None)
    empeine=(np.abs((X-b)/a)**2.5+zz**2.1)**(1/2.3)-1;empeine*=np.minimum(a,(H-SUELA)*1.1);empeine=np.where((T<0)|(T>1),np.maximum(empeine,.01+np.abs(np.clip(T,0,1)-T)*L),empeine)
    # Caña alrededor del tobillo.
    ca=np.interp(Z,[.03,.07,.10,.14,.19,.23],[.034,.0365,.037,.039,.045,.048]);cb=np.interp(Z,[.03,.07,.10,.14,.19,.23],[.043,.048,.049,.050,.054,.056]);cy=np.interp(Z,[.03,.10,.23],[-.012,-.008,-.012])
    cana=(np.abs((X-cx)/ca)**2.2+np.abs((Y-cy)/cb)**2.2)**(1/2.2)-1;cana*=ca
    S=smin(empeine,cana,.022);S=np.maximum(S,SUELA-.004-Z);S=np.maximum(S,Z-.205)
    # Collarín acolchado y arrugas de flexión.
    S-=.0022*np.exp(-((Z-.190)/.007)**2)+.0016*np.exp(-((Z-.172)/.006)**2)
    for k,(yy,am) in enumerate([(.62,.0011),(.655,.0013),(.69,.0010)]):S+=am*np.exp(-((T-yy-.03*np.abs(X)/.04)/.008)**2)*(Z>SUELA+.008)
    # Puntera y contrafuerte cosidos: un escalón de cuero.
    S-=.0009*paso(.765,.775,T+.02*(1-np.abs(X)/.05))+.0009*paso(.27,.262,T+(Z-.05)*.5)*(Z<.1)
    G_=openvdb.FloatGrid();G_.copyFromArray(S.astype('f'));v,fq=G_.convertToQuads(isovalue=0.);v=v*h+lo;fq=fq[:,::-1]
    e=vecinos(fq,len(v));v=alisa(v,e,3,.5)
    mundo=lambda a:o+np.outer(a[:,0],l)+np.outer(a[:,1],d)+np.outer(a[:,2],[0,0,1])
    piezas=[]
    # Orientación
    vol=lambda v,f:np.einsum('ij,ij->i',v[tris(f)[:,0]],np.cross(v[tris(f)[:,1]],v[tris(f)[:,2]])).sum()
    if vol(v,fq)<0:fq=fq[:,::-1]
    piezas.append(('cuero',v,[tuple(a) for a in fq]))
    # Suela: contorno extruido con escalón, tacón y tacos.
    s=np.linspace(0,1,64);ex=lambda q,m:np.interp(s,t,q)
    def contorno(m,ini=0.,fin=1.):
        ss=np.linspace(ini,fin,46);k=np.sqrt(np.clip(1-np.abs(2*ss-1)**7,0,1));A=(np.interp(ss,t,fuera)-np.interp(ss,t,dentro))/2;B=(np.interp(ss,t,fuera)+np.interp(ss,t,dentro))/2+np.interp(ss,t,eje)+cx;A=np.maximum(A,.012)*k+m
        yy=y0+ss*L+np.linspace(-1,1,46)*m
        return np.concatenate([np.stack([B+A,yy],1),np.stack([B-A,yy],1)[::-1]])
    def anillos(cs,zs,tapa=True):
        n=len(cs[0]);v=np.concatenate([np.c_[c,np.full(n,z) if np.isscalar(z) else z] for c,z in zip(cs,zs)]);f=[]
        for r in range(len(cs)-1):
            for i in range(n):j=(i+1)%n;f.append((r*n+i,r*n+j,(r+1)*n+j,(r+1)*n+i))
        if tapa:
            m=n//2
            for r in(0,len(cs)-1):
                q=[(r*n+i,r*n+i+1,r*n+n-2-i,r*n+n-1-i) for i in range(m-1)];f+=q if r else [a[::-1] for a in q]
        if vol(v,[a for a in f if len(a)==4])<0:f=[a[::-1] for a in f]
        return v,f
    def alza(c,z):yy=(c[:,1]-y0)/L;return z+.010*np.clip((yy-.80)/.2,0,1)**2
    c0=[contorno(m) for m in(-.002,.0035,.0048,.0048,.0030,.0030,.0045,.0040)];zs=[.034,.0335,.032,.0275,.0265,.0245,.0235,.010]
    piezas.append(('suela',*anillos(c0,[alza(c,z) for c,z in zip(c0,zs)])))
    tac=[contorno(m,0,.29) for m in(.0035,.0042,.0030)];piezas.append(('suela',*anillos(tac,[.0112,.003,.000])))
    pl=[contorno(m,.42,1.) for m in(.0030,.0036,.0024)];piezas.append(('suela',*anillos(pl,[alza(c,z) for c,z in zip(pl,(.0112,.003,.0004))])))
    # Costura, ojales y cordones sobre la horma.
    H_=Sup(v,[tuple(a) for a in fq])
    def sobre(xx,yy,zz,aire):
        """Rayo desde delante y arriba hacia el tobillo."""
        a=np.array([xx,yy,zz]);return a
    frente=[]
    for z in np.linspace(.060,.172,60):
        yy=np.interp(z,[.060,.085,.110,.172],[.088,.060,.047,.045]);D=u(np.array([0,-1.,-np.interp(z,[.06,.10,.13],[1.6,.5,0])]));P0_=np.array([0,yy,z])-D*.10;frente.append((P0_,D))
    frente=np.array(frente)
    def punto(k,lat,aire):
        i=np.clip(k,0,59);a=frente[int(i)];r=H_.rayo(a[0]+[cx+lat,0,0],a[1]);return r[0]+r[1]*aire if r[0] is not None else None
    def tubo(C,r,n=6,tapa=True):
        C=np.array(C);t_=u(np.gradient(C,axis=0));a=u(np.cross(t_,[.13,.21,.97]));b_=np.cross(t_,a);an=np.linspace(0,2*np.pi,n,endpoint=False);r=np.broadcast_to(r,(len(C),))
        v=(C[:,None]+r[:,None,None]*(np.cos(an)[None,:,None]*a[:,None]+np.sin(an)[None,:,None]*b_[:,None])).reshape(-1,3);f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(C)-1) for j in range(n)];return v,f
    filas=np.linspace(6,57,8)
    for i,k in enumerate(filas):
        w_=.0135+.0015*np.sin(i)
        a=[punto(k,lat,.0018) for lat in np.linspace(-w_,w_,9)]
        if all(z is not None for z in a):piezas.append(('cordón',*tubo(a,.0017)))
        if i<len(filas)-1:
            for sg in(-1,1):
                a=[punto(k+(filas[i+1]-k)*s_,sg*w_*(1-2*s_),.0030+.0008*sg) for s_ in np.linspace(0,1,9)]
                if all(z is not None for z in a):piezas.append(('cordón',*tubo(a,.0016)))
        for sg in(-1,1):
            c_=punto(k,sg*(w_+.001),.0008)
            if c_ is not None:an=np.linspace(0,2*np.pi,11);_,nn,_=H_.cerca(c_[None]);e1=u(np.cross(nn[0],[0,0,1.]));e2=np.cross(nn[0],e1);piezas.append(('ojal',*tubo([c_+.0030*(np.cos(t_)*e1+np.sin(t_)*e2) for t_ in an],.0009,5)))
    for sg in(-1,1):   # Vuelta de la tapeta, cosida a los lados de los cordones.
        a=[punto(k,sg*.021,.0002) for k in np.linspace(3,59,30)];a=[z for z in a if z is not None];piezas.append(('cuero',*tubo(a,.0011,5)))
    r=[]
    for n_,v_,f_ in piezas:
        r.append((n_,mundo(np.asarray(v_)),f_,'I'))
        m=mundo(np.asarray(v_))*[-1,1,1];r.append((n_,m,[tuple(a)[::-1] for a in f_],'D'))
    # Comprobar mano: el espejo local puede invertir la orientación.
    if np.linalg.det(np.stack([l,d,[0,0,1]]))<0:r=[(a,b_,[tuple(z)[::-1] for z in c],e_) for a,b_,c,e_ in r]
    return r
if __name__=='__main__':
    import sys;from escena import *;s=escena(900,700,48);luces(s)
    v,p,y,Q,q,x,dz=persona();print('ALTURA',x[cuerpo,2].max(),v[cuerpo,2].max())
    col={'cuero':((.012,.012,.013),.42),'suela':((.01,.01,.01),.75),'cordón':((.02,.02,.02),.8),'ojal':((.05,.05,.05),.35)};M={}
    for n,(c,r) in col.items():
        m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=r;b.inputs['Base Color'].default_value=(*c,1);M[n]=m
    for n,a,f,l in bota(x,q):malla(n,a,f,None,M[n])
    malla('cuerpo',x,fs)
    S=sys.argv[-1];c=(.13,-.07,.1)
    for i,d in enumerate([(.9,-1,.45),(1,.05,.08),(0,-1,.25)]):foto(s,f'{S}{i}.png',c,d,.34)
