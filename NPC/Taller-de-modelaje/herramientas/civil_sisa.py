"""Mantener las capas concéntricas al subir el húmero."""
import numpy as np
from anat import paso
def sisa(P,q):
    for z in P:
        if z['n'] not in ('polo','ribete','exterior'):continue
        v=z['v']
        x,y,h=v.T
        w=z['w']
        for j in (11,34):
            a=q[j]
            lado=np.sign(a[0])
            t=a[2]-h
            cerca=paso(.09,.142,x*lado)*paso(.205,.125,t)*paso(-.065,.044,t)
            k=cerca>0
            if not k.any():continue
            u=w[k,j]+w[k,j+1]
            # En la hendidura de la axila el peso debe variar de manera continua.
            fr=paso(.086,.181,x[k]*lado)
            objetivo=(.48*fr+.52*u)
            nuevo=np.zeros_like(w[k])
            nuevo[:,j]=objetivo
            nuevo[:,3]=1-objetivo
            w[k]+=(nuevo-w[k])*cerca[k,None]
            if z['n']!='exterior':
                v[k,1]+=(a[1]-v[k,1])*.16*cerca[k]
            else:
                v[k,1]+=(v[k,1]-a[1])*.08*cerca[k]
    # Alisar el codo después de separar los radios de piel, forro y paño.
    from cuerpo import alisa,vecinos
    for z in P:
        if z['n']!='exterior':continue
        v=z['v']
        radio=np.minimum(np.linalg.norm(v-q[12],axis=1),np.linalg.norm(v-q[35],axis=1))
        v+=(alisa(v,vecinos(z['f'],len(v)),6,.47)-v)*paso(.191,.116,radio)[:,None]
        z['NV']=None

def manga_corta(P,q):
    # La piel termina dentro del dobladillo incluso después de la reducción.
    from cuerpo import u
    for z in P:
        v=z['v']
        if z['n']=='brazos':
            for j in (11,34):
                eje=u(q[j+1]-q[j])
                t=(v-q[j])@eje
                k=(v[:,0]*q[j,0]>0)&(t<.155)
                centro=q[j]+t[k,None]*eje
                v[k]+=(centro-v[k])*(.55*paso(.155,.103,t[k]))[:,None]
        elif z['n']=='polo':
            from cuerpo import alisa,vecinos
            k=paso(.093,.126,abs(v[:,0]))*paso(.12,.043,abs(v[:,2]-q[0,2]-.10))*paso(.049,.084,v[:,2]-q[0,2])
            v+=(alisa(v,vecinos(z['f'],len(v)),26,.54)-v)*k[:,None]
            z['NV']=None
        elif z['n'] in ('bolsillos','costado','bragueta','pantalon'):
            v[:,:2]*=1-.105*paso(q[0,2]+.035,q[0,2]+.066,v[:,2:3])
        elif z['n']=='bota_suela':
            v[:,2]=np.maximum(0,v[:,2]-.005*paso(.022,.008,v[:,2]))

def traje(P,q):
    from cuerpo import u,vecinos,alisa
    for z in P:
        v=z['v']
        n=z['n']
        if n=='pantalon':
            z['NV']=None
            for j in (8,31):
                k=(v[:,0]*q[j,0]>0)&(v[:,2]<.23)
                p=v[k]
                t=paso(.23,.105,p[:,2])
                centro=q[j,:2]+[0,-.013]
                r=p[:,:2]-centro
                d=u(r)
                p[:,:2]+=d*(np.maximum(0,.082-np.linalg.norm(r,axis=1))*t)[:,None]
                p[:,2]+=t*(.014+.019*paso(.003,-.108,p[:,1]))
                v[k]=p
        if n in ('polo','exterior','detalle_abrigo','ribete','puño de camisa'):
            for j in (12,35):
                d=u(q[j]-q[j+1])
                t=(v-q[j+1])@d
                k=(z['w'][:,j]>.84)&(t<.157)
                if not k.any():continue
                centro=q[j+1]+t[k,None]*d
                r=v[k]-centro
                radio=np.linalg.norm(r,axis=1)
                m=paso(.157,.059,t[k])
                if n=='puño de camisa':
                    v[k]=centro+r*.84
                    continue
                if n=='detalle_abrigo' and z['mat']=='boton':continue
                ancho=.054 if n in ('exterior','detalle_abrigo') else .035
                v[k]+=u(r)*((ancho-radio)*m*.95)[:,None]
                if n in ('exterior','detalle_abrigo'):
                    v[k]+=d*((.017 if j==35 else .004)*m)[:,None]
                z['NV']=None
        if n=='cuello camisa':
            k=paso(.01,.055,v[:,1])
            v[:,1]-=k*.026
            v[:,2]-=k*.018
        if n=='polo':
            # Suavizar pliegues de la pechera entre las pinzas laterales.
            k=paso(-.065,-.145,v[:,1])*paso(.189,.112,abs(v[:,0]))*paso(q[11,2]-.01,q[11,2]-.09,v[:,2])*paso(q[0,2]+.09,q[0,2]+.205,v[:,2])
            v+=(alisa(v,vecinos(z['f'],len(v)),26,.56)-v)*k[:,None]
            z['NV']=None
        if n=='exterior':
            # Ensanchar faldones por fuera del cinturón sin recoger el pecho.
            k=paso(q[0,2]+.205,q[0,2]+.009,v[:,2])*paso(.56,.07,z['w'][:,[11,12,34,35]].sum(1))
            v[:,0]*=1+.055*k
            v[:,1]+=k*.009*paso(.013,.081,v[:,1])

def faldon(P,q):
    # El paño descansa sobre el cinturón. El giro de la columna se absorbe por encima del talle.
    cin=q[0,2]+.082
    # Eliminar el segundo ribete de la vuelta, ya modelada en el paño exterior.
    P[:]=[z for z in P if not (z['n']=='detalle_abrigo' and z.get('hueso') in (12,35) and z['mat']!='boton')]
    for z in P:
        n=z['n']
        v,w=z['v'],z['w']
        x,y,h=v.T
        if n in ('polo','exterior','detalle_abrigo','ribete','corbata','pantalon'):
            torso=paso(.52,.08,w[:,11:29].sum(1)+w[:,34:52].sum(1))
            if n=='pantalon':torso*=paso(cin-.084,cin-.038,h)
            if n=='detalle_abrigo' and z.get('hueso') in (12,35):torso*=0
            k=paso(cin+.205,cin+.013,h)*torso
            w*=1-k[:,None]
            w[:,0]+=k
            if n in ('exterior','detalle_abrigo'):
                y-=.008*paso(-.065,-.14,y)*k
                h-=.089*paso(cin+.046,cin-.091,h)*torso
                if n=='detalle_abrigo' and len(v) in (180,102) and h.mean()<cin+.08:
                    y[:]-=.005*paso(-.065,-.11,y)
            if n=='corbata':
                y-=.007*paso(cin+.07,cin,h)
        if n=='polo':
            # Sisa de la camisa y extremos del bíceps bajo el forro.
            for j in (11,34):
                t=q[j,2]-h
                a=q[j,0]
                k=paso(.08,.15,abs(x))*paso(.26,.177,t)*paso(.009,.085,t)*paso(.271,.212,abs(x))*(x*a>0)
                y+=(q[j,1]-y)*k*.20
            z['NV']=None
        if n=="brazos":
            for j in (12,35):
                d=u_local(q[j]-q[j+1])
                t=(v-q[j+1])@d
                k=(v[:,0]*q[j,0]>0)&(t>.002)
                centro=q[j+1]+t[k,None]*d
                v[k]+=(centro-v[k])*(.32*paso(.017,.041,t[k]))[:,None]
        if n=='puño de camisa':
            j=z['hueso']
            d=u_local(q[j]-q[j+1])
            v+=d*.006
        if n=='detalle_abrigo' and z.get('hueso') in (12,35):
            j=z['hueso']
            d=u_local(q[j]-q[j+1])
            t=(v-q[j+1])@d
            centro=q[j+1]+t[:,None]*d
            if z['mat']=='boton':
                centro=q[j+1]+t.mean()*d
                v+=u_local(v.mean(0)-centro)*.002
            else:
                v[:]=centro+(v-centro)*1.055
        if n=='corbata' and h.mean()>q[11,2]:
            h+=.016*paso(q[11,2]-.01,q[11,2]+.038,h)
def u_local(v):
    return v/np.linalg.norm(v)

def remates(P,q):
    # Alinear la correa y la esfera con el eje de la muñeca.
    eje=u_local(q[35]-q[36])
    fuera=u_local(np.cross(eje,[0,-1.,0]))
    lateral=np.cross(eje,fuera)
    origen=q[36]+.011*eje
    for z in P:
        n=z['n']
        v=z['v']
        x,y,h=v.T
        if n=='reloj':
            if z['mat']=='cuero':
                v-=.399*np.outer((v-origen)@fuera,fuera)+.37*np.outer((v-origen)@lateral,lateral)
            else:v-=.013*fuera
        if n=='detalle_abrigo':
            if z['mat']=='boton' and z['hueso'] is None:
                y-=.006
            if z['mat']=='lana' and len(v)==180 and h.mean()>q[11,2]-.16:
                y-=.013
            if len(v)==438 and abs(x.mean())<.2:
                y+=.005
        if n=='corbata' or n=='cuello camisa' and y.mean()<-.08:
            y+=.012*paso(q[11,2]-.051,q[11,2]+.015,h)
        if n=='polo':
            # Dejar espacio bajo la costura, en el fondo de la sisa.
            d=q[11,2]-h
            k=paso(.115,.176,abs(x))*paso(.258,.206,abs(x))*paso(.03,.086,d)*paso(.195,.133,d)
            x*=1+.017*k
            y+=(q[11,1]-y)*.18*k
            h+=.016*k
        if n=='exterior':
            d=q[11,2]-h
            k=paso(.121,.173,abs(x))*paso(.272,.216,abs(x))*paso(.027,.091,d)*paso(.185,.121,d)
            x*=1+.019*k
            h-=.008*k
        if n=='bota_cordón':
            h+=.002
        if n=='pantalon':
            h+=.012*paso(.15,.077,h)*paso(-.065,-.127,y)
        if n in ('polo','ribete'):
            # Dejar la muñeca izquierda libre para la correa.
            t=(v-q[36])@eje
            k=paso(.108,.025,t)*paso(.205,.248,x)
            v+=np.outer(k*.025,eje)
