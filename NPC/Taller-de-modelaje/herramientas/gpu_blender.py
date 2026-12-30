# En tus guiones de Blender: import gpu_blender; gpu_blender.activa()
import bpy
def activa(escena=None):
    """Cycles con la RTX (OptiX) y su limpiador de ruido; si no hay gráfica, sigue con el procesador."""
    e=escena or bpy.context.scene;p=bpy.context.preferences.addons['cycles'].preferences;e.render.engine='CYCLES'
    for t in ('OPTIX','CUDA'):
        try: p.compute_device_type=t;p.get_devices()
        except Exception: continue
        if any(d.type==t for d in p.devices):
            for d in p.devices: d.use=d.type==t
            e.cycles.device='GPU';e.cycles.denoiser='OPTIX' if t=='OPTIX' else 'OPENIMAGEDENOISE';return t
    e.cycles.device='CPU';return 'CPU'
