"""Melena lisa con raya lateral. Medidas en metros, ejes de Blender."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from pelo_laminas import superficie,unidad,paso

registro=Path('Registro/melena-miriam')
colores_base=('#2a1e18','#513b2f','#805d43','#978e83')
def atlas(colores=colores_base,canas=(.05,.25,.60),muestra=False):
    """Seis mechones de 34 mm por familia. Color y canas integrados en el RGBA."""
    paleta=np.array([list(bytes.fromhex(c.lstrip('#'))) for c in colores])
    imagen=Image.new('RGBA',(2048,2048))
    for j,porcentaje in enumerate(canas):
        for i in range(6):
            if muestra and (i or j!=1):continue
            r=np.random.default_rng(411+j*6+i)
            alto,ancho=2048,1024
            celda=Image.new('RGBA',(ancho,alto))
            dib=ImageDraw.Draw(celda)
            n=365
            grises=set(r.choice(n,round(n*porcentaje),replace=False))
            t=np.linspace(0,1,74)
            for k in range(n):
                base=r.uniform(-.45,.45)
                fase=r.uniform(0,6.28)
                largo=r.uniform(.81,.985)-.045*abs(base)
                u=t*largo
                ondula=.016*np.sin(13*u+fase)+.022*np.sin(7*u+i)
                x=.5+base*(.91+.06*np.sin(7*u+fase)-.23*t**7)+ondula
                x+=r.normal(0,.026 if k%11==0 else .006)*np.sin(5*u)
                x=np.clip(x,.012,.988)
                puntos=list(zip(x*ancho,(.005+u)*alto))
                c=paleta[3 if k in grises else r.choice(3,p=[.31,.53,.16])]
                c=c*r.uniform(.66,1.13)*(1+.21*np.cos(base*19+i)+.13*np.sin(i*3+base*7))
                grosor=r.uniform(2.3,4.2)
                for a,b,w in [(0,57,1),(57,66,.72),(66,71,.45),(71,73,.21)]:
                    dib.line(puntos[a:b+1],fill=tuple(np.clip(c,0,255).astype(int)),width=max(1,round(w*grosor)),joint='curve')
            celda=celda.resize((342,683),Image.Resampling.LANCZOS)
            datos=np.asarray(celda).copy()
            y=np.arange(683)[:,None,None]/683
            datos[:,:,:3]=np.clip(datos[:,:,:3]*( .43+.57*paso(.01,.29,y))*(1+.24*y)*(.95-.13*paso(.48,.83,y)*(j==2)),0,255)
            datos[:,:,3]=np.uint8(255*paso(14,150,datos[:,:,3].astype(float)))
            imagen.paste(Image.fromarray(datos),(i*2048//6,j*2048//3))
    imagen.save(registro/('muestra.png' if muestra else 'liso.png'))

def interpola(puntos,t):
    """Interpolación cúbica de las guías de caída."""
    x=np.clip(t,0,1)*(len(puntos)-1)
    i=np.minimum(x.astype(int),len(puntos)-2)
    s=(x-i)[...,None]
    p,q,r,h=(puntos[np.clip(i+j,0,len(puntos)-1)] for j in (-1,0,1,2))
    return q+.5*s*(r-p+s*(2*p-5*q+4*r-h+s*(3*q-3*r+h-p)))

def melena_lisa(datos,largo=.256,raya=.034,volumen=1.,colores=colores_base,canas=(.05,.25,.60),puntas=.018,muestra=False,crear_atlas=True):
    """Devuelve mallas con posición, normal, UV, pesos cabeza/cuello/pecho e índices."""
    if crear_atlas:atlas(colores,canas,muestra)
    oz=float(datos['oz'])
    centro=np.array([0,-.055,oz+.012])
    r=np.random.default_rng(293)
    grupos=[[],[],[]]
    for signo in ([-1] if muestra else [-1,1]):
        # Cada columna es una guía. De la frente al centro de la nuca.
        tabla=np.array([
         [[34,-122,77],[33,-99,107],[28,-72,120],[20,-43,121],[4,-17,116]],
         [[-10,-145,74],[-14,-111,116],[-14,-66,135],[-10,-19,133],[0,20,109]],
         [[-38,-144,53],[-62,-112,104],[-70,-53,113],[-51,17,100],[0,46,87]],
         [[-57,-134,17],[-87,-105,59],[-96,-44,67],[-71,35,63],[0,62,54]],
         [[-73,-113,-3],[-100,-90,12],[-111,-31,17],[-83,45,19],[0,73,14]],
         [[-78,-100,-43],[-112,-82,-36],[-116,-26,-33],[-91,51,-35],[0,80,-32]],
         [[-75,-96,-85],[-114,-85,-88],[-119,-25,-81],[-87,46,-78],[0,75,-77]],
         [[-59,-88,-111],[-84,-72,-112],[-94,-21,-110],[-65,32,-109],[0,46,-108]]
        ],float)*.001
        tabla[0,:,0]*=raya/.034
        if signo==1:
            tabla[1:,:,0]*=-1
            tabla[1,:4,0]=[.047,.052,.054,.041]
            tabla[1,:4,2]-=[.006,.010,.015,.006]
            tabla[2,0]=[.057,-.123,.046]
            tabla[3,0]=[.072,-.106,.020]
            tabla[2:4,:,2]-=.006
        tabla[1:,:,0]*=volumen
        # Desde la sien izquierda el pelo se retira dejando libre el pómulo.
        if signo==1:tabla[4:,0,1]+=[.010,.012,.013,.012]
        tabla[1:4,4,2]+=[.012,.006,.003]
        tabla[1:,:,1]=-.055+(tabla[1:,:,1]+.055)*volumen
        tabla[-1,:,:2]+=(tabla[-2,:,:2]-tabla[-1,:,:2])*(1-puntas/.018)
        tabla[:,:,2]+=oz
        tabla[:,:,2]-=paso(0,1,np.linspace(0,1,len(tabla)))[:,None]*(largo-.256)
        def guia(u,t):
            filas=np.stack([interpola(f,u) for f in tabla])
            k=np.minimum((t*7).astype(int),6)
            s=(t*7-k)[...,None]
            ind=np.arange(t.size).reshape(t.shape)
            filas=filas.reshape(8,-1,3)
            p,q,b,c=(filas[np.clip(k+j,0,7),ind] for j in (-1,0,1,2))
            return q+.5*s*(b-p+s*(2*p-5*q+4*b-c+s*(3*q-3*b+c-p)))
        def tira(u0,u1,capa,celda,fila,tramos=27):
            t,w=np.meshgrid(np.linspace(0,1,tramos+1),np.linspace(0,1,4),indexing='ij')
            u=u0+w*(u1-u0)
            if capa:
                u+=.028*t*np.sin(t*7+r.uniform(0,6.28))
                t*=r.uniform(.989,1.027)
            else:
                t*=.958
            v=guia(u,t)
            # Sobrepasar la línea media con las puntas del último mechón.
            if u1==1 and capa:
                v[:,:,0]-=signo*.021*w**2*paso(.15,.80,t)
            if u0==0:
                v[:,:,2]-=(1-w)**2*.006*np.sin(np.pi*t*1.8)
                v[:,:,1]+=(1-w)**2*.006*np.sin(t*np.pi)
            v[:,:,1]-=.010*np.exp(-((u-.39)/.18)**2)*np.sin(2*np.pi*t)*t
            v[:,:,2]+=.002*np.sin(18*u+t*4)*np.sin(np.pi*t)
            # La sección delantera remonta la sien a medida que se aparta de la raya.
            frontal=paso(.27,0,u)
            v[:,:,2]-=frontal*.011*np.sin(np.pi*t)
            v[:,:,1]-=frontal*.003*np.sin(np.pi*t)
            # Folículos reales. La raíz se comparte entre las dos vertientes.
            origen=superficie(datos,centro,unidad(v[0]-centro))
            v+=(origen-v[0])[None]*(1-paso(0,.19,t))[...,None]
            for _ in range(2):
                v[1:-1]=.23*v[:-2]+.54*v[1:-1]+.23*v[2:]
            n=unidad((v-centro)*np.stack((np.ones_like(t),np.ones_like(t)*.77,paso(.62,.27,t)),2))
            if capa:
                relieve=(.0022*capa+.0025*np.sin(w*np.pi)+r.uniform(0,.002))*paso(0,.16,t)
                relieve+=.003*np.sin(21*u+6*t+signo)*paso(.15,.55,t)
                v+=n*relieve[...,None]
                v[:,:,0]+=signo*.006*np.sin(t*7+u*13)*paso(.22,.85,t)
                v[:,:,1]+=.008*np.sin(5*t+10*u)*paso(.35,.91,t)
                v[:,:,2]+=.003*np.sin(27*u+signo)*t**5
            v[:,:,2]+=.0025*np.sin(15*u+signo)*t**7
            uv=np.stack(((celda+.04+.92*w)/6,(fila+.01+t*(.92 if capa else .78))/3),-1)
            if not capa:uv[:,:,0]=(celda+.20+.60*w)/6
            k=paso(.54,1,t)
            pesos=np.stack((1-.57*k,.35*k,.22*k),-1)
            i=np.arange(t.size).reshape(t.shape)[:-1,:-1].ravel()
            f=np.stack((i[:,None]+[0,1,4],i[:,None]+[1,5,4]),1).reshape(-1,3)
            tri=v.reshape(-1,3)[f]
            mal=(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])*n.reshape(-1,3)[f].mean(1)).sum(1)<0
            f[mal]=f[mal,::-1]
            grupos[int(capa>0)].append((v.reshape(-1,3),n.reshape(-1,3),uv.reshape(-1,2),pesos.reshape(-1,3),f))
        for capa,cantidad in enumerate([12,16,15]):
            for j in range(cantidad):
                a=j/cantidad
                b=(j+1)/cantidad
                if capa:
                    a-=r.uniform(.014,.036)
                    b+=r.uniform(.014,.036)
                fila=2 if j==0 and capa==1 else 1 if j<3 or (j==4 and capa==2) else 0
                tira(max(0,a),min(1,b),capa,0 if muestra else r.integers(6),1 if muestra else fila)
        # Fibras finas de contorno. Cada una recoge una línea castaña del atlas.
        for j in range(51):
            t=np.linspace(0,1,19)
            u=r.uniform(0,1) if j>=15 else r.uniform(.0,.044)
            fin=r.uniform(.48,1.02) if j<15 else r.uniform(.87,1.01)
            camino=t*fin
            v=guia(np.full_like(t,u),camino)
            v[0]=superficie(datos,centro,unidad(v[:1]-centro))[0]
            n=unidad((v-centro)*np.stack((np.ones_like(t),np.ones_like(t)*.77,paso(.62,.27,t)),1))
            salida=r.uniform(.004,.009)*paso(0,.15,t)
            v+=salida[:,None]*n
            v[:,2]+=r.uniform(.002,.011)*np.sin(5*t)*paso(0,.13,t)
            if j<15:
                v[:,2]-=r.uniform(.009,.021)*np.sin(4*camino)
                v[:,1]-=.007*np.sin(4*camino)
                v[:,0]-=signo*.009*np.sin(t*np.pi)
            tangente=unidad(np.gradient(v,axis=0))
            b=unidad(np.cross(tangente,n))*r.uniform(.00012,.00019)*(1-.93*paso(.74,1,t))[:,None]
            puntos=np.stack((v-b,v+b),1).reshape(-1,3)
            uv=np.stack((np.full_like(t,(r.integers(6)+r.uniform(.27,.73))/6),(.07+t*.71)/3),1)
            i=np.arange(18)[:,None]*2
            f=np.stack((i+[0,1,2],i+[1,3,2]),1).reshape(-1,3)
            k=paso(.54,1,camino)
            pesos=np.stack((1-.57*k,.35*k,.22*k),-1)
            grupos[2].append((puntos,*[np.repeat(x,2,axis=0) for x in (n,uv,pesos)],f))
        # Solape fino de mechones que parten del final de la raya y cierran la nuca.
        tira(.89,1,2,0,1 if muestra else 0)
    for partes in grupos:
        if not partes:continue
        indices=[];total=0
        for v,n,uv,p,f in partes:
            indices.append(f+total)
            total+=len(v)
        yield (*[np.vstack(x) for x in list(zip(*partes))[:4]],np.vstack(indices))
