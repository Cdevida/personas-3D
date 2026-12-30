"""Verifica los pesos de las guías en la escena de estudio con la piel y la camiseta evaluadas."""
import sys,os,bpy
sys.path.insert(0,os.path.dirname(__file__))
sys.path.append('herramientas')
import gpu_blender
from cuerpo import Sup,np,evalua
from fichero import SAL
from cabello_barrio import pesos_melena
from mathutils import Matrix

gpu_blender.activa()
s=bpy.context.scene
e=np.load(SAL+'anatomia.npz')
oz=float(e['oz'])
q=e['q']
objetos=[o for o in s.objects if o.name.startswith('ondas')]
p=np.concatenate([np.array([a.co[:] for a in o.data.vertices]) for o in objetos])
# Además de cada borde de la tira se comprueba el centro de cada cara.
caras=[]
desfase=0
for o in objetos:
    caras.extend([np.array(f.vertices[:])+desfase for f in o.data.polygons])
    desfase+=len(o.data.vertices)
caras=np.array(caras)
w=pesos_melena(p,oz)
assert np.allclose(w.sum(1),1) and w.min()>=0
# La cara posterior de los hombros y la espalda no giran al rotar la cabeza.
barreras=[]
for nombre in ['piel','tirantes']:
    v,f=evalua(s.objects[nombre])
    barreras.append(Sup(v,[a for a in f if v[list(a),2].mean()<oz-.115]))
lineas=[]
for eje,angulo in [('Z',0),('Z',35),('Z',-35),('X',15),('X',-15),('Y',15),('Y',-15)]:
    def gira(j,k):
        m=np.array(Matrix.Rotation(np.radians(angulo*k),3,eje))
        return ((p-q[j])@m.T+q[j]-p)*w[:,j,None]
    d=gira(5,1)+gira(4,.38)
    a=p+d
    cubierta=Sup(a,caras[a[caras,2].min(1)<oz-.14])
    a=np.concatenate([a,a[caras].mean(1)])
    muestra=a[a[:,2]<oz-.15]
    separaciones=[]
    for b in barreras:
        h,n,_=b.cerca(muestra)
        # La normal en la costura y el reverso del ribete no indica interior.
        # Comprobar solape de caras y distancia al punto más cercano.
        distancia=np.linalg.norm(muestra-h,axis=1)*1000
        cortes=len(cubierta.b.overlap(b.b))
        separaciones.append((distancia,cortes))
    linea=f'{eje} {angulo:+}°, recorrido máximo {1000*np.linalg.norm(d,axis=1).max():.1f} mm, muestras {len(muestra)}'
    for k,(l,cortes) in zip(('piel','camiseta'),separaciones):
        linea+=f', {k} mínimo {l.min():.2f} mm, pares de caras con intersección {cortes}'
    lineas.append(linea)
open(SAL+'movimiento-pelo.txt','w').write('\n'.join(lineas)+'\n')
print(*lineas,sep='\n')

if 'guardar' in sys.argv:
    # Mantener los pesos en el estudio editable además de en las piezas para exportar.
    from esq import nombres
    for o in objetos:
        coords=np.array([v.co[:] for v in o.data.vertices])
        pesos=pesos_melena(coords,oz)
        for j in (3,4,5):
            nombre=nombres[j]
            if nombre in o.vertex_groups:o.vertex_groups.remove(o.vertex_groups[nombre])
            grupo=o.vertex_groups.new(name=nombre)
            for i in np.flatnonzero(pesos[:,j]>0):
                grupo.add([int(i)],float(pesos[i,j]),'REPLACE')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=SAL+'estudio.blend',relative_remap=True)
