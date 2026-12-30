"""Guías de las dos cabezas, con pigmento y fibras en la textura."""
from pathlib import Path
import numpy as np
from PIL import Image
from fichero import SAL,ficha
from pelo_laminas import superficie,unidad,paso,esfera
import melena_lisa as lisa

def textura(hombre):
    from PIL import ImageDraw
    r=np.random.default_rng(907)
    atlas=Image.new('RGBA',(2048,2048))
    for j in range(3):
        for i in range(6):
            celda=Image.new('RGBA',(684,1366))
            dib=ImageDraw.Draw(celda)
            t=np.linspace(0,1,118)
            for k in range(330 if j==0 else 202):
                base=r.uniform(-.48,.48)
                largo=r.uniform(.76,1)-.14*abs(base)
                u=t*largo
                fase=r.uniform(0,6.28)
                ondula=(.048*np.sin(u*17+i)+.033*np.sin(u*24+fase)+.039*np.sin(10*u+fase))*(.5 if hombre else 1)
                x=.5+base*(.79+.1*np.sin(u*13+i)-.57*t**5)+ondula
                x+=r.normal(0,.044)*np.sin(8*u)
                puntos=list(zip(x*684,(.002+u*.994)*1366))
                if hombre:
                    c=np.array([221,218,214] if r.random()<[.30,.48,.77][j] else [76,68,64])
                else:
                    c=np.array(r.choice([[92,39,23],[125,54,34],[158,74,45],[201,109,66]],p=[.26,.39,.29,.06]))
                c=c*r.uniform(.71,1.14)*(1+.12*np.sin(base*29+i))
                for a,b,w in [(0,72,3),(72,98,2),(98,117,1)]:
                    dib.line(puntos[a:b+1],fill=tuple(np.clip(c,0,255).astype(int)),width=w,joint='curve')
            celda=celda.resize((342,683),Image.Resampling.LANCZOS)
            im=np.array(celda)
            t=np.arange(683)[:,None]/683
            if hombre:factor=.73+.38*paso(.01,.32,t)
            else:factor=.31+.76*paso(.01,.16,t)
            im[:,:,:3]=np.clip(im[:,:,:3]*factor[...,None],0,255)
            im[:,:,3]=np.uint8(255*paso(10,135 if j else 72,im[:,:,3].astype(float)))
            atlas.paste(Image.fromarray(im),(i*2048//6,j*2048//3))
    atlas.save(SAL+'mechon_c.png')
    Image.new('RGB',(16,16),(128,128,255)).save(SAL+'mechon_n.png')

def apoyo(v,oz):
    # Separar el pelo hacia la espalda y reducir la caída sobre la parte alta del hombro.
    x,y,z=v.T
    z0=z-oz
    y+=paso(.0,.065,y+.025)*paso(-.065,-.145,z0)*.023
    y+=paso(-.007,.064,z0)*paso(.035,.082,x)*paso(-.01,-.106,y)*.009
    limite=-.117+.005*np.sin(x*246+y*127)-.018*paso(.055,.122,abs(x))-.060*paso(.026,.106,abs(y+.014))
    z+=np.maximum(0,limite-z0)

def rizos(datos,r):
    oz=float(datos['oz'])
    grupos=list(lisa.melena_lisa(datos,largo=.338,raya=.032,volumen=1.074,puntas=.012,crear_atlas=False))
    for j,(v,n,uv,p,f) in enumerate(grupos):
        if j==2:
            f=f[:36*26]
            v,n,uv=[a[:38*26] for a in (v,n,uv)]
        t=(np.arange(len(v))%(112 if j<2 else 38)//(4 if j<2 else 2))/(27 if j<2 else 18)
        fase=np.repeat(r.uniform(0,6.28,len(v)//(112 if j<2 else 38)),112 if j<2 else 38)
        k=paso(0,.35,t)
        ang=t*20+fase*(.25 if not j else 1)
        v+=n*((.003 if not j else .006)*k*np.sin(ang))[:,None]
        v[:,1]+=.005*k*np.cos(ang)
        v[:,0]+=.005*k*np.sin(ang+.6)
        v[:,2]+=.012*k*t**4*np.sin(fase*4)
        # Al llegar a la línea del trapecio la melena se abre hacia atrás.
        v[:,1]+=paso(.105,.026,abs(v[:,0]))*paso(oz-.065,oz-.163,v[:,2])*.029
        if j==0:
            uv[:,1]=uv[:,1]% (1/3)
        if j==1:
            uv[:,1]=uv[:,1]%(1/3)+1/3
        if j<2:
            m=v.reshape(-1,28,4,3)
            eje=m.mean(2,keepdims=True)
            m[:]=eje+(m-eje)*((1-.94*paso(.73,1,t))*(1 if not j else .72)).reshape(-1,28,4,1)
            v[:,2]+=t**4*(.011+.017*np.sin(3*fase))
            uv[:,1]+=.019*t
        else:
            v[:,2]+=.011*t**5
        v[:,1]+=paso(.022,.08,v[:,0])*paso(-.044,-.102,v[:,1])*paso(.08,.02,v[:,2]-oz)*.041
        apoyo(v,oz)
        yield v,n,uv,f
    # Tirabuzones de diámetro variable sobre las guías exteriores.
    v,n,uv,_,_=grupos[1]
    for i in range(50):
        ind=(i*17%64)*112+1+np.arange(28)*4
        t=np.linspace(0,1,28)
        a=t*r.uniform(22,26)+r.uniform(0,6.28)
        normal=n[ind]
        b=unidad(np.cross(normal,np.gradient(v[ind],axis=0)))
        centro=v[ind]+paso(.0,.37,t)[:,None]*(normal*(.013+.009*np.cos(a[:,None]))+b*.009*np.sin(a[:,None]))
        lados=.0039*b*(1-.79*t[:,None]**6)
        puntos=np.stack((centro-lados,centro+lados),1).reshape(-1,3)
        puntos[:2]=v[ind[0]-1:ind[0]+1]
        tex=np.stack([np.broadcast_to([.23,.77],(28,2))+r.integers(6),np.repeat((.02+.95*t+r.integers(3))[:,None],2,axis=1)],2).reshape(-1,2)/[6,3]
        q=np.arange(27)[:,None]*2
        apoyo(puntos,oz)
        yield puntos,normal.repeat(2,0),tex,np.vstack([q+[0,1,2],q+[1,3,2]])

def ondas(datos,r):
    """Bandas de la entrada a la nuca sobre una cuadrícula de rayos del cráneo."""
    oz=float(datos['oz'])
    centro=np.array([0.,ficha.craneo,oz+.012])
    # La coordenada transversal va de una patilla a la otra.
    def direccion(u,t):
        a=abs(u)
        inicio=np.interp(a,[0,.25,.49,.64,.78,.9,1],[40,41,46,45,33,18,-16])
        fin=np.interp(a,[0,.54,.78,.91,1],[216,211,198,174,151])
        alt=np.radians(inicio+t*(fin-inicio))
        lat=u*(1.19+.44*np.sin(t*np.pi))
        return np.stack((np.sin(lat),-np.cos(lat)*np.cos(alt),np.cos(lat)*np.sin(alt)),axis=-1)
    u,t=np.meshgrid(np.linspace(-1,1,55),np.linspace(0,1,44))
    d=direccion(u,t)
    base=superficie(datos,centro,d.reshape(-1,3)).reshape(d.shape)
    # Separar el nacimiento de las orejas.
    base[:,:,0]=np.clip(base[:,:,0],-.077,.077)
    def banda(a,b,c,h,capa,m):
        t,w=np.meshgrid(np.linspace(0,1,m+1),np.linspace(0,1,3),indexing='ij')
        u=a+(w-.5)*b
        fase=r.uniform(0,6.28)
        s=c+h*t
        s+=.014*np.sin(23*u+3)*paso(.19,0,s)+.009*np.sin(61*u)*paso(.12,0,s)
        s+=.009*np.sin(29*u)*paso(.83,1,s)
        u+=.043*np.sin(s*26+a*8)*np.sin(np.pi*t)+.028*np.sin(fase+t*8)*t
        u=np.clip(u,-1,1)
        s=np.clip(s,0,1)
        i,j=(u+1)*27,s*43
        x,y=np.minimum(i.astype(int),53),np.minimum(j.astype(int),42)
        k,l=(i-x)[...,None],(j-y)[...,None]
        v=(1-l)*((1-k)*base[y,x]+k*base[y,x+1])+l*((1-k)*base[y+1,x]+k*base[y+1,x+1])
        n=unidad((v-centro)/[.077**2,.101**2,.106**2])
        frente=paso(.55,0,s)*paso(.95,.4,abs(u))
        ancho=paso(.99,.45,abs(u))
        altura=(.005+.006*ancho+.009*frente+.0045*np.sin(26*s+u*8+fase)*ancho)
        altura*=paso(0,.22,t)*(.69+.21*capa)*paso(0,.11,s)*(.18+.82*paso(1,.79,s))
        altura+=.0025*np.sin(t*9+fase)*np.sin(t*np.pi)
        v+=altura[...,None]*n
        v[:,:,1]+=.017*frente*paso(.0,.13,s)
        v[:,:,2]-=.027*paso(.79,1,abs(u))*paso(.02,.25,s)*paso(.95,.50,s)
        v[:,:,2]+=.004*np.sin(s*31+u*15+fase)*paso(0,.13,s)*frente
        v[:,:,0]+=.009*np.sin(19*s+fase)*frente*paso(0,.1,s)
        celda=r.integers(6)
        fila=2 if abs(a)>r.uniform(.58,.84) and c<.56 else int(c<r.uniform(.22,.72))
        uv=np.stack(((celda+.04+.92*w)/6,(fila+.01+t*.976)/3),-1)
        idx=np.arange(t.size).reshape(t.shape)[:-1,:-1].ravel()[:,None]
        f=np.vstack([idx+[0,1,3],idx+[1,4,3]])
        yield v.reshape(-1,3),n.reshape(-1,3),uv.reshape(-1,2),f
    for i in range(34):
        yield from banda(-1+(i+.5)/17,.135,0,1,0,24)
    for capa in (1,2):
        for j in range(6):
            for i in range(23):
                a=(i+r.random())*2/23-1
                c=j*.144+r.uniform(-.071,.054)
                yield from banda(a,.168,c,.31+r.random()*.07,capa,12)
    for i in range(30):
        yield from banda(r.uniform(-1,1),.036,0,.18,1,9)

def genera():
    datos=dict(np.load(SAL+'anatomia.npz'))
    r=np.random.default_rng(413)
    grupos=list((ondas if ficha.barba else rizos)(datos,r))
    v,n,uv=[np.vstack(a) for a in list(zip(*grupos))[:3]]
    f=np.vstack([g[3]+k for g,k in zip(grupos,np.cumsum([0]+[len(g[0]) for g in grupos[:-1]]))])
    tri=v[f]
    mal=(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])*n[f].mean(1)).sum(1)<0
    f[mal]=f[mal,::-1]
    uv[:,1]=1-uv[:,1]
    assert len(f)<=18000
    print('Triángulos de pelo',len(f))
    np.savez(SAL+'caida.npz',v=v,normal=n,uv=uv,caras=f)
    textura(ficha.barba)

if __name__=='__main__':genera()
