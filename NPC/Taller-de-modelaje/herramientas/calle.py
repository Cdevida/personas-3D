"""Calle peatonal con persianas, escaparates, balcones de hierro y pavimento de losas."""
import bpy,math,random
from mathutils import Vector
def calle(s,arm):
    azar=random.Random(43)
    materiales={}
    malla=bpy.data.meshes.new('sillar')
    puntos=[(x,y,z) for x in (-.5,.5) for y in (-.5,.5) for z in (-.5,.5)]
    malla.from_pydata(puntos,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    hierro=(.026,.03,.032);piedra=(.54,.48,.41);madera=(.14,.058,.027)
    def caja(x,y,z,an,fo,al,color,giro=0):
        if color not in materiales:
            m=bpy.data.materials.new('cal');m.use_nodes=True
            b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(*color,1)
            if color==cristal:b.inputs['Roughness'].default_value=.12
            malla2=malla.copy();malla2.materials.append(m);materiales[color]=malla2
        o=bpy.data.objects.new('calle',materiales[color]);s.collection.objects.link(o)
        o.location=(x,y,z);o.scale=(an,fo,al);o.rotation_euler.z=giro
        return o
    cristal=(.032,.059,.069)
    caja(0,10,-.04,18,44,.075,(.20,.18,.16))
    for j in range(60):
        for i in range(-5,5):
            g=azar.uniform(.55,1.)
            caja((i+.25+.5*(j%2))*.67,j*.35,0,.662,.344,.012,tuple(c*g for c in piedra))
    for lado in (-1,1):
        for j in range(9):
            y=1+j*3.1;x=lado*(1.75 if lado<0 else 2.35)
            tono=azar.choice([(1,.83,.62),(.81,.52,.33),(.76,.38,.21),(.95,.91,.85)])
            caja(x+lado*.62,y,4.7,1.2,3.1,10,tono)
            caja(x,y,1.43,.08,2.44,2.86,cristal)
            for k in (-1,0,1):
                caja(x-lado*.08,y+k*1.22,1.46,.17,.13,2.92,madera)
            caja(x-lado*.14,y,2.9,.35,3.13,.14,piedra)
            caja(x-lado*.51,y,2.6,.99,2.67,.08,azar.choice([(.12,.22,.11),(.73,.63,.46),(.54,.18,.09)])).rotation_euler.y=-lado*.27
            for z in (4.4,7.5):
                caja(x,y,z,.22,1.53,2.45,madera)
                caja(x-lado*.16,y,z,.13,1.31,2.31,cristal)
                for k in range(13):caja(x-lado*.27,y,z+1.12-.06*k,.09,1.41,.054,piedra)
                caja(x-lado*.36,y,z-1.22,.93,2.04,.17,piedra)
                for k in range(-7,8):caja(x-lado*.79,y+k*.127,z-.71,.024,.024,1.03,hierro)
                caja(x-lado*.79,y,z-.19,.06,1.91,.068,hierro)
    caja(0,27,6,14,.32,13,(.88,.64,.41))
    for k in range(-4,5):
        for z in (1,4,7):
            caja(k*2,26.8,z,1.22,.18,2.1,cristal)
            caja(k*2,26.65,z-1,1.75,.41,.13,piedra)
    luz=bpy.data.lights.new('mediodía','SUN');luz.energy=3.6;luz.angle=.13;luz.color=(1,.85,.68)
    o=bpy.data.objects.new('mediodía',luz);s.collection.objects.link(o)
    o.rotation_euler=Vector((.32,.42,-1)).to_track_quat('-Z','Y').to_euler()
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.85
    bpy.data.objects['clave'].data.energy=176
    bpy.data.objects['contra'].data.energy=154
    # Ligero paso con peso en una pierna, aprovechando los huesos del archivo importado.
    from mathutils import Matrix
    pose={b.name:b.matrix_basis.copy() for b in arm.pose.bones}
    arm.animation_data_clear()
    for nombre,m in pose.items():arm.pose.bones[nombre].matrix_basis=m
    bpy.context.view_layer.update()
    for nombre,g in [('L Thigh',-14),('R Thigh',11),('R Calf',16),('L UpperArm',17),('R UpperArm',-19),('Head',-7)]:
        b=arm.pose.bones['Bip01 '+nombre];m=b.matrix.copy()
        eje=arm.matrix_world.inverted().to_3x3()@Vector((0,0,1) if nombre=='Head' else (1,0,0))
        b.matrix=Matrix.Translation(m.translation)@Matrix.Rotation(math.radians(g),4,eje)@Matrix.Translation(-m.translation)@m
        bpy.context.view_layer.update()
