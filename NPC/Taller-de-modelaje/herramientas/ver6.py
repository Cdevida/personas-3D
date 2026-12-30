import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ropa import *;from escena import *;import pickle,time;from piel import *
s=escena(800,900,64);luces(s);v,p,y,Q,q,x,dz=persona();x=x+[0,0,ALZA];import melena as ML;ML.CP=CP+[0,0,ALZA];ML.GOMA=GOMA+[0,0,ALZA]
z=np.load(SAL+'polo.npz');fp=pickle.load(open(SAL+'polo.pkl','rb'));pv=z['v']+[0,0,ALZA] if z['v'][:,2].max()<x[:,2].max()-.27 else z['v'];print('polo alto',pv[:,2].max(),'cuerpo',x[cuerpo,2].max())
Sp=Sup(pv,fp);zs=np.linspace(1.15,1.52,60);ys=[]
for a in zs:
    h=[Sp.rayo(np.array([X,.5,a]),np.array([0,-1.,0]))[0] for X in(-.02,0,.02)];ys.append(max([b[1] for b in h if b is not None and b[1]>0] or [np.nan]))
ys=np.array(ys);ok=np.isfinite(ys);print('espalda',ys[::8].round(3));espalda=lambda a:np.interp(a,zs[ok],ys[ok])
t0=time.time();r=np.random.default_rng(11);P,G_,_=melena(x,espalda,r);Pf,_,_=melena(x,espalda,r,n=620,pts=18+4,capa=0);Pb,_,_=melena(x,espalda,r,n=900,pts=18+4,capa=1,borde=5.);R=sueltos(x,r);print('pelo',P.shape,round(time.time()-t0,1))
if not os.path.exists(SAL+'pelo_c.png'):textura(SAL)
def eje(P):
    b=paso(ML.GOMA[2]+.06,ML.GOMA[2]+.19,P[...,2]);return np.stack([0*b,ML.CP[1]*b+(G_[1]-.016)*(1-b),np.minimum(P[...,2],ML.CP[2])],-1)
V,f,uv=cinta(P,eje,r.uniform(.0022,.0046,len(P)),r.uniform(.0003,.0006,len(P)),r);V2,f2,uv2=cinta(R,eje,.0011,.0004,r);V3,f3,uv3=cinta(Pf,eje,.013,.0006,r,.5);V4,f4,uv4=cinta(Pb,eje,r.uniform(.0008,.0018,len(Pb)),.0004,r)
def tex(m,n,ruta,dato=False):t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(ruta);t.image.colorspace_settings.name='Non-Color' if dato else 'sRGB';return t.outputs[0]
def mat(n,c=(.8,.8,.8),r=.6,im=None,nor=None,fu=1.):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=r;b.inputs['Base Color'].default_value=(*c,1)
    if im:t.links.new(tex(m,t,im),b.inputs['Base Color'])
    if nor:q=t.nodes.new('ShaderNodeNormalMap');q.inputs[0].default_value=fu;t.links.new(tex(m,t,nor,True),q.inputs[1]);t.links.new(q.outputs[0],b.inputs['Normal'])
    return m
mp=mat('pelo',r=.56,im=SAL+'pelo_c.png',nor=SAL+'pelo_n.png');malla('pelo',V,f,uv,mp);malla('sueltos',V2,f2,uv2,mp);malla('fondo',V3,f3,uv3,mp);malla('borde',V4,f4,uv4,mp)
oz=x[OJOS['l'],2].mean();bz=x[juntas['mouth'],2].mean();t0=time.time()
if 'rapido' not in sys.argv:pinta(x,oz,x[cuerpo][(np.abs(x[cuerpo,0])<.004)&(x[cuerpo,2]<oz-.05)&(x[cuerpo,2]>oz-.085)][:,2].mean());print('piel',round(time.time()-t0,1))
kk=[i for i,a in enumerate(fs) if W[a][:,[4,5]].sum()>.6];ft=[FT[i] for i in np.where(G=='body')[0]]
def sss(m):b=m.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.10;b.inputs['Subsurface Radius'].default_value=(.008,.003,.0015);return m
for nom,sel,ms in(('cabeza',[i for i in kk if VT[ft[i]][:,0].min()>=CAJA[0]],mat('cabeza',r=.50,im=SAL+'piel_cabeza.png',nor=SAL+'piel_cabeza_n.png')),('dentro',[i for i in kk if VT[ft[i]][:,0].min()<CAJA[0]],mat('dentro',r=.5,im=SAL+'piel_cuerpo.png'))):
    uu=VT[np.concatenate([ft[i] for i in sel])];o=malla(nom,x,[fs[i] for i in sel],uv_cabeza(uu) if nom=='cabeza' else uu,sss(ms));o.modifiers.new('s','SUBSURF').render_levels=2
q1,f1,t1=complemento(U+'eyes/high-poly/high-poly.mhclo',x);malla('ojos',q1,f1,t1,mat('ojos',r=.06,im=U+'eyes/materials/blue_eye.png'))
nt=bpy.data.materials['ojos'].node_tree;nt.links.new([n for n in nt.nodes if n.type=='TEX_IMAGE'][0].outputs[1],nt.nodes['Principled BSDF'].inputs['Alpha'])
q1,f1,t1=complemento(U+'eyelashes/eyelashes02/eyelashes02.mhclo',x);mm=mat('pest',r=1.,im=U+'eyelashes/eyelashes02/eyelashes02.png');nt=mm.node_tree;nt.links.new([n for n in nt.nodes if n.type=='TEX_IMAGE'][0].outputs[1],nt.nodes['Principled BSDF'].inputs['Alpha']);nt.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0;malla('pest',q1,f1,t1,mm)
CJ=cejas(x,r,oz);V5,f5,uv5=cinta(CJ,lambda P:P+[0,.1,0],.00034,.00013,r,.3);malla('cejas',V5,f5,uv5*[1,.10]+[0,.88],mp)
malla('polo',pv,fp,None,mat('polo',(.012,.016,.032),.85))
from botas import *
import mathutils
g=np.linspace(0,2*pi,40,endpoint=False);h=np.linspace(0,2*pi,10,endpoint=False);T=np.array([[np.cos(a)*(.0185+.0036*np.cos(b)),np.sin(a)*(.0145+.0036*np.cos(b)),.0045*np.sin(b)*1.6] for a in g for b in h])+G_
malla('goma',T,[(i*10+j,((i+1)%40)*10+j,((i+1)%40)*10+(j+1)%10,i*10+(j+1)%10) for i in range(40) for j in range(10)],None,mat('goma',(.01,.01,.012),.8))
S_=sys.argv[-1];c=(0,-.01,1.52)
if 'cara' in sys.argv:
    foto(s,S_+'c0.png',(0,-.05,1.625),(.10,-1,.02),.27,w=1000,h=1050);foto(s,S_+'c1.png',(0,-.05,1.625),(.9,-.8,.05),.27)
else:
    for i,d in enumerate([(0,-1,0),(1,-.75,.05),(1,.35,.05),(0,1,.05)]):foto(s,f'{S_}{i}.png',c,d,.62)
