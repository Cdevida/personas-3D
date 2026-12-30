"""Contraste de vientre y muslos en dos flexiones de HM08, en Blender."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
sys.path.append('herramientas')
import gpu_blender
from cuerpo import *
from deporte import deportiva
from escena import escena,luces,foto
from nispero import comprime,zonas,contactos
from fichero import SAL
from mats import malla,material
s=escena(800,800,24)
print(gpu_blender.activa())
luces(s)
v,p,y,Q,q,x,dz=persona()
informe=[]
for nombre,cadera,rodilla,inclina in [('sentado',90,90,4),('agachado',106,131,28)]:
    for o in list(s.objects):
        if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
    Q=relajada(p)
    for i in range(54):
        if i not in (6,7,8,9,29,30,31,32):Q[i]=rot([1,0,0],inclina)@Q[i]
    for i in (0,23):
        for j in range(11+i,29+i):Q[j]=rot([0,1,0],(1 if i==0 else -1)*25)@rot([1,0,0],-inclina-56)@Q[j]
        Q[6+i]=rot([1,0,0],-cadera)
        Q[7+i]=rot([1,0,0],rodilla-cadera)
    q=posar(p,Q)
    x=deforma(v,W,p,Q,q)
    def cruces():
        return len(contactos(x,*zonas(v,p,W,FC)))
    antes=cruces()
    inicial=x.copy()
    comprime(x,v,p,q,W,ficha.maduro,FC)
    informe.append(f'{nombre}. Cadera {cadera}°, rodilla {rodilla}°. Pares de caras en cruce antes y después {antes} / {cruces()}. Desplazamiento máximo {1000*np.linalg.norm(x-inicial,axis=1).max():.1f} mm.')
    def crea(n,a,f,w=None):
        mat=bpy.data.materials.new(n)
        mat.diffuse_color=(*{'tirantes':(.045,.088,.12),'corto':(.019,.032,.052)}.get(n,(.55,.55,.55)),1)
        mat.use_nodes=True
        mat.node_tree.nodes["Principled BSDF"].inputs[0].default_value=mat.diffuse_color
        o=malla(n,a,f,mat=mat)
        o.modifiers.new('suave','SUBSURF').render_levels=1
    # Trazar la prenda en reposo y aplicar el mismo campo de deformación.
    def viste(n,a,f,w):
        t=deforma(a,w,p,Q,q)
        comprime(t,a,p,q,w,ficha.maduro,f)
        crea(n,t,f)
    tapado=deportiva(v,p,viste)
    crea('arcilla',x,FC[~tapado])
    foto(s,SAL+nombre+'.png',[0,-.17,q[0,2]+.11],[1,.06,.12],.87,100,900,900)
open(SAL+'flexion.txt','w').write('\n'.join(informe)+'\n')
