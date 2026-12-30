import os,sys
sys.path.insert(0,os.path.dirname(__file__))
sys.path.append('herramientas')
import gpu_blender
from mats import *
from fichero import ficha,carpeta,SAL
from escena import escena,luces
import dorso
brazo_local=dorso.origen
from mathutils import Vector
s=escena(375,500,24)
print('GPU',gpu_blender.activa())
if "final" in sys.argv:s.cycles.samples=48;s.cycles.transparent_max_bounces=160
luces(s,ambiente=.34)
bpy.data.objects["clave"].location=(-1.5,-2.5,2.7);bpy.data.objects["clave"].data.energy=86;bpy.data.objects["relleno"].data.energy=30;bpy.data.objects["contra"].data.energy=15
v,p,y,Q,q,x,dz=persona()
oz=x[OJOS['l'],2].mean()
# Fuente pequeña alta sobre el eje óptico para conservar el brillo de ambos ojos.
destello=bpy.data.lights.new("reflejo","AREA");destello.energy=3.2;destello.size=.14
luz_ojo=bpy.data.objects.new("reflejo",destello);s.collection.objects.link(luz_ojo)
luz_ojo.location=(.22,-1.14,oz+.23)
luz_ojo.rotation_euler=(Vector((0,-.14,oz))-luz_ojo.location).to_track_quat("-Z","Y").to_euler()
alto=x[cuerpo,2].max()
print('MEDIDA',SAL,alto,oz,x[OJOS['l']].mean(0),q[[11,12,13]],np.linalg.norm(p[13]-y[0][2]))
np.savez(SAL+'anatomia.npz',x=x,v=v,q=q,p=p,W=W,caras=FC,oz=oz)
gris=bpy.data.materials.new('arcilla')
gris.diffuse_color=(.42,.42,.42,1)
if "encaje" in sys.argv:gris.diffuse_color=(.54,.29,.2,1)
def suaviza(o):
    o.modifiers.new('suave','SUBSURF').render_levels=2
    return o
def toma(nombre,centro,angulo,alto,w,h,elevacion=0):
    if getattr(ficha,"coleta_fila",False) and nombre in ("nuca","lado"):
        centro[2]=oz-.047
        centro[1]=-.016
        alto=.357
    if getattr(ficha,"peinado","")=="ondas" and nombre in ("nuca","lado"):
        centro[2]=oz-.134
        centro[1]=.004
        w,h=854,900
    if "cabeza" in sys.argv and nombre not in ("frente","perfil","nuca"):return
    if "nudo" in sys.argv and nombre!="nudo":return
    if ficha.peinado=="alto" and modo=="pelo":
        if nombre=="arriba":alto=.335;centro[1]=-.048
        if nombre=="costado":centro[2]+=.04;alto+=.09
        if nombre=="cuerpo":centro[2]+=.04;alto+=.09
        if nombre in ("nuca","lado"):centro[2]=oz+.026
    if "coronilla" in sys.argv and nombre not in ("arriba","nuca","perfil"):return
    if "bucle" in sys.argv and nombre not in ("frente","perfil"):return
    if "rapida" in sys.argv and nombre not in ("frente","lado","nuca","cuerpo","mano"):return
    if "muestra" in sys.argv and nombre not in ("frente","oblicua","lado","nuca","arriba"):return
    if "dorso_patio" in sys.argv and nombre not in ("cuerpo","costado","mano"):return
    if "miembros" in sys.argv and nombre not in ("cuerpo","mano"):return
    c=bpy.data.objects.new('cámara',bpy.data.cameras.new('cámara'));s.collection.objects.link(c);s.camera=c
    c.data.type='ORTHO';c.data.ortho_scale=alto*max(1,w/h)
    d=esf(angulo,elevacion)
    c.location=Vector(centro)+Vector(d)*3
    c.rotation_euler=Vector(-d).to_track_quat('-Z','Y').to_euler()
    k=1 if 'final' in sys.argv or 'encaje' in sys.argv else 500/max(w,h)
    s.render.resolution_x=round(w*k);s.render.resolution_y=round(h*k)
    s.render.filepath=SAL+nombre+'.png'
    bpy.ops.render.render(write_still=True)
def rostro():
    if "bucle" in sys.argv:
        toma("frente",[0,-.07,oz+.045],0,.15,600,500)
        toma("perfil",[0,-.125,oz+.045],90,.15,600,500)
        return
    a,b=ficha.centro
    escala=ficha.escala
    if 'gafas' in s.objects:
        toma('con-gafas',[(543-a)/escala,-.04,oz+(b-724)/escala],0,1448/escala,1086,1448)
        s.objects['gafas'].hide_render=True
    toma('frente',[(543-a)/escala,-.04,oz+(b-724)/escala],0,1448/escala,1086,1448)
    if 'gafas' in s.objects:s.objects['gafas'].hide_render=False
    cy,h,d,cx,co,g=ficha.camara
    toma('perfil',[0,cy,oz-d],90,h,887,887)
    toma('oblicua',[cx,co,oz-d],g,h,887,887)
from deporte import deportiva
def deporte():
    def añade(nombre,t,f,pesos):
        color=(.045,.088,.12) if nombre=='tirantes' else (.019,.032,.052)
        mat=bpy.data.materials.new(nombre);mat.use_nodes=True;mat.node_tree.nodes["Principled BSDF"].inputs[0].default_value=(*color,1)
        mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.82
        o=suaviza(malla(nombre,t,f,mat=mat))
        o.modifiers.new('ribete','SOLIDIFY').thickness=.0025
    return deportiva(x,q,añade)
modo=sys.argv[sys.argv.index('--persona')+2]
tapado=deporte()
def anatomia():
    o=suaviza(malla('persona',x,FC[~tapado],UVc.reshape(-1,4,2)[~tapado],gris))
    for n,ru in [('ojos','eyes/high-poly/high-poly')]:
        a,f,t=complemento(U+ru+'.mhclo',x)
        malla(n,a,f,t,material(n) if 'encaje' in sys.argv else gris)
    if getattr(ficha,'civil',False) or getattr(ficha,"oficio","")=="GEO":
        a,f,t=complemento(U+'eyelashes/eyelashes02/eyelashes02.mhclo',x)
        malla('pestanas',a,f,t,material('pestanas'))
def cuerpo_entero():
    toma('cuerpo',[0,0,alto*(.505 if hasattr(ficha,"deltoides") else .5)],0,alto*(1.045 if hasattr(ficha,"deltoides") else 1.025),660,1800,2)
    if getattr(ficha,"civil",False) or getattr(ficha,"militar",False):toma('costado',[0,0,alto*.505],90,alto*1.045,660,1800)
def color():
    # Una sola superficie para que no se abran costuras en el cuello.
    tabla=np.array([FT[i] for i in np.where(G=='body')[0]])
    cab=(VT[tabla][:,:,0].min(1)>=CAJA[0])&(W[FC][:,:,[4,5]].sum((1,2))>.6)
    uv=VT[tabla].copy()
    uv[cab]=uv_cabeza(uv[cab].reshape(-1,2)).reshape(-1,4,2)
    o=suaviza(malla('piel',x,FC[~tapado],uv[~tapado],material('cuerpo')))
    dorso.detalle(o,FC[~tapado],brazo_local(v,p,True),material("cuerpo"),brazo_local(v,p,True,True))
    o.data.materials.append(material('cabeza'))
    if getattr(ficha,'segunda',False):
        bs=material('cabeza').node_tree.nodes['Principled BSDF']
        bs.inputs['Subsurface Weight'].default_value=.038
        bs.inputs['Subsurface Radius'].default_value=(.004,.003,.0026)
    dorso.cuello(o,x,oz,q)
    dorso.unas(x,q,p,y,Q)
    o.data.polygons.foreach_set('material_index',cab[~tapado].astype('i'))
    TAB['ojos']=((1,1,1),.12,0,'iris',None,1)
    material("ojos").node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=.31
    for n,ru in [('ojos','eyes/high-poly/high-poly'),('pestanas','eyelashes/eyelashes02/eyelashes02')]:
        a,f,t=complemento(U+ru+'.mhclo',x)
        malla(n,a,f,t,material(n))
def mano():
    toma('mano',q[13]+[0,0,.022],-72,.49,480,1050)
if modo=='mapas':
    import piel
    piel.AN,piel.AL=1536,2928
    tabla=[FT[i] for i in np.where(G=='body')[0]]
    np.save(SAL+'mapa.npy',piel.posiciones(x,tabla))
    lado='male' if ficha.sexo=='H' else 'female'
    im=bpy.data.images.load(U+f'skins/young_caucasian_{lado}2/young_lightskinned_{lado}_diffuse2.png')
    t=np.empty(2048*2048*4,'f');im.pixels.foreach_get(t)
    np.save(SAL+'piel_base.npy',t.reshape(2048,2048,4)[...,:3])
    pinta_brazos(x)
    if getattr(ficha,"militar",False) or getattr(ficha,"civil",False):
        indices=np.where(x[FC,2].min(1)<1.02)[0]
        if getattr(ficha,"patio",False) or getattr(ficha,"peinado",None) in ("afro","platino"):indices=np.arange(len(FC))
        np.save(SAL+"altura_piel.npy",piel.raster(x[:,2:3],tabla,indices,2048)[:,:,0])
        if getattr(ficha,"patio",False):np.save(SAL+"lateral_piel.npy",piel.raster(x[:,:2],tabla,indices,2048))
    if os.path.exists(SAL+"tono.npy"):os.unlink(SAL+"tono.npy")
else:
    if modo in ('gris','cuerpo'):anatomia()
    else:color()
    if modo=='pelo':
        from peinado import peina
        TAB['ceja']=(tuple((int(ficha.cejas[i:i+2],16)/255)**2.2 for i in [1,3,5]),.6,0,None,None,1)
        TAB["cana"]=((.19,.17,.16) if hasattr(ficha,"deltoides") else (.39,.34,.31),.64,0,None,None,1)
        if hasattr(ficha,'canas_barba'):TAB["cana"]=((.46,.44,.42),.62,0,None,None,1)
        TAB["brillo"]=(tuple((int(ficha.pelo[i:i+2],16)/255)**2.2*1.55 for i in [1,3,5]),.44,0,None,None,1)
        if getattr(ficha,'gafas',False):
            from gafas import monta
            monta(np.load(SAL+ficha.soporte_barba) if hasattr(ficha,"soporte_barba") else x,oz)
            TAB['cana']=((.45,.44,.42),.59,0,None,None,1)
        if hasattr(ficha,"ceja_foto"):
            TAB["mechon"]=(TAB["mechon"][0],.72,0,"mechon_c","mechon_n",.36)
        objetos(peina(x,oz))
        if ficha.peinado=="ondas":s["melena_barrio"]=True
        if "nudo" in sys.argv:toma("nudo",[0,.012,oz+.137],36,.16,770,650)
        material("ceja").node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value=.095
        mat=material("mechon");bs=mat.node_tree.nodes["Principled BSDF"]
        mat.node_tree.links.new(bs.inputs[0].links[0].from_socket,bs.inputs["Emission Color"]);bs.inputs["Emission Strength"].default_value=.085
        bs.inputs["Specular IOR Level"].default_value=.095
    if modo not in ("gris","cuerpo"):
        t=material("pestanas").node_tree;b=t.nodes["Principled BSDF"];al=b.inputs["Alpha"];m=t.nodes.new("ShaderNodeMath");m.operation="MULTIPLY";m.inputs[1].default_value=getattr(ficha,"pestanas",.50);t.links.new(al.links[0].from_socket,m.inputs[0]);t.links.new(m.outputs[0],al)
    if modo!="cuerpo" and modo!="prenda":rostro()
    if modo!="gris" or "silueta" in sys.argv:cuerpo_entero()
    if modo=="pelo" and "final" in sys.argv:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=SAL+"estudio.blend",relative_remap=True,copy=True)
    if modo=='pelo':
        toma('nuca',[0,-.045,oz-(.008 if ficha.barba else .014)],180,(getattr(ficha,"plano_pelo",.304 if ficha.barba else .290)),724,724)
        toma('lado',[0,-.052,oz-(.008 if ficha.barba else .014)],-90,(getattr(ficha,"plano_pelo",.304 if ficha.barba else .290)),724,724)
        toma('arriba',[0,-.063,oz+.007],0,(.306 if ficha.barba else .294),724,724,66)
    if modo!='gris' and not (hasattr(ficha,'mano_aprobada') and os.path.exists(SAL+'mano.png')):
        # Mostrar solo el brazo que llena el encuadre, sin el muslo detrás.
        for obj in list(s.objects):
            if obj.type=='MESH':obj.hide_render=True
        sel=W[FC][:,:,11:29].sum((1,2))>1.8
        Q=relajada(p,.22)
        # Apertura relajada de la 06. Orientar cada falange en el marco del antebrazo.
        j=posar(p,Q);eje=u(j[12]-j[13]);lat=j[17]-j[26];lat=u(lat-eje*(eje@lat))
        for d,i in enumerate([17,20,23,26]):
            for k in range(3):
                hueso=i+k
                vector=(p[hueso+1] if k<2 else y[0][d+1])-p[hueso]
                sentido=-eje+lat*[.073,.019,-.041,-.115][d]+np.cross(eje,lat)*[.105,.22,.33][k]
                Q[hueso]=lleva(Q[hueso]@vector,sentido)@Q[hueso]
        bra=deforma(v,W,p,Q,posar(p,Q));j=posar(p,Q)
        eje=u(j[12]-j[13]);lat=j[17]-j[26];lat=u(lat-eje*(eje@lat))
        bra=(bra-j[13])@np.stack([lat,np.cross(eje,lat),eje],1)
        mano_malla=suaviza(malla('antebrazo',bra,FC[sel],UVc.reshape(-1,4,2)[sel],material('cuerpo') if modo!='cuerpo' else gris))
        mano_malla.data.attributes.new("Rodilla","FLOAT_VECTOR","POINT").data.foreach_set("vector",np.ones_like(bra,dtype="f").ravel())
        if modo!="cuerpo":dorso.detalle(mano_malla,FC[sel],bra,material("cuerpo"),(j-j[13])@np.stack([lat,np.cross(eje,lat),eje],1))
        if modo!="cuerpo":
            base=np.stack([lat,np.cross(eje,lat),eje])
            dorso.unas(bra,(j-j[13])@base.T,p,y,Q,base,(0,))
        # La mano se fotografía en coordenadas locales. Desplazar con ella el estudio.
        for luz in s.objects:
            if luz.type=="LIGHT":luz.location.z-=1.23
        toma('mano',[0,0,.012 if ficha.barba else .021],0,.434*ficha.altura/1.70,460,1050)
