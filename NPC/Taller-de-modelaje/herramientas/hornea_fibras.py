"""Blender 5.3, curvas de pelo en metros, una cámara por celda del atlas."""
import bpy,sys,numpy as np,os
from pathlib import Path
sys.path.append('herramientas')
import gpu_blender
destino=Path('Registro/pelo-horneado/atlas')
bpy.ops.wm.read_factory_settings(use_empty=True)
e=bpy.context.scene
print('Motor',gpu_blender.activa(),flush=True)
e.cycles.samples=7
e.cycles.use_denoising=False
e.cycles.max_bounces=0
e.render.film_transparent=True
e.render.resolution_x=e.render.resolution_y=768
e.render.resolution_percentage=100
e.render.image_settings.file_format='OPEN_EXR'
e.render.image_settings.color_mode='RGBA'
e.render.image_settings.color_depth='32'
e.render.filepath=str(Path(os.environ['TMPDIR'],'fibra.exr').resolve())
e.render.filter_size=.87
if hasattr(e.cycles,'curves_shape'):e.cycles.curves_shape='THICK'
bpy.ops.object.camera_add(location=(0,0,.25))
cam=e.camera=bpy.context.object
cam.data.type='ORTHO'
cam.data.clip_start=.001
mat=bpy.data.materials.new('Atributos de fibra')
mat.use_nodes=True
arbol=mat.node_tree
arbol.nodes.clear()
def nodo(tipo):return arbol.nodes.new('ShaderNode'+tipo)
def une(salida,entrada):arbol.links.new(salida,entrada)
sal=nodo('OutputMaterial')
em=nodo('Emission')
une(em.outputs[0],sal.inputs['Surface'])
pelo=nodo('HairInfo')
geo=nodo('NewGeometry')
ao=nodo('AmbientOcclusion')
ao.inputs['Distance'].default_value=.003
ao.samples=3
datos=nodo('CombineXYZ')
for j,x in enumerate([pelo.outputs['Intercept'],pelo.outputs['Random'],ao.outputs['AO']]):une(x,datos.inputs[j])
normal=nodo('VectorMath')
normal.operation='MULTIPLY_ADD'
normal.inputs[1].default_value=(.5,.5,.5)
normal.inputs[2].default_value=(.5,.5,.5)
une(geo.outputs['Normal'],normal.inputs[0])
z=nodo('SeparateXYZ')
une(geo.outputs['Position'],z.inputs[0])
prof=nodo('Math')
prof.operation='MULTIPLY_ADD'
prof.inputs[1].default_value=25
prof.inputs[2].default_value=.5
une(z.outputs[2],prof.inputs[0])

def pase(valor):
    une(valor,em.inputs[0])
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(e.render.filepath,check_existing=False)
    a=np.empty(768*768*4,'f')
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(768,768,4)[::-1].copy()

def peina(i):
    r=np.random.default_rng(328+i)
    ancho,largo=[(.038,.209),(.037,.193),(.039,.212),(.036,.202),(.024,.084),(.022,.076),(.023,.069),(.024,.075),(.021,.062),(.034,.232),(.034,.205),(.031,.180),(.017,.041),(.016,.049),(.014,.019),(.032,.16)][i]
    e.render.pixel_aspect_y=largo/ancho
    cam.data.ortho_scale=largo
    grupos=[12,13,14,12,12,10,14,13,16,16,16,15,12,14,10,10][i]
    pelos=grupos*min(400//grupos,26 if i<12 else 15)
    m=148 if i<6 else 66
    t=np.linspace(0,1,m)[None,:]
    j=np.repeat(np.arange(grupos),pelos//grupos)[:,None]
    def guia(a,b):return r.uniform(a,b,(grupos,1))[j[:,0]]
    def azar(a,b):return r.uniform(a,b,(pelos,1))
    u=t*(guia(.851,.955)+azar(-.044,.02))
    y=.023+u
    signo=1 if i%2 else -1
    fuga=azar(0,1)<.055
    centro=(j/(grupos-1)-.5)
    fase=guia(-.77,.77)+azar(-.08,.08)
    if i<6:
        # Cada espiral se proyecta con retorno vertical. Z resuelve qué vuelta tapa la siguiente.
        vueltas=[4.15,4.45,4.94,3.72,8,9][i]
        a=signo*6.283*vueltas*u+fase+.24*np.sin(10*u+i)+.79*(j%3-1)+1.32*i
        radio=guia(.185,.247)*(.76+.24*np.sin(3*t))
        x=.50+centro*.16+radio*np.sin(a)+.057*np.sin(9*t+i)+.052*np.sin(16*u+j*2.7)
        y+=(.017 if i<4 else .011)*np.sin(t*np.pi)**.42*np.sin(a+.31)
        z=ancho*(radio*np.cos(a)+guia(-.048,.048))
    else:
        curvatura=.124 if i<9 else (.045 if i<12 else .078)
        x=.50+centro*(.53 if i<9 else .64)+curvatura*np.sin(6.7*u+fase+i)
        z=ancho*(.065*np.cos(6*u+fase+i)+guia(-.047,.047))
        if i>=14:
            x=.5+centro*.74+.043*np.sin(9*u+fase+i)
            y*=azar(.36,1.)
    x+=azar(-.027,.027)+azar(-.024,.024)*t+.006*np.sin(22*u+azar(-3,3))
    x+=fuga*.078*np.sin(9*u+azar(-3,3))
    z+=azar(-.00058,.00058)+.00013*np.sin(27*u+azar(-3,3))
    pos=np.stack([(x-.5)*ancho,(.5-y)*largo,z],-1)
    radio=azar(.000029,.000049)*np.interp(t,[0,.025,.78,.97,1],[.4,1,1,.41,.035])
    c=bpy.data.hair_curves.new('Guías %02d'%i)
    c.add_curves([m]*pelos)
    c.attributes['position'].data.foreach_set('vector',pos.astype('f').ravel())
    if not c.attributes.get('radius'):c.attributes.new('radius','FLOAT','POINT')
    c.attributes['radius'].data.foreach_set('value',radio.astype('f').ravel())
    obj=bpy.data.objects.new('Mechón',c)
    e.collection.objects.link(obj)
    c.materials.append(mat)
    print('CELDA',i,pelos,grupos,flush=True)
    a=pase(datos.outputs[0])
    b=pase(normal.outputs[0])
    d=pase(prof.outputs[0])
    print('RANGOS',a.min((0,1)),a.max((0,1)),b.max((0,1)),flush=True)
    np.savez(destino/f'fibra-{i:02}.npz',datos=a.astype('e'),normal=b[:,:,:3].astype('e'),profundidad=d[:,:,0].astype('e'))
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.hair_curves.remove(c)
for i in map(int,sys.argv[sys.argv.index('--')+1:]):peina(i)
