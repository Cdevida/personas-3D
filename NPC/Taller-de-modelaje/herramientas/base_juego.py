"""Traslada la geometría vestida a las bases articulares comunes del visor."""
from esq import *
from mathutils import Quaternion
import json
def comun(rep,R,q):
    ruta=AQ+'/../Visor/reposo-hm08.json'
    tabla=json.load(open(ruta))[ficha.sexo.lower()]['huesos']
    local=np.array([tabla[n] for n in nombres])
    A=R.copy();p=q.copy()
    for i,(x,y,z,w) in enumerate(local):
        j=padre[i]
        L=np.array(Quaternion((w,x,y,z)).to_matrix())
        A[i]=(C if j<0 else A[j])@L
        if j>=0:p[i]=p[j]+A[j]@R[j].T@(q[i]-q[j])
    giros=R@A.transpose(0,2,1)
    return local,A,p,giros,q-np.einsum('ijk,ik->ij',giros,p)

def malla_base(v,n,J,w,R,T):
    # Invertir la suma de giros de cada vértice conserva la postura al reproducir reposo.
    giro=np.einsum('nk,nkij->nij',w,R[J])
    trans=np.einsum('nk,nkj->nj',w,T[J])
    inv=np.linalg.inv(giro)
    return np.einsum('nij,nj->ni',inv,v-trans),u(np.einsum('nji,nj->ni',giro,n)),inv

def vivo(loc,alienta,par):
    t=np.arange(721)/60
    f=t*np.pi/6
    m=ficha.sexo=='M'
    fase=.42 if m else 2.45
    a=np.sin(f*3+fase);b=np.sin(f*2+fase)
    w=np.zeros((len(t),17))
    instantes=(1.34,4.07,4.40,8.58,11.02) if m else (.73,3.98,7.26,10.87)
    w[:,0]=[max(par(s,k) for k in instantes) for s in t]
    w[:,1]=.034+.025*b
    w[:,8]=(.047 if m else .028)*(1+np.cos(f*2-fase))
    w[:,13]=.046+.041*np.sin(f*3-fase)
    w[:,10]=.017*(1+a)
    for k,(ini,fin,dx,dy) in enumerate(((.56,1.58,.12,.04),(2.3,3.95,-.20,-.08),(5.14,6.8,.08,-.06),(7.7,8.95,.22,.07),(10.1,11.48,-.115,.025))):
        if not m:ini+=.21;fin+=.16;dx*=-.85;dy*=-1
        g=np.interp(t,[ini,ini+.08,fin,fin+.1],[0,1,1,0])
        w[:,3 if dx>0 else 4]+=abs(dx)*g
        w[:,5 if dy>0 else 6]+=abs(dy)*g
    poses=[]
    for i,s in enumerate(f):
        Q=alienta(vivo.Q,.5+.4*a[i]+.10*b[i])
        for j,k in [(4,.33),(5,1)]:
            Q[j]=rot([0,0,1],k*(2.3*b[i]+.62*np.cos(5*s)))@rot([1,0,0],k*1.16*np.sin(3*s+fase-.36))@rot([0,1,0],k*.72*np.cos(s+fase))@Q[j]
        poses.append(loc(Q))
    poses[-1]=poses[0];w[-1]=w[0]
    return t,poses,w
