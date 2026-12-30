from math import pi
"""Coordenadas locales del antebrazo en reposo. Se conservan al girar la mano."""
from cuerpo import *
from fichero import ficha,SAL,carpeta
def origen(v,p,ambos=False,articula=False):
    Q=relajada(p,.22);j=posar(p,Q)
    a=deforma(v,W,p,Q,j)
    eje=u(j[12]-j[13]);lat=j[17]-j[26];lat=u(lat-eje*(eje@lat))
    if articula:a=j.copy()
    if ambos:a[:,0]=-abs(a[:,0])
    return (a-j[13])@np.stack([lat,np.cross(eje,lat),eje],1)
def detalle(o,indices,bra,mat,juntas_locales=None):
    pos=bra.copy()
    x,y,z=pos.T
    ancho=1 if ficha.sexo=='M' else 1.15
    a,b,k=ficha.brazo
    # El dorso cambia de anchura respecto de la muñeca.
    xx=a+(x/ancho)*k+np.interp(z,[-.12,0,.2],[0,0,-12])
    yy=b-z*k
    mascara=(W[:,11:29].sum(1)+W[:,34:52].sum(1))*paso(.20,.135,z)*paso(-.098,-.055,z)*paso(.014,-.015,y)
    # Segmento más cercano de cada falange en la foto 06. El marco se mueve con el dedo.
    for d,guia in enumerate(ficha.dedos):
        i=17+3*d
        peso=W[:,i:i+3]+W[:,i+23:i+26]
        k0=peso.sum(1)
        if juntas_locales is None:continue
        trayectoria=juntas_locales[i:i+3][:,[0,2]]
        foto=np.array(guia)
        t=np.interp(-z,-trayectoria[:,1],np.arange(3))
        lado=np.interp(t,np.arange(3),trayectoria[:,0])
        ancho_foto=np.interp(t,np.arange(3),foto[:,0])
        alto_foto=np.interp(t,np.arange(3),foto[:,1])
        alto_foto+=np.maximum(0,trayectoria[-1,1]-z)*k+np.minimum(0,trayectoria[0,1]-z)*k
        u=ancho_foto+(x-lado)*k
        w=paso(.02,.69,k0)
        xx+=(u-xx)*w
        yy+=(alto_foto-yy)*w
        fondo=np.interp(t,np.arange(3),juntas_locales[i:i+3,1])
        mascara=np.maximum(mascara,w*paso(.007,-.001,y-fondo))
    uv=np.stack([xx/getattr(ficha,'tamano_mano',(1774,887))[0],1-yy/getattr(ficha,'tamano_mano',(1774,887))[1]],1)
    o.data.uv_layers.new(name='Dorso').data.foreach_set('uv',uv[indices].astype('f').ravel())
    o.data.uv_layers.active_index=0
    o.data.attributes.new('Detalle','FLOAT','POINT').data.foreach_set('value',mascara.astype('f'))
    arbol=mat.node_tree
    if arbol.nodes.get('Dorso'):return
    crea=arbol.nodes.new;une=arbol.links.new
    coord=crea('ShaderNodeUVMap');coord.uv_map='Dorso';coord.name='Dorso'
    im=crea('ShaderNodeTexImage');im.image=bpy.data.images.load(SAL+'dorso.png',check_existing=True)
    im.extension="EXTEND";im.image.colorspace_settings.name='Non-Color'
    une(coord.outputs[0],im.inputs[0])
    m=crea('ShaderNodeAttribute');m.attribute_name='Detalle'
    b=arbol.nodes['Principled BSDF']
    mezcla=crea('ShaderNodeMixRGB');mezcla.blend_type='OVERLAY'
    une(b.inputs[0].links[0].from_socket,mezcla.inputs[1]);une(im.outputs[0],mezcla.inputs[2])
    une(m.outputs['Fac'],mezcla.inputs[0]);une(mezcla.outputs[0],b.inputs[0])

def unas(x,j,p,y,Q,base=np.eye(3),lados=(0,23)):
    """Asienta cada lámina ungueal sobre la última falange subdividida."""
    mat=bpy.data.materials.get('uñas')
    if not mat:
        mat=bpy.data.materials.new('uñas');mat.use_nodes=True
        bs=mat.node_tree.nodes['Principled BSDF']
        bs.inputs[0].default_value=(.65,.356,.309,1)
        if hasattr(ficha,"esmalte"):bs.inputs[0].default_value=(*ficha.esmalte,1)
        bs.inputs['Roughness'].default_value=.36
    for s in lados:
        normal=u(np.cross(p[17+s]-p[26+s],p[12+s]-p[13+s]))*(1 if s==0 else -1)
        for k in range(5):
            i=16+3*k+s
            eje=u(base@Q[i]@(y[s][k]-p[i]))
            dorso=base@Q[i]@normal
            if k==0:dorso=u(.8*dorso+.60*base@Q[i]@u(p[17+s]-p[26+s]))
            ancho=u(np.cross(dorso,eje));dorso=u(np.cross(eje,ancho))
            zona=W[FC][:,:,i-1:i+1].sum((1,2))>.08
            ind,f=recorta(FC[zona]);a,f=subdivide(x[ind],f,2)
            largo=((a-j[i])@eje).max()
            sup=Sup(a,f)
            # La anchura de la palma puede desplazar el dedo respecto del eje óseo.
            centro_dedo=j[i]
            if hasattr(ficha,"tamano_mano"):
                distal=a[(a-j[i])@eje>largo-.012]
                centro_dedo=j[i]+ancho*np.median((distal-j[i])@ancho)+dorso*np.median((distal-j[i])@dorso)
            # Si se sale por el borde, ajustar la placa completa manteniendo la curvatura.
            for escala in (1.,.92,.84,.76,.68,.60):
                puntos=[];caras=[]
                for fila in range(8):
                    t=fila/7
                    for columna in range(7):
                        l=columna/3-1
                        origen=centro_dedo+eje*(largo-.003-(.0125 if k!=4 else .009)*(1-t)+(.0015-.003*t)*l*l)+ancho*l*(.0056 if k!=4 else .004)*(.76+.24*np.sin(t*pi))
                        centro=centro_dedo+eje*(largo-.009)
                        origen=centro+(origen-centro)*escala
                        h=sup.rayo(origen+dorso*.02,-dorso)[0]
                        if h is None:break
                        puntos.append(h+dorso*(.00015+.00014*(1-l*l)))
                        if fila and columna:
                            n=len(puntos)-1;caras.append((n-8,n-7,n,n-1))
                if len(puntos)==56:break
            print("Uña",s,k,escala,len(puntos))
            if len(puntos)==56:
                o=malla('uña',puntos,caras,mat=mat)
                o.modifiers.new('borde','SOLIDIFY').thickness=.00023

def cuello(o,x,oz,q):
    """Los dos atlas convergen al mismo tono en el cuello y las clavículas."""
    z=x[:,2]-oz
    tono=np.array([int(getattr(ficha,"piel_cuello",ficha.piel)[i:i+2],16)/255 for i in [1,3,5]])
    peso=paso(-.075,-.109,z)*paso(-.325,-.255,z)*paso(.192,.128,abs(x[:,0]))
    peso=np.maximum(peso,paso(-.04,-.076,z)*paso(-.234,-.175,z)*paso(-.12,-.073,x[:,1])*paso(.119,.086,abs(x[:,0])))
    if (getattr(ficha,"oficio","")=="GEO" or hasattr(ficha,"ceja_foto")) and ficha.barba:
        from piel_geo import reserva_barba
        peso*=reserva_barba(x,z,paso)
    if getattr(ficha,"patio",False):peso*=paso(-.062,-.105,z)
    o.data.attributes.new('Cuello','FLOAT','POINT').data.foreach_set('value',peso.astype('f'))
    for mat in o.data.materials:
        t=mat.node_tree
        a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='Cuello'
        m=t.nodes.new('ShaderNodeMixRGB')
        m.inputs[2].default_value=(*(((tono+.055)/1.055)**2.4),1)
        b=t.nodes['Principled BSDF']
        t.links.new(a.outputs['Fac'],m.inputs[0]);t.links.new(b.inputs[0].links[0].from_socket,m.inputs[1]);t.links.new(m.outputs[0],b.inputs[0])
        # El mismo campo tridimensional cruza los dos atlas, incluso en la zona de mezcla.
        crea=t.nodes.new;une=t.links.new
        coord=crea('ShaderNodeTexCoord')
        color=m.outputs[0]
        for escala,oscuro,claro,desde,hasta in [
            (46,.949,1.083,.25,.76),(296,.72,1.018,.21,.316),(1330,.87,1.16,.23,.76)]:
            ruido=crea('ShaderNodeTexNoise')
            ruido.inputs['Scale'].default_value=escala
            ruido.inputs['Detail'].default_value=1.6
            une(coord.outputs['Object'],ruido.inputs[0])
            r=crea('ShaderNodeMapRange')
            for j,k in enumerate([desde,hasta,oscuro,claro]):r.inputs[j+1].default_value=k
            une(ruido.outputs[0],r.inputs[0])
            mezcla=crea('ShaderNodeMixRGB');mezcla.blend_type='MULTIPLY'
            mezcla.inputs[0].default_value=1
            une(color,mezcla.inputs[1]);une(r.outputs[0],mezcla.inputs[2])
            color=mezcla.outputs[0]
        for px,py,radio in getattr(ficha,'lunares',[]):
            # Proyectar el lunar en la cara anterior del cuello, en metros.
            centro=((px-ficha.centro[0])/ficha.escala,0,oz+(ficha.centro[1]-py)/ficha.escala)
            plano=crea("ShaderNodeVectorMath");plano.operation="MULTIPLY"
            plano.inputs[1].default_value=(1,0,1)
            une(coord.outputs["Object"],plano.inputs[0])
            distancia=crea("ShaderNodeVectorMath");distancia.operation="DISTANCE"
            une(plano.outputs[0],distancia.inputs[0]);distancia.inputs[1].default_value=centro
            peso_lunar=crea("ShaderNodeMapRange")
            for j,k in enumerate([.5*radio/ficha.escala,1.3*radio/ficha.escala,.84,0]):peso_lunar.inputs[j+1].default_value=k
            une(distancia.outputs["Value"],peso_lunar.inputs[0])
            corte=crea("ShaderNodeSeparateXYZ");une(coord.outputs["Object"],corte.inputs[0])
            delante=crea("ShaderNodeMath");delante.operation="LESS_THAN";delante.inputs[1].default_value=-.04
            une(corte.outputs[1],delante.inputs[0])
            factor=crea("ShaderNodeMath");factor.operation="MULTIPLY"
            une(delante.outputs[0],factor.inputs[0]);une(peso_lunar.outputs[0],factor.inputs[1])
            mancha=crea("ShaderNodeMixRGB");mancha.inputs[2].default_value=(.105,.035,.017,1)
            une(color,mancha.inputs[1]);une(factor.outputs[0],mancha.inputs[0]);color=mancha.outputs[0]
        une(color,b.inputs[0])
        poro=crea('ShaderNodeBump')
        poro.inputs['Strength'].default_value=.31
        poro.inputs['Distance'].default_value=.00009
        une(ruido.outputs[0],poro.inputs['Height'])
        normal=b.inputs["Normal"].links[0].from_node
        if normal.type=="NORMAL_MAP":
            fuerza=crea("ShaderNodeMath");fuerza.operation="SUBTRACT";fuerza.inputs[0].default_value=1
            une(a.outputs["Fac"],fuerza.inputs[1]);une(fuerza.outputs[0],normal.inputs["Strength"])
        une(b.inputs['Normal'].links[0].from_socket,poro.inputs['Normal'])
        une(poro.outputs[0],b.inputs['Normal'])
        if getattr(ficha,"patio",False):
            from pigmento_nispero import brillo
            brillo(o,x,oz,t,b,poro)
    # Relieve de la rótula, surco subrotuliano y vientres de los gemelos.
    lat=abs(x[:,0])-abs(q[7,0])
    dz=x[:,2]-q[7,2]
    delante=paso(.003,-.04,x[:,1]-q[7,1])
    rotula=np.exp(-(lat/.029)**2-(dz/.031)**2)
    borde=np.exp(-(lat/.046)**2-((dz+.038)/.014)**2)
    contorno=np.exp(-((abs(lat)-.031)/.012)**2-(dz/.052)**2)
    gemelo=np.exp(-((lat+.017)/.029)**2-((dz+.148)/.064)**2)
    variacion=delante*(.19*rotula-.24*borde-.19*contorno)+.084*gemelo
    rgb=1+variacion[:,None]*[.83,1,1]-(delante*rotula)[:,None]*[0,.13,.15]
    o.data.attributes.new('Rodilla','FLOAT_VECTOR','POINT').data.foreach_set('vector',rgb.astype('f').ravel())
    t=o.data.materials[0].node_tree
    b=t.nodes['Principled BSDF']
    atributo=t.nodes.new('ShaderNodeAttribute');atributo.attribute_name='Rodilla'
    mul=t.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY'
    t.links.new(b.inputs[0].links[0].from_socket,mul.inputs[1])
    t.links.new(atributo.outputs['Vector'],mul.inputs[2])
    mul.inputs[0].default_value=1
    t.links.new(mul.outputs[0],b.inputs[0])
