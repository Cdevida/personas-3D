"""Texturas de mechón: pelos de verdad (curvas) renderizados a color con transparencia y a relieve, como en las «hair cards».
Ocho mechones en un atlas de 2048: 0-2 tupidos, 3-5 medios, 6-7 sueltos. Raíz arriba, punta abajo. Uso: blender -b -P mechones.py"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from escena import escena
N=2048;from fichero import SAL
s=escena(N,N,24);s.cycles.use_denoising=False;s.render.film_transparent=True;s.view_settings.view_transform='Standard';s.view_settings.look='None';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8';s.cycles.max_bounces=0;s.cycles.pixel_filter_type='BLACKMAN_HARRIS';s.cycles.filter_width=1.1
bpy.context.scene.cycles_curves.shape='THICK' if hasattr(bpy.context.scene,'cycles_curves') else 'THICK'
r=np.random.default_rng(21);M=40;t=np.linspace(0,1,M);X,R,C=[],[],[]
A,B,D=np.array([.42,.30,.18]),np.array([.75,.585,.38]),np.array([.965,.845,.635])
lin=lambda c:np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
for k in range(8):
    n=(620,560,500,330,290,250,95,60)[k];gu=(16,14,13,12,11,10,8,6)[k];cx=(k+.5)/8
    # Pelos guía con onda propia; los hijos se reparten entre dos guías vecinas y se juntan hacia la punta.
    gx=np.sort(r.uniform(-1,1,gu));f1,f2=r.uniform(0,6.28,(2,gu));am=r.uniform(.02,.075,gu);G=gx[:,None]*np.interp(t,[0,.15,.7,1],[.90,1,.86,.50])+am[:,None]*np.sin(t*r.uniform(5,9,gu)[:,None]+f1[:,None])+.4*am[:,None]*np.sin(t*17+f2[:,None])*t
    g=r.integers(0,gu,n);jun=np.interp(t,[0,.3,1],[1,.75,.30]);h=r.normal(0,1,n);d=(h*(.30 if k<6 else .22))[:,None]*jun;x=G[g]+d+(r.normal(0,.06,n)[:,None]*t**2)+.012*np.sin(t*r.uniform(8,22,n)[:,None]+r.uniform(0,6.28,n)[:,None])
    x=np.clip(x,-1.02,1.02);x=x*(1-.045*x**2);z=r.uniform(0,1,n);largo=np.clip(1-r.gamma(1.6,.085 if k<6 else .12,n),.45,1.);ini=r.uniform(0,.030,n) if k<3 else np.clip(r.gamma(1.5,.035 if k<6 else .045,n),0,.20)      # raíces escalonadas: el nacimiento no se corta en línea
    y=1-(ini[:,None]+(largo-ini)[:,None]*t);P=np.stack([cx+x*.0605,y,z[:,None]*.02+0*x],2);X.append(P)
    R.append((r.uniform(.00030,.00052,n)[:,None]*np.interp(t,[0,.04,.7,1],[.55,1,.85,.12])))
    y_=1-y;c=np.clip(.42+r.normal(0,.13,n)[:,None]+.26*np.clip(y_*2.4,0,1)+.12*np.clip(y_*1.3-.4,0,1),0,1)[...,None];col=np.where(c<.5,A+(B-A)*c*2,B+(D-B)*(c-.5)*2)*(.74+.26*z[:,None,None]);C.append(lin(col))
X,R,C=np.concatenate(X),np.concatenate(R),np.concatenate(C);cu=bpy.data.hair_curves.new('m');cu.add_curves([M]*len(X));cu.attributes['position'].data.foreach_set('vector',X.astype('f').ravel()) if 'position' in cu.attributes else cu.points.foreach_set('position',X.astype('f').ravel())
a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',R.astype('f').ravel());a=cu.attributes.new('tono','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([C,np.ones(C.shape[:2]+(1,))],2).astype('f').ravel())
o=bpy.data.objects.new('m',cu);s.collection.objects.link(o);w=bpy.data.worlds.new('w');s.world=w
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=1;co=bpy.data.objects.new('c',cam);co.location=(.5,.5,2);s.collection.objects.link(co);s.camera=co
def mat(rel):
    m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree;n.nodes.clear();e=n.nodes.new('ShaderNodeEmission');q=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(e.outputs[0],q.inputs[0])
    if rel:g=n.nodes.new('ShaderNodeNewGeometry');v=n.nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY_ADD';v.inputs[1].default_value=v.inputs[2].default_value=(.5,.5,.5);n.links.new(g.outputs['Normal'],v.inputs[0]);n.links.new(v.outputs[0],e.inputs[0])
    else:t_=n.nodes.new('ShaderNodeAttribute');t_.attribute_name='tono';n.links.new(t_.outputs['Color'],e.inputs[0])
    return m
def saca(rel):
    cu.materials.clear();cu.materials.append(mat(rel));s.view_settings.view_transform='Raw' if rel else 'Standard';f=SAL+'_mechon.png';s.render.filepath=f;bpy.ops.render.render(write_still=True);im=bpy.data.images.load(f,check_existing=False);im.colorspace_settings.name='Non-Color';p=np.empty(N*N*4,'f');im.pixels.foreach_get(p);bpy.data.images.remove(im);os.remove(f);return p.reshape(N,N,4)
def guarda(n,p,rgb=False):
    im=bpy.data.images.new(n,N,N,alpha=not rgb,is_data=rgb);im.alpha_mode='CHANNEL_PACKED';im.pixels.foreach_set(p.astype('f').ravel());im.filepath_raw=SAL+n+'.png';im.file_format='PNG';im.save()
c=saca(False);al=c[...,3:];m=(c[...,:3]*al).sum(1,keepdims=True)/np.maximum(al.sum(1,keepdims=True),1e-3)
for _ in range(3):m=np.where(m.sum(2,keepdims=True)>.2,m,np.roll(m,-8,0))
# Bajo lo transparente queda el tono medio de su altura: sin halos oscuros en el borde.
k=np.clip(al*3,0,1);guarda('mechon_c',np.dstack([c[...,:3]*k+m*(1-k),al]))
guarda('mechon_f',np.dstack([c[...,:3]*al+m*.80*(1-al),np.ones((N,N))]))        # el mismo mechón, cerrado: para el fondo
n=saca(True);v=n[...,:3]*2-1;print('normal media',v[n[...,3]>.9].mean(0).round(3));v[...,:2]*=.62;v[...,2]=np.abs(v[...,2])+.25;v=v*n[...,3:]+np.array([0,0,1.])*(1-n[...,3:]);v/=np.linalg.norm(v,axis=2,keepdims=True);guarda('mechon_n',np.dstack([v*.5+.5,np.ones((N,N))]),True)
print('cobertura',[(al[200:1900,i*256:(i+1)*256,0]).mean().round(2) for i in range(8)])
