"""Materiales metal-rugosidad, los mismos para la foto de taller y para el GLB."""
from viste import *
NAVY=(.0125,.0165,.034)
TAB={'pique':(NAVY,.86,0,'pique_c','pique_n',.55),'canale':(tuple(a*.9 for a in NAVY),.88,0,'pique_c','sarga_n',.7),'sarga':((.0105,.0135,.026),.82,0,'sarga_c','sarga_n',.6),'hilo':((.026,.032,.060),.8,0,None,None,1),'hilo2':((.022,.027,.050),.8,0,None,None,1),
'boton':((.012,.014,.022),.35,0,None,None,1),'nailon':((.0085,.0085,.0095),.62,0,None,'nailon_n',.8),'cuero2':((.010,.010,.011),.46,0,None,'cuero_n',.45),'cuero':((.011,.011,.012),.38,0,None,'cuero_n',.35),'suela':((.013,.013,.013),.82,0,None,None,1),'cordón':((.012,.012,.012),.85,0,None,'nailon_n',.8),'ojal':((.10,.10,.10),.35,1,None,None,1),
'plastico':((.012,.012,.013),.42,0,None,None,1),'plastico2':((.022,.022,.024),.55,0,None,None,1),'goma':((.009,.009,.010),.75,0,None,None,1),'metal':((.30,.30,.31),.30,1,None,None,1),'rojo':((.35,.015,.012),.4,0,None,None,1),
'pistola0':((.013,.013,.014),.55,0,None,None,1),'pistola3':((.030,.031,.034),.36,.85,None,None,1),'funda0':((.0105,.0105,.0115),.52,0,None,'cuero_n',.15),
'bordado':((1,1,1),.72,0,'bordado','bordado_n',.8),'cabeza':((1,1,1),.52,0,'piel_cabeza','piel_cabeza_n',1),'cuerpo':((1,1,1),.44,0,'piel_cuerpo','piel_cuerpo_n',1),'pelo':((1,1,1),.40,0,'pelo_c','pelo_n',1),'mechon':((1,1,1),.50,0,'mechon_c','mechon_n',.8),'mechon_f':((1,1,1),.54,0,'mechon_f','mechon_n',.7),'dientes':((.93,.92,.90),.28,0,U+'teeth/teeth_base/teeth.png',None,1),'lengua':((.34,.19,.19),.74,0,U+'tongue/tongue01/tongue01_diffuse.png',None,1),'ojos':((1,1,1),.08,0,U+'eyes/materials/blue_eye.png',None,1),'pestanas':((1,1,1),.95,0,U+'eyelashes/eyelashes02/eyelashes02.png',None,1)}
ALFA={'mechon':'MASK','bordado':'BLEND','ojos':'BLEND','pestanas':'BLEND'}
def imagen(n,dato):
    r=n if '/' in n else SAL+n+'.png';im=bpy.data.images.load(r,check_existing=True)
    if dato:im.colorspace_settings.name='Non-Color'
    return im
def material(k,sss=True):
    if k in bpy.data.materials:return bpy.data.materials[k]
    c,r,me,tc,tn,fu=TAB.get(k,TAB['plastico']);m=bpy.data.materials.new(k);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=me
    if k not in TAB:print('sin material',k)
    if tc:
        i=t.nodes.new('ShaderNodeTexImage');i.image=imagen(tc,False);s=i.outputs[0]
        if c!=(1,1,1):x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*c,1);t.links.new(s,x.inputs[6]);s=x.outputs[2]
        t.links.new(s,b.inputs['Base Color'])
        if k in ALFA:t.links.new(i.outputs[1],b.inputs['Alpha'])
    if tn:i=t.nodes.new('ShaderNodeTexImage');i.image=imagen(tn,True);n=t.nodes.new('ShaderNodeNormalMap');n.inputs[0].default_value=fu;t.links.new(i.outputs[0],n.inputs[1]);t.links.new(n.outputs[0],b.inputs['Normal'])
    if k=='pestanas':b.inputs['Specular IOR Level'].default_value=0
    if k in('cabeza','cuerpo') and sss:b.inputs["Roughness"].default_value=.59;b.inputs['Subsurface Weight'].default_value=.10;b.inputs['Subsurface Radius'].default_value=(.008,.003,.0015)
    if k in('mechon','mechon_f'):      # tono de cada mechón, guardado en el vértice
        l=b.inputs['Base Color'].links[0].from_socket;x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.clamp_result=False;x.inputs[0].default_value=1;a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='Col';t.links.new(l,x.inputs[6]);t.links.new(a.outputs[0],x.inputs[7]);t.links.new(x.outputs[2],b.inputs['Base Color'])
    if k in('pelo','mechon','mechon_f'):b.inputs['Anisotropic'].default_value=.42;g=t.nodes.new('ShaderNodeTangent');g.direction_type='UV_MAP';g.uv_map='UV';t.links.new(g.outputs[0],b.inputs['Tangent']);b.inputs['Specular IOR Level'].default_value=.26
    m.use_backface_culling=False;return m
def objetos(P,sss=True):
    """Une las piezas por material-familia."""
    O=[]
    for z in P:
        o=malla(z['n'],z['v'],z['f'],z['uv'],material(z['mat'],sss));O.append(o)
        if z.get('nor') is not None:o.data.normals_split_custom_set(z['nor'].tolist())
        if z.get('col') is not None:o.data.color_attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[z['col'],np.ones(len(z['v']))].astype('f').ravel())
        if z.get('sub'):o.modifiers.new('s','SUBSURF').render_levels=2
        if z['n'] in('hebilla','micro','radio','grilletes','guantes') or z['mat'] in('pistola0','pistola3','funda0'):
            o.data.set_sharp_from_angle(angle=.7)
    return O

if ficha:
    TAB.update(ojos=((1,1,1),.19,0,'iris',None,1),ceja=(tuple((int(ficha.cejas[i:i+2],16)/255)**2.2 for i in [1,3,5]),.6,0,None,None,1),cana=((.37,.33,.31),.64,0,None,None,1),brillo=(tuple((int(ficha.pelo[i:i+2],16)/255)**2.2*1.4 for i in [1,3,5]),.51,0,None,None,1))
    for n,c in dict(pique=(.076,.12,.105),canale=(.054,.089,.073),sarga=(.033,.052,.045),hilo=(.023,.047,.038),hilo2=(.035,.057,.048),vivo=(.54,.61,.41),pino=(.012,.027,.023),tirantes=(.045,.088,.12),corto=(.019,.032,.052)).items():
        TAB[n]=(c,*TAB.get(n,TAB['pique'])[1:])
TAB['uña']=((.61,.305,.236),.44,0,None,None,1)
# Acabado dental independiente del plástico del equipo.
TAB['esmalte_dental']=((.91,.865,.77),.58,0,None,None,1)
if ficha:
    for k in ('cabeza','cuerpo'):
        c,r,m,t,n,f=TAB[k]
        TAB[k]=((.98,1.,1.),.78,0,t,n,.49 if ficha.sexo=='M' else .71)
    TAB['cordón']=((.033,.032,.031),.79,0,None,'nailon_n',.65)
    TAB['cuero']=((.016,.016,.018),.59,0,None,'cuero_n',.47)
    TAB['hebilla_servicio']=((.057,.058,.061),.50,.5,None,None,1)
TAB['paladar']=((.013,.0035,.004),.98,0,None,None,1)
TAB['lengua']=((.077,.034,.038),.91,0,TAB['lengua'][3],None,1)

if getattr(ficha,'suap',False):
    for k in ('pique','pino','vivo','canale','sarga','hilo','hilo2'):
        TAB[k]=((.014,.024,.056),*TAB[k][1:])
    TAB['fluor']=((.69,.85,.018),.85,0,'pique_c','pique_n',.48)
    TAB['reflectante']=((.51,.534,.56),.48,0,'sarga_c','sarga_n',.36)
