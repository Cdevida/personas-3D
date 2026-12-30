"""Volumen continuo sobre la caja torácica, antes de posar HM08."""
import numpy as np

def madurez(v,p,intensidad):
    from cuerpo import W,paso
    x,y,z=v.T
    h=(z-p[0,2])/(p[11,2]-p[0,2])
    zona=paso(-.09,.24,h)*paso(.97,.62,h)*paso(.14,.86,W[:,:4].sum(1))*intensidad
    vientre=np.exp(-((h-.34)/.281)**2)
    lado=paso(.02,.155,abs(x))
    delante=paso(.068,-.134,y)
    x+=zona*np.sign(x)*lado*(.027+.036*vientre)
    y+=zona*((1-delante)*.048-delante*(.015+.111*vientre)*(1-.32*lado))
    z-=zona*delante*.014
    brazos(v,p,intensidad)

def proporcion(v,oz,f):
    """Adaptar también los auxiliares de articulaciones y de facciones."""
    from anat import paso
    x,y,z=v.T
    h=z.copy()/f.altura
    k=f.maduro
    cabeza=paso(oz-.163,oz-.072,z)*paso(.144,.088,abs(x))*k
    x*=1+.067*cabeza
    y+=(y+.123)*.062*cabeza
    z-=k*np.interp(h,[0,.32,.54,.67,.82,.94,1],[0,.042,.083,.061,.031,.023,0])
    z+=(z-oz+.023)*.055*cabeza*paso(.997,.956,h)

def brazos(v,p,k):
    from cuerpo import W,paso
    for j in (11,34):
        for i in (j,j+1):
            e=p[i+1]-p[i]
            t=(v-p[i])@e/(e@e)
            radio=v-p[i]-t[:,None]*e
            v+=radio*(k*.22*paso(.05,.75,W[:,i])*paso(-.16,.22,t)*paso(1.13,.62,t))[:,None]

def cintura(t,x,i,talle,nombre):
    from cuerpo import paso
    # El pantalón de estudio sigue el volumen del vientre sin formar repisa.
    k=paso(talle-.104,talle-.018,x[i,2])
    if nombre=='corto':
        t[:,:2]+=k[:,None]*(x[i,:2]*1.053-t[:,:2])
    else:
        k*=paso(talle+.11,talle+.013,x[i,2])
        t[:,:2]+=k[:,None]*(x[i,:2]*1.018-t[:,:2])

def comprime(x,v,p,q,w,k,caras=None):
    """En la postura dada, recoger el abdomen respecto al eje de cada muslo."""
    from esq import paso,u
    # Compartir la presión entre tejido abdominal y cara superior del muslo.
    # El plano gira con la pelvis y las dos piernas. Las dos ramas se juntan en la ingle.
    eje=u(q[7]+q[30]-q[6]-q[29])
    normal=u(np.cross(eje,[1.,0,0]))
    vertical=u(q[3]-q[0])
    apoyo=u(.78*normal+.22*vertical)
    centro=.5*(q[6]+q[29])
    largo=(x-centro)@eje
    alcance=paso(.005,.102,largo)
    flexion=paso(-.78,-.18,eje@vertical)*k
    zona=paso(.28,.87,w[:,:4].sum(1)+w[:,6]+w[:,29])*paso(.34,.21,abs(v[:,0]))
    lado=2*paso(.30,.64,w[:,:4].sum(1)+w[:,4]+w[:,5])-1
    zona*=paso(.51,.32,v[:,2]-p[0,2])*paso(-.47,-.32,v[:,2]-p[0,2])
    distancia=(x-centro)@apoyo
    radio=.102-.045*paso(.13,.41,largo)
    borde=radio*alcance+.006*lado
    m=(borde-distancia)*lado
    ajuste=.5*(m+np.sqrt(m*m+.00013))*lado*flexion*zona*paso(-.035,.056,largo)
    x+=ajuste[:,None]*apoyo
    x[:,0]+=np.sign(x[:,0])*.13*abs(ajuste)*paso(0,.11,abs(x[:,0]))
    if caras is None or flexion<.01:return
    # Corregir sólo las caras que aún se cortan en la transición de la ingle.
    a,b=zonas(v,p,w,caras)
    comunes=np.intersect1d(a,b)
    for _ in range(8):
        pares=contactos(x,a,b)
        if not pares:break
        i,j=np.array(pares).T
        for indices,signo in ((np.unique(a[i]),1),(np.unique(b[j]),-1)):
            margen=np.where(np.isin(indices,comunes),0,.004)
            falta=margen-signo*((x[indices]-centro)@apoyo-.083)
            x[indices]+=signo*np.maximum(0,falta)[:,None]*apoyo

def zonas(v,p,w,caras):
    t=v[caras].mean(1)
    vientre=(t[:,1]<-.081)&(t[:,2]>p[0,2]-.01)&(t[:,2]<p[0,2]+.32)&(w[:,:4].sum(1)[caras].mean(1)>.55)
    muslo=(w[:,6]+w[:,29])[caras].mean(1)>.58
    return caras[vientre],caras[muslo]

def contactos(x,a,b):
    from cuerpo import Sup
    # Dos caras contiguas comparten su arista incluso en reposo.
    return [(i,j) for i,j in Sup(x,a).b.overlap(Sup(x,b).b) if not set(a[i]).intersection(b[j])]
