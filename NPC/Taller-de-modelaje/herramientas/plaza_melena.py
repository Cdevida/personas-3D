"""Peinado por capas, sin cambios de pigmentación en la piel."""
import numpy as np
from PIL import Image
from fichero import SAL
from melena_lisa import melena_lisa,paso
a=np.load(SAL+'anatomia.npz')
r=np.random.default_rng(814)
for j,(v,n,uv,w,f) in enumerate(melena_lisa(a,crear_atlas=False)):
    if j==1:
        for i in range(0,len(v),112):
            b=v[i:i+112]
            if len(b)<112:continue
            t=np.repeat(np.linspace(0,1,28),4)
            b+=n[i:i+112]*((.004+r.uniform(-.003,.005))*np.sin(t*2.7))[:,None]
            b[:,2]+=r.uniform(-.009,.008)*t**4
            c=b.reshape(28,4,3)
            c+=(c-c.mean(1,keepdims=True))*(-.18*np.linspace(0,1,28)[:,None,None])
    uv[:,1]=1-uv[:,1]
    np.savez(SAL+f'lisa{j}.npz',v=v,n=n,uv=uv,w=w,f=f)
    print(j,len(f))
# Relieve de las arrugas en la normal, sin modificar el albedo.
mapa=np.load(SAL+'mapa.npy',mmap_mode='r')
im=np.array(Image.open(SAL+'piel_cabeza_n.png'))[::-1].copy()
for i in range(0,len(im),96):
    x,y,z=np.nan_to_num(mapa[i:i+96]).transpose(2,0,1)
    x=abs(x)
    z-=float(a['oz'])
    h=sum(np.exp(-((z+.004+k*(x-.046))/.00045)**2-((x-.052)/.009)**2) for k in (-.15,.22,.59))
    h+=1.3*np.exp(-((x-.023+.42*(z+.041))/.0012)**2-((z+.057)/.019)**2)
    gy,gx=np.gradient(h*paso(-.065,-.108,y))
    b=im[i:i+96,:,:2]
    b[:]=np.clip(b+np.stack((gx,gy),2)*38,0,255)
for t in (4096,2048,1024,512):
    b=Image.fromarray(im[::-1])
    b.thumbnail((t,t))
    b.save(SAL+f'tex_{t}/piel_cabeza_n.jpg',quality=95)
