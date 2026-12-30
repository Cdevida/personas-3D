"""Guías en metros en HM08. El atlas se lee desde arriba, con color en sRGB."""
import numpy as np
from PIL import Image,ImageDraw
from pelo_laminas import unidad,paso,esfera,superficie

cobres=('170f12','381b1d','632f25','9c4a31','d18b52')
def atlas(colores=cobres,onda=False):
    """Cuatro bandas de cuatro clases. La primera cierra el fondo, la última viste cada espiral."""
    paleta=np.array([list(bytes.fromhex(c.lstrip('#'))) for c in colores])
    imagen=Image.new('RGBA',(2048,2048))
    r=np.random.default_rng(625)
    for fila in range(4):
        for i in range(4):
            lado=1024
            celda=Image.new('RGBA',(lado,lado),tuple(paleta[1]) if fila==0 else (0,0,0,0))
            dib=ImageDraw.Draw(celda)
            t=np.linspace(0,1,206)
            bucles=not onda and fila in (1,2)
            grupos=5 if bucles else 12
            for j in range(grupos):
                fase=r.uniform(-1,1)+j*2.35
                a=(j+.5)/grupos
                vueltas=r.uniform(3,4.7)
                for k in range(68 if bucles else 34):
                    fin=r.uniform(.88,.996) if fila else 1
                    u=t*fin
                    f=fase+2*np.pi*vueltas*paso(.27,.98,u)+r.normal(0,.14)
                    zona=paso(.26,.43,u)
                    x=a+r.normal(0,.048)+.014*np.sin(10*t+r.uniform(0,6))
                    y=u.copy()
                    if bucles:
                        x=.16+.68*x+.136*zona*np.cos(f)
                        y+=.016*zona*np.sin(f)*np.sin(np.pi*t)
                    elif fila:
                        x=.5+(x-.5)*(.82-.24*t**6)+(.043 if onda else .014)*np.sin(t*7+i)
                    if onda:
                        color=paleta[r.choice(5,p=[[.28,.45,.2,.06,.01],[.18,.34,.29,.17,.02],[.08,.22,.33,.31,.06],[.01,.07,.17,.45,.30]][fila])]
                    else:
                        color=paleta[r.choice(5,p=[[.18,.42,.34,.06,0],[.04,.24,.50,.20,.02],[0,.12,.43,.38,.07],[0,.09,.46,.39,.06]][fila])]
                    color=color*r.uniform(.69,1.19)*(.9+.19*np.sin(j*4+i))
                    puntos=list(zip(x*lado,y*lado))
                    for l,h,w in [(0,162,1),(162,188,.64),(188,205,.36)]:
                        dib.line(puntos[l:h+1],fill=tuple(np.clip(color,0,255).astype(int)),width=max(1,round(w*r.uniform(2,5))),joint='curve')
            z=np.array(celda.resize((512,512),Image.Resampling.LANCZOS))
            y,x=np.indices((512,512))/511
            luz=1 if onda else .86+.23*np.sin(35*y+3*np.cos(x*11+i))*paso(.28,.44,y)
            if fila==3 and not onda:luz=.65+.5*np.sin(x*np.pi)
            if not onda and fila!=3:
                raiz=paso(.024,.32,y)[...,None]
                z[:,:,:3]=np.clip(paleta[0]*(1-raiz)+raiz*z[:,:,:3]*np.asarray(luz)[...,None],0,255)
            else:z[:,:,:3]=np.clip(z[:,:,:3]*np.asarray(luz)[...,None],0,255)
            if fila:
                margen=np.minimum(x,1-x)
                alfa=paso(10,140,z[:,:,3].astype(float))*paso(.01,.16,margen)
                alfa*=paso(0,.06,y)*paso(1,.92,y)
                if onda:alfa*=paso(r.uniform(0,.15,(1,512)),.24,y)
                z[:,:,3]=np.uint8(alfa*255)
            imagen.paste(Image.fromarray(z),(512*i,512*fila))
    return imagen

def banda(v,n,uv):
    k,m,w=v.shape[:3]
    i=np.arange(k*m*w).reshape(k,m,w)[:,:-1,:-1].ravel()
    f=(i[:,None]+[0,1,w,1,w+1,w]).reshape(-1,3)
    v,n=v.reshape(-1,3),unidad(np.broadcast_to(n,v.shape).reshape(-1,3))
    a,b,c=v[f].transpose(1,0,2)
    mal=(np.cross(b-a,c-a)*n[f].mean(1)).sum(1)<0
    f[mal]=f[mal,::-1]
    return v,n,uv.reshape(-1,2),f

def unir(partes):
    v,n,u,f=zip(*partes)
    return np.vstack(v),np.vstack(n),np.vstack(u),np.vstack([a+b for a,b in zip(f,np.cumsum([0]+list(map(len,v))))])

def rizo_suelto(datos,largo=.316,grosor=.016,volumen=1.,raya=.029,colores=cobres,cuarto=False,craneo=-.055):
    """Largo desde coronilla, grosor como diámetro, raya en X. Devuelve malla, pesos y atlas."""
    r=np.random.default_rng(294)
    oz=float(datos['oz'])
    centro=np.array([0,craneo,oz+.012])
    alto=datos['x'][datos['caras'],2].max()-oz
    partes=[]
    for capa,cantidad,tramos in [(0,64,20),(1,83,23),(2,120,44),(3,17,14)]:
        k=cantidad//4 if cuarto else cantidad
        a=np.arange(k)*2/cantidad-1
        if capa:a+=r.uniform(0,2/cantidad,k)
        if cuarto:a=np.linspace(-.99,-.48,k)
        s=np.array([0,1]) if capa==0 else np.array([-.5,.5])
        t=np.linspace(0,1,tramos+1)[None,:,None]
        if capa==2:t=np.interp(t,[0,.19,1],[0,.32,1])
        ang=a[:,None,None]+s[None,None,:]*(2/cantidad if not capa else 0)
        ang=np.broadcast_to(ang,(k,1,2))
        lado=np.where(ang<0,-1.,1.)
        b=1-abs(ang)
        inicio=np.where(lado>0,78,43)
        az=lado*(inicio+(180-inicio)*b)
        nuca=paso(.32,.94,b)
        # La raya discurre por el cuero hasta la coronilla.
        d=unidad(np.stack([raya*(1-paso(.36,.9,b))/.096,-.72+1.24*b,.74+.22*b],-1))
        raiz=superficie(datos,centro,d.reshape(-1,3)).reshape(k,1,2,3)
        def p(x,y,z):
            return np.stack(np.broadcast_arrays(x,y,z),-1)
        def arco(rx,ry,z):
            abre=np.where(lado>0,np.interp(float(z) if np.isscalar(z) else np.mean(z),[-.17,-.05,.025,.08],[25,28,2,-33]),0.)
            grado=az+abre*(1-b)
            return p(np.sin(np.radians(grado))*rx,-np.cos(np.radians(grado))*ry,z)
        extra=(.0,.010,.018,.022)[capa]
        azar=r.uniform(-.006,.006,(k,1,1)) if capa else 0
        alt=alto+.018+extra*.55+azar+.005*(lado<0)
        fin=alto+.016-largo+.055*np.sin(np.pi*b)**2+.010*paso(.7,1,b)+azar
        fin-=.017*np.sin(np.pi*b)**2
        fin+=.024*(1-paso(.03,.25,b))+.012*(capa==0)
        if capa:fin+=r.uniform(-.016,.009,(k,1,1))
        puntos=[raiz-[0,craneo,oz],
          p(.53*raya*(1-b)+lado*.038*np.sin((1-b)*2),-.09+.145*b,alt-.009*(1-b)-.012*b**5),
          arco(.085+extra,.115+extra,.082+azar),
          arco(.102+extra,.124+extra,.031+azar),
          arco(.119*volumen+extra,.133+extra,-.024+azar),
          arco(.127*volumen+extra,.144+extra,-.084+azar),
          arco(.118*volumen+extra,.148+extra,fin+.031),
          arco(.107*volumen+extra,.147+extra,fin)]
        q=np.stack(puntos,axis=0)[:,:,0]
        u=t*(len(q)-1)
        i=np.minimum(u.astype(int).ravel(),len(q)-2)
        h=(u-i[None,:,None])[...,None]
        A,B,C,D=[q[np.clip(i+j,0,len(q)-1)].transpose(1,0,2,3) for j in (-1,0,1,2)]
        v=B+.5*h*(C-A+h*(2*A-5*B+4*C-D+h*(3*(B-C)+D-A)))
        v[...,0]*=1-.29*(lado<0)*(1-paso(0,.17,b))*(1-paso(.33,.56,t))
        v[...,1]+=.008*paso(.39,.64,t)*(1-nuca)
        v[...,2]-=.011*(1-paso(.15,.43,t))*paso(0,.16,t)
        v[...,1]-=.014*nuca*paso(.43,.88,t)
        v[...,2]+=.009*np.sin(4.6*b)*paso(.02,.16,t)*(1-paso(.17,.43,t))
        nor=unidad(v*np.stack(np.broadcast_arrays(t*0+1.24,t*0+1,1-paso(.22,.52,t)),-1))
        tang=unidad(np.gradient(v,axis=1))
        eje=unidad(np.cross(tang,nor))
        # Orientación continua de la sección incluso al salir de la raya.
        for j in range(1,len(i)):
            eje[:,j]*=np.where((eje[:,j]*eje[:,j-1]).sum(-1,keepdims=True)<0,-1,1)
        fase=r.uniform(0,6.28,(k,1,1))+r.uniform(3,3.8,(k,1,1))*6.283*np.maximum(t-.32,0)/.68
        amp=paso(.27,.46,t)*grosor*.5
        if capa:
            radio=amp*(.44 if capa==1 else 1.)
            v+=radio[...,None]*(np.cos(fase)[...,None]*eje+np.sin(fase)[...,None]*nor)
            ancho=[0,.036,.0035,.00052][capa]*r.uniform(.7,1.32,(k,1,1))
            v+=eje*(ancho*s*(1-.79*t**7))[...,None]
        v+=[0,craneo,oz]
        # Apoyo en los tirantes y salida hacia la espalda.
        suelo=oz-.139-.059*paso(.023,.077,v[...,1])-.065*paso(-.072,-.135,v[...,1])
        v[...,2]=np.maximum(v[...,2],suelo+.002*paso(0,1,t))
        if not capa:
            # La vuelta interior cubre el espacio desde la raya a la sien y tras la oreja.
            for j,extremo in [(0,0),(-1,1)]:
                if cuarto and j:continue
                labio=v[j,:,extremo]
                signo=-1 if not j else 1
                tt=t.ravel()
                interior=labio.copy()
                interior[:,0]=np.interp(tt,[0,.18,.34,.54,.79,1],[raya,.042*signo,.068*signo,.073*signo,.081*signo,.086*signo])
                interior[:,1]=np.interp(tt,[0,.18,.34,.54,.79,1],[labio[0,1],-.119,-.107,-.077,-.063,-.086])
                if signo>0:
                    interior[:,1]=np.interp(tt,[0,.15,.27,.39,.53,.74,1],[labio[0,1],-.118,-.105,-.061,-.026,-.012,-.015])
                    interior[:,0]=np.interp(tt,[0,.18,.34,.54,.79,1],[raya,.042,.063,.071,.075,.089])
                interior[:,2]-=.019*np.sin(tt*3.14)
                intermedio=(labio+interior)*.5
                intermedio[:,0]-=.006*signo*np.sin(tt*3.14)
                banda_v=np.stack([labio,intermedio,interior],1)[None]
                uv_in=np.stack(np.broadcast_arrays(np.array([.008,.125,.241]),.003+tt[:,None]*.242),-1)
                partes.append(banda(banda_v,np.array([signo*.15,-1,.1]),uv_in))
        fila=0 if not capa else (r.integers(1,3,(k,1,1)) if capa==1 else 3)
        x=(r.integers(4,size=(k,1,1))+.5+(s-(.5 if not capa else 0))*.968)/4
        y=(fila+.008+.984*t)/4
        partes.append(banda(v,nor,np.stack(np.broadcast_arrays(x,y),-1)))
    v,n,u,f=unir(partes)
    # Holgura sobre el tirante en la transición del cuello al hombro.
    apoyo=paso(.142,.088,abs(v[:,0]))*paso(.079,.025,abs(v[:,1]))
    v[:,2]+=.012*apoyo*paso(oz-.086,oz-.131,v[:,2])
    peso=paso(oz-.016,oz-.129,v[:,2])
    return (v,n,u,f,np.c_[1-.99*peso,.09*peso,.90*peso]),atlas(colores)
