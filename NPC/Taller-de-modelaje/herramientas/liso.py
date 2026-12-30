"""Quita del polo la marca que deja el polo de la malla: superficie cuadrática ajustada al anillo de alrededor."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fichero import SAL
from cuerpo import *
import pickle
def liso(v,f,R=.030,altura=1.26):
    v=v.copy();e=np.unique(np.sort(np.array([(a[i],a[(i+1)%len(a)]) for a in f for i in range(len(a))]),1),axis=0);L=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1);n=np.bincount(e.ravel(),minlength=len(v));m=(np.bincount(e[:,0],L,len(v))+np.bincount(e[:,1],L,len(v)))/np.maximum(n,1)
    for s in(-1,1):
        z=np.nonzero((v[:,0]*s>.04)&(v[:,0]*s<.14)&(v[:,1]<-.12)&(v[:,2]>altura-.08)&(v[:,2]<altura+.08))[0]
        if len(z)<12:continue
        i=z[m[z].argmin()];c=v[i].copy();print('polo de malla',c.round(3),'arista',m[i].round(5),'media',m[z].mean().round(5))
        d=v[z]-c;r=np.hypot(d[:,0],d[:,2]);B=lambda q:np.stack([np.ones(len(q)),q[:,0],q[:,2],q[:,0]**2,q[:,2]**2,q[:,0]*q[:,2],q[:,0]**3,q[:,2]**3,q[:,0]**2*q[:,2],q[:,2]**2*q[:,0]],1)*np.array([1,20,20,400,400,400,8e3,8e3,8e3,8e3]);k=(r>R*.62)&(r<R*1.7)
        if k.sum()<10:continue
        co=np.linalg.lstsq(B(d[k]),v[z][k,1],rcond=None)[0];w=paso(R*1.05,R*.6,r);v[z,1]=v[z,1]*(1-w)+(B(d)@co)*w
    return v
if __name__=='__main__':
    import sys;S=SAL+'polo';z=dict(np.load(S+'.npz'));f=pickle.load(open(S+'.pkl','rb'));z['v']=liso(z['v'],f);np.savez(S+'.npz',**z)
