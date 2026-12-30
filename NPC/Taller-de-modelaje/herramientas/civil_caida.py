"""Caída de los delanteros y compresión del paño entre hombro y puño."""
import numpy as np
from anat import paso

def delantero(r,q,torso,cin,holgura=.008,retroceso=.009):
    x,y,z=r.T
    h=q[11,2]
    ancho=abs(q[11,0])
    frente=paso(-.065,-.123,y)*torso
    # Tomar el apoyo en la parte alta, prolongarlo con una inclinación leve.
    apoyo=y[(abs(x)<ancho*.82)&(z<h-.065)&(z>h-.17)].min()
    u=abs(x)/ancho
    linea=apoyo-holgura+retroceso*paso(h-.12,cin,z)+.036*u**3
    k=frente*paso(h+.012,h-.084,z)*paso(1.09,.73,u)
    y+=k*(np.minimum(y+.004,linea)-y)
    x*=1+.056*torso*paso(h-.113,cin,z)
    y-=.0024*np.sin(x*114+z*4)*k*paso(h-.10,cin,z)

def hombro(r,q,realce=.006):
    x,y,z=r.T
    h=q[11,2]
    d=abs(x)/abs(q[11,0])
    k=paso(h-.055,h+.061,z)*paso(.45,1.08,d)
    z+=k*(realce-.019*paso(.81,1.34,d))
    z+=.007*paso(h,h+.07,z)*paso(.81,.37,d)
    x*=1+.016*k
    z-=.004*np.exp(-((d-1.071)/.023)**2)*k

def pliegues(prenda,q,cuero,amplitud=.005):
    v=prenda['v']
    x,y,z=v.T
    tono=np.ones_like(x)
    for j in (12,35):
        eje=q[j-1]-q[j]
        largo=np.linalg.norm(eje)
        eje/=largo
        d=(v-q[j])@eje
        a=np.cross(eje,[0.,-1.,0.])
        a/=np.linalg.norm(a)
        b=np.cross(eje,a)
        r=v-q[j]-d[:,None]*eje
        ang=np.arctan2(r@b,r@a)
        rad=np.linalg.norm(r,axis=1)
        mascara=paso(.117,.079,rad)*paso(.012,.036,rad)*paso(-.174,-.095,d)*paso(.80,.36,d/largo)
        # Alternar la inclinación, interrumpir las crestas en el reverso.
        onda=0
        for i,t in enumerate([-.133,-.082,-.042,-.018,.017,.066,.105,.174]):
            fase=ang+2.32*i+np.sign(q[j,0])*.34
            u=d-t-.021*np.sin(fase)-.006*np.sin(2*ang-i)
            onda+=(np.exp(-(u/.009)**2)-.82*np.exp(-((u+.012)/.008)**2))*(.45+.55*np.cos(fase))*(1-.46*abs(t)/.17)
        v+=r*((amplitud*onda-.002)*mascara/np.maximum(rad,.001))[:,None]
        tono+=mascara*onda*.24
    prenda['col']=prenda['col']*tono[:,None] if prenda.get('col') is not None else np.repeat(tono[:,None],3,1)
    prenda['NV']=None

def raya(v,q,relieve=.004):
    x,y,z=v.T
    for j in (6,29):
        eje=np.interp(z,q[j:j+3,2][::-1],q[j:j+3,0][::-1])
        fondo=np.interp(z,q[j:j+3,2][::-1],q[j:j+3,1][::-1])
        k=paso(.10,.24,z)*paso(q[j,2]-.01,q[j,2]-.15,z)
        y-=relieve*np.exp(-abs(x-eje)/.008)*paso(.01,.049,fondo-y)*k

def canto_cuero(piezas,q,vuelo=.018):
    """Prolongar el apoyo lateral hasta el bajo y reducir la subida de la suela."""
    for z in piezas:
        v=z['v']
        x,y,h=v.T
        if z['n'] in ('exterior','detalle_abrigo'):
            u=abs(x)/abs(q[11,0])
            k=paso(.64,.95,u)*paso(1.16,1.02,u)*paso(-.065,-.145,y)
            k*=paso(q[11,2]-.107,q[11,2]-.237,h)+.76*paso(q[11,2]-.112,q[11,2]-.033,h)*paso(q[11,2]+.025,q[11,2]-.027,h)
            y-=vuelo*k
            x*=1+.044*k
            z['NV']=None
        if z['n'] in ('bota_suela','bota_cuero'):
            j=8 if x.mean()<0 else 31
            eje=(q[j+1]-q[j])*[1,1,0]
            fondo=(v-q[j])@eje/np.linalg.norm(eje)
            t=paso(.095,.186,fondo)
            h-=np.minimum(.007*t**2,np.maximum(0,h-.001))*paso(.076,.036,h)
            z['NV']=None
