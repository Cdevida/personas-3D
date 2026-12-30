"""Fotografiar la mano izquierda de Anselmo, la que aparece en 06."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
sys.path.append('herramientas')
import gpu_blender
from mats import *
import dorso
from mathutils import Vector
s=bpy.context.scene
print(gpu_blender.activa())
v,p,y,_,_,_,_=persona()
for o in s.objects:
    if o.type=='MESH':o.hide_render=True
    if o.type=='LIGHT':o.location.z-=1.23
sel=W[FC][:,:,34:52].sum((1,2))>1.8
Q=relajada(p,.22)
j=posar(p,Q)
eje=u(j[35]-j[36])
lat=j[40]-j[49]
lat=u(lat-eje*(eje@lat))
for d,i in enumerate([40,43,46,49]):
    for k in range(3):
        h=i+k
        vector=(p[h+1] if k<2 else y[23][d+1])-p[h]
        sentido=-eje+lat*[.073,.019,-.041,-.115][d]-np.cross(eje,lat)*[.105,.22,.33][k]
        Q[h]=lleva(Q[h]@vector,sentido)@Q[h]
j=posar(p,Q)
base=np.stack([-lat,np.cross(eje,-lat),eje])
bra=(deforma(v,W,p,Q,j)-j[36])@base.T
art=(j-j[36])@base.T
o=malla('antebrazo izquierdo',bra,FC[sel],UVc.reshape(-1,4,2)[sel],material('cuerpo'))
o.modifiers.new('suave','SUBSURF').render_levels=2
o.data.attributes.new('Rodilla','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.ones_like(bra,dtype='f').ravel())
art[11:29]=art[34:52]
dorso.detalle(o,FC[sel],bra,material('cuerpo'),art)
dorso.unas(bra,art,p,y,Q,base,(23,))
cam=s.camera
cam.location=Vector([0,-3,.012])
cam.rotation_euler=Vector([0,1,0]).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=.434*ficha.altura/1.70
s.render.resolution_x=460
s.render.resolution_y=1050
s.render.filepath=SAL+'mano.png'
bpy.ops.render.render(write_still=True)
