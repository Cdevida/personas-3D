"""Blender en segundo plano. Cámara ortográfica y fibras con diámetro variable."""
import bpy, sys, numpy as np
from pathlib import Path
sys.path.append('herramientas')
import gpu_blender
tipo=sys.argv[-1]
rizo=tipo=='rizo'
r=np.random.default_rng(312)
bpy.ops.wm.read_factory_settings(use_empty=True)
e=bpy.context.scene
print(gpu_blender.activa())
e.cycles.samples=5
e.cycles.use_denoising=False
e.render.film_transparent=True
e.render.resolution_x=e.render.resolution_y=2048
e.render.resolution_percentage=100
e.render.image_settings.color_mode='RGBA'
e.view_settings.view_transform='Standard'
bpy.ops.object.camera_add(location=(0,0,4))
e.camera=bpy.context.object
e.camera.data.type='ORTHO'
e.camera.data.ortho_scale=4
c=bpy.data.curves.new('Fibras','CURVE')
c.dimensions='3D'
c.bevel_depth=.00235 if rizo else .00278
c.bevel_resolution=1
e.collection.objects.link(bpy.data.objects.new('Mechones',c))
for i in range(24):
    m=bpy.data.materials.new(str(i))
    m.use_nodes=True
    nodos=m.node_tree.nodes
    luz=nodos.new('ShaderNodeEmission')
    # Luz cenital oblicua, con relleno para mantener el dibujo en las vueltas.
    normal=nodos.new('ShaderNodeNewGeometry')
    producto=nodos.new('ShaderNodeVectorMath')
    producto.operation='DOT_PRODUCT'
    producto.inputs[1].default_value=(.24,.86,.45)
    escala=nodos.new('ShaderNodeMath')
    escala.operation='MULTIPLY_ADD'
    escala.inputs[1].default_value=.43
    escala.inputs[2].default_value=.57
    une=m.node_tree.links.new
    une(normal.outputs['Normal'],producto.inputs[0])
    une(producto.outputs['Value'],escala.inputs[0])
    une(escala.outputs[0],luz.inputs[1])
    luz.inputs[0].default_value=(*([.22+.78*i/23]*3),1)
    une(luz.outputs[0],nodos.get('Material Output').inputs[0])
    c.materials.append(m)
for j in range(12):
    capa=j//4
    grupos=[9,7,5][capa]
    t=np.linspace(0,1,156 if rizo else 53)
    for grupo in range(grupos):
        centro=np.linspace(-.31,.31,grupos)[grupo]
        fase=r.uniform(0,6.28)
        vueltas=r.uniform(8,12)
        largo=r.uniform(.76,.958)
        radio=r.uniform(.131,.172)
        sentido=r.choice([-1,1])
        brillo=r.uniform(7,20)
        for k in range(([25,21,16] if rizo else [30,24,17])[capa]):
            u=t*(largo+r.normal(0,.009) if rizo else min(.978,largo+r.normal(0,.044)))
            giro=2*np.pi*t*vueltas+fase+r.normal(0,.064)
            if rizo:
                x=centro+sentido*radio*np.sin(giro)+.025*np.sin(10*u+fase)
                y=.022+u+.024*np.cos(giro)*np.sin(np.pi*t)**.33
                z=.036*np.cos(giro)
            else:
                x=centro+r.normal(0,.017)+.069*np.sin(u*6.6+j)+.048*np.sin(fase+u*8)+.012*t*np.sin(k+u*16)
                y=.012+u
                z=.032*np.sin(u*7+fase)
            x+=r.normal(0,.014)+r.normal(0,.009)*t+.004*np.sin(24*u+fase+k)
            x*=min(1,.48/max(abs(x)))
            y=np.clip(y,.003,.99)
            puntos=np.stack((x+j%4-1.5,1.974-j//4*1.33-1.29*y,z+r.uniform(-.011,.011),np.ones_like(t)),1)
            s=c.splines.new('POLY')
            s.material_index=int(np.clip(r.normal(brillo,6),0,23))
            s.points.add(len(t)-1)
            s.points.foreach_set('co',puntos.astype('f').ravel())
            s.points.foreach_set('radius',((r.uniform(.74,1.23) if rizo else r.uniform(.81,1.05))*np.interp(t,[0,.02,.85,1],[.08,1,1,.04])).astype('f'))
e.render.filepath=str(Path('Registro/ajuste-pelo',tipo+'.png').resolve())
bpy.ops.render.render(write_still=True)
