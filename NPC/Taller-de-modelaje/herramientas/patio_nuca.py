from ondas_nispero import lamina,esf,u_,np
from cuerpo import Sup,fs,W
from uniforme import piezas
from fichero import ficha

def nuca(P,E):
    r=np.random.default_rng(413)
    s=Sup(E['x'],fs)
    centro=np.array([0,ficha.craneo,E['oz']+.012])
    a=r.uniform(103,257,(198,1))
    e=r.uniform(-6,35,a.shape)
    t=np.linspace(0,1,7)[None,:]
    az=a+4*np.sin(t*7+a)+6*t
    el=e+(-34+r.normal(0,2,a.shape)+.0023*(a-180)**2-e)*t
    if not ficha.barba:
        a=r.uniform(117,243,(164,1))
        az=a+np.sin(8*t+a)*3
        base=np.interp(180-abs(a-180),[115,130,155,180],ficha.linea[-4:])
        el=base+r.uniform(-8,1,a.shape)+t*r.uniform(10,27,a.shape)
    d=esf(az,el)
    p=np.array([s.rayo(centro,b)[0] for b in d.reshape(-1,3)]).reshape(d.shape)
    p+=d*(.008*np.sin(2.94*t))[...,None]
    if not ficha.barba:
        lamina(r,p,centro,.007,r.uniform(.055,.15,(len(a),1,1))*[1,.74,.58],r.integers(0,3,a.shape))
    else:lamina(r,p,centro,.016,r.uniform(.10,.39,(len(a),1,1))*[1,.98,.93],r.integers(0,3,a.shape))
    z=piezas.pop()
    z.update(n='pelo_laminas',w=np.eye(54)[[5]*len(z['v'])],D=None,NV=None)
    P.append(z)
