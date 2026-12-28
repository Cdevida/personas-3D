import os,sys,subprocess,random,json
from math import *
from pathlib import Path
from functools import lru_cache
import bpy
from mathutils import Vector,Matrix
sys.dont_write_bytecode=True
sys.path.insert(0,os.getcwd())
from comprobar import trazar
bpy.ops.wm.read_factory_settings(use_empty=True)
azar=random.Random(652)
entre=azar.uniform
elegir=azar.choice
datos=dict(limites=dict(minX=-20,maxX=20,minZ=-14,maxZ=14),obstaculos=[],objetos=[],entradas=[])
grupos={}
imagenes={}
tintes={}
def imagen(nombre,lineal=False):
    if nombre not in imagenes:
        im=bpy.data.images.load(os.path.abspath('Temporal/'+nombre))
        if lineal: im.colorspace_settings.name='Non-Color'
        imagenes[nombre]=im
    return imagenes[nombre]
def material(nombre,tipo='',color='ffffff',escala=1,metal=0,rug=.62):
    m=bpy.data.materials.new(nombre)
    
    m.use_backface_culling=tipo!='Hoja'
    nodos=m.node_tree.nodes
    unir=m.node_tree.links.new
    bs=nodos.get('Principled BSDF')
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rug
    rgb=tuple((a/255)**2.2 for a in bytes.fromhex(color))+(1,)
    bs.inputs[0].default_value=rgb
    def mapa(n,dato=False):
        t=nodos.new('ShaderNodeTexImage')
        t.image=imagen(n,dato)
        return t.outputs
    if tipo:
        cartel=tipo.startswith(('Paso','Rótulo','Revistas'))
        tex=mapa(tipo+('.png' if cartel or tipo=='Hoja' else '.jpg'))
        salida=tex[0]
        if color!='ffffff':
            tintes[nombre]=rgb
            mezcla=nodos.new('ShaderNodeMixRGB')
            mezcla.blend_type='MULTIPLY'
            mezcla.inputs[0].default_value=1
            mezcla.inputs[2].default_value=rgb
            unir(salida,mezcla.inputs[1])
            salida=mezcla.outputs[0]
        unir(salida,bs.inputs[0])
        if tipo=='Hoja':
            corte=nodos.new('ShaderNodeMath')
            corte.operation='GREATER_THAN'
            corte.inputs[1].default_value=.48
            unir(tex[1],corte.inputs[0])
            unir(corte.outputs[0],bs.inputs['Alpha'])
        if not cartel:
            normal=nodos.new('ShaderNodeNormalMap')
            unir(mapa(tipo+'N.jpg',True)[0],normal.inputs['Color'])
            unir(normal.outputs[0],bs.inputs['Normal'])
            unir(mapa(tipo+'R.jpg',True)[0],bs.inputs['Roughness'])
    grupos[nombre]=([],[],[],escala)
    return nombre
for t,s in [('Baldosa',4.8),('Asfalto',4),('Corteza',1.3),('Piedra',2),('Madera',1.7),('Hoja',0)]:
    material(t,t,escala=s)
for t in ['Paso','Revistas']+['Rótulo'+str(i) for i in range(4)]: material(t,t,escala=0)
for t,c in zip(['Albero','Salmón','Cal','Oliva','Almagre','Arena','Barro','Tierra'],['ffce80','e39376','fffefa','abc0a1','b04b35','decbb4','c47350','684732']):
    material(t,'Revoco',c,5.7)
for t,c in zip(['Forja','Botella','Latón','Marfil','Cereza','Mostaza','Zinc','Petróleo'],['373e41','206257','efb55b','fff8db','cf3427','ffbc12','929289','255975']):
    material(t,'Hierro',c,1,.48)
material('Cristal','','344752',rug=.19,metal=.55)
material('Vidrio','','7196a0',rug=.25,metal=.52)
material('Ópalo','','ffdda1',rug=.38)
material('Sombra','','251f20')
material('Lino','Revoco','fff7dc',1.2)
material('Lona','Revoco','bc3e2d',1.2)
material('Follaje','Hoja','bdd38e',0)
material('Naranja','','ed8114')
F,B,M,P,C,D='Forja','Botella','Madera','Piedra','Cal','Sombra'
@lru_cache(None)
def sculta(orden):
    ruta=Path('Temporal/pieza.obj')
    subprocess.run(['sculta','eval','--strict','--out',str(ruta)],input='pieza='+orden+'\n',text=True,check=True,stdout=subprocess.DEVNULL)
    v,f=[],[]
    for linea in ruta.read_text().splitlines():
        p=linea.split()
        if p and p[0]=='v': v.append(Vector(map(float,p[1:])))
        if p and p[0]=='f': f.append(tuple(int(a.split('/')[0])-1 for a in p[1:]))
    return v,f
def situar(x=0,z=0,g=0):
    global origen,giro,angulo
    angulo=g
    origen=Vector((x,-z,0))
    giro=Matrix.Rotation(g,3,'Z')
situar()
def punto(x,z,h): return Vector((x,-z,h))
def poner(m,v,f,uv=None):
    vs,fs,us,s=grupos[m]
    n=len(vs)
    vs.extend(origen+giro@p for p in v)
    fs.extend(tuple(n+i for i in cara) for cara in f)
    if uv: us.extend(uv)
    else:
        for cara in f:
            a,b,c=(v[i] for i in cara[:3])
            normal=(b-a).cross(c-a)
            eje=max(range(3),key=lambda j:abs(normal[j]))
            i,j=[(1,2),(0,2),(0,1)][eje]
            us.extend((v[k][i]/s,v[k][j]/s) for k in cara)
def pieza(m,x,z,h,orden,tam=(1,1,1),rot=None):
    v,f=sculta(orden)
    mat=Matrix.Diagonal(Vector(tam))
    if rot is not None: mat=rot@mat
    p=punto(x,z,h)
    poner(m,[p+mat@a for a in v],f)
def caja(m,x,z,h,a,b,c,bisel=0,incl=0):
    orden='box(1,1,1)'
    if bisel:
        orden=f'box({a:.6f},{b:.6f},{c:.6f}) | bevel(all,{min(bisel,min(a,b,c)*.32):.6f})'
        a=b=c=1
    pieza(m,x,z,h,orden,(a,b,c),Matrix.Rotation(incl,3,'X') if incl else None)
def cilindro(m,x,z,h,r,l,n=12):
    pieza(m,x,z,h,f'cyl(1,1,segs={n})',(r,r,l))
def torno(m,x,z,h,perfil,n=16):
    pieza(m,x,z,h,f'revolve({perfil},segs={n})')
def barra(m,a,b,r,n=6,fin=1):
    p,q=punto(*a),punto(*b)
    medio=(p+q)/2
    pieza(m,medio.x,-medio.y,medio.z,f'cone(1,{fin},1,segs={n})' if fin!=1 else f'cyl(1,1,segs={n})',(r,r,(p-q).length),Vector((0,0,1)).rotation_difference(q-p).to_matrix())
def lamina(m,p,u,v):
    poner(m,[p-u-v,p+u-v,p+u+v,p-u+v],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)])
def rotulo(m,x,z,h,a,b):
    lamina(m,punto(x,z,h),Vector((a/2,0,0)),Vector((0,0,b/2)))
def sitio(x,z,g=pi,h=None):
    p=origen+giro@punto(x,z,0)
    d=dict(x=round(p.x,4),z=round(-p.y,4),yaw=round(angulo+g,7))
    if h is not None: d['altura']=h
    return d
def obst(a,b,h,x=0,z=0):
    p=sitio(x,z,0)
    if b: p.update(tipo='caja',ancho=a,fondo=b)
    else:
        del p['yaw']
        p.update(tipo='circulo',radio=a)
    datos['obstaculos'].append(dict(**p,alto=h))
def uso(tipo,*sitios):
    i=1+sum(o['tipo']==tipo for o in datos['objetos'])
    datos['objetos'].append(dict(tipo=tipo,id=f'{tipo}_{i}',sitios=sitios))
def hojas(x,z,h,t,n):
    for i in range(n):
        a=entre(0,tau)
        b=entre(-1.23,1.35)
        u=Vector((cos(a),sin(a),0))
        v=Vector((-sin(a)*cos(b),cos(a)*cos(b),sin(b)))
        l=t*entre(.65,1.22)/2
        lamina(elegir(['Hoja','Hoja','Follaje']),punto(x,z,h)+v*l,u*l*.92,v*l)
# Acera, calzada y vados. Los dos extremos del paso comparten la misma cota.
caja('Baldosa',0,-3.6,-.15,40,20.8,.3)
caja('Asfalto',0,9.8,-.225,40,5.2,.21)
caja('Baldosa',0,13.4,-.15,40,1.2,.3)
for lado in [1,-1]:
    borde=6.8 if lado==1 else 12.8
    largo=.4 if lado==1 else .4
    for i in range(-20,20):
        if 4<=i<8: continue
        caja(P,i+.5,borde+lado*largo/2,-.105,.994,largo,.21,.009)
    def rampa(x1,x2,y1,y2):
        vs=[punto(x,borde+lado*d,h) for x,y in [(x1,y1),(x2,y2)] for d,h in [(0,0),(largo,y),(largo,-.21),(0,-.21)]]
        fs=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1),(4,5,6,7)]
        poner(P,vs,fs if lado==1 else [f[::-1] for f in fs])
    rampa(3.999,4.5,0,-.12)
    rampa(4.5,7.5,-.12,-.12)
    rampa(7.5,8.001,-.12,0)
for i in range(7): caja(C,6,7.55+i*.75,-.118,3,.43,.004)
for i in range(-19,20,4):
    if abs(i-6)>3: caja(C,i,9.8,-.118,1.9,.095,.004)
# Sumideros y tapas enrasadas
for x in [-12.5,-3.5,9.3,16.9]:
    caja(F,x,7.41,-.119,.61,.326,.006)
    for k in range(12): caja(D,x-.27+.049*k,7.41,-.115,.027,.257,.004)
for x,z in [(-3.3,4.76),(7.7,.67),(-10.25,-3.89),(15.58,-7.2)]:
    cilindro(F,x,z,.001,.311,.003,24)
    cilindro('Zinc',x,z,.003,.283,.003,24)
    for k in range(-5,6):
        caja(F,x,z+.046*k,.005,2*sqrt(.068-(k*.046)**2),.017,.002)
# Arquitectura modular
def maceta(x,z,h):
    torno('Barro',x,z,h,[(.105,0),(.143,.19),(.16,.19),(.16,.23)],8)
    hojas(x,z,h+.22,.415,14)
def toldo(x,a,m):
    for i in range(15):
        tela=m if i%2 else 'Lino'
        u=x+a*(i-7)/15
        caja(tela,u,.78,2.95,a/15,1.45,.038,0,.32)
        caja(tela,u,1.46,2.63,a/15,.04,.2)
    for s in [-1,1]: barra(F,(x+s*a*.48,.18,2.13),(x+s*a*.48,1.44,2.71),.017)
def ventana(x,h,balcon):
    caja('Arena',x,.067,h+1,1.68,.16,2.32)
    caja(D,x,.16,h+1,1.49,.08,2.15)
    caja(elegir(['Cristal','Vidrio']),x,.206,h+1,1.32,.04,2.01)
    for u in [-.65,0,.65]: caja('Marfil',x+u,.24,h+1,.055,.05,2.05)
    for y in [.08,1.55,2]: caja('Marfil',x,.24,h+y,1.33,.05,.058)
    caja(C,x,.17,h+2.17,1.88,.37,.135,.017)
    caja(P,x,.24,h-.06,1.85,.54,.12,.012)
    n=elegir([2,4,6,10,14,20])
    m=elegir(['Arena','Botella','Madera','Marfil'])
    for j in range(n): caja(m,x,.272,h+1.98-.098*j,1.42,.06,.092)
    if balcon:
        caja(P,x,.495,h-.1,2.27,1,.18,.021)
        for k in range(15):
            u=x+(k-7)*.14
            caja(F,u,.91,h+.47,.026,.026,.94)
            if k%3==1:
                pieza(F,u,.91,h+.49,'torus(0.124,0.012,segs=10,rings=4)',rot=Matrix.Rotation(pi/2,3,'X'))
        for s in [-1,1]:
            barra(F,(x+s*.82,.17,h-.59),(x+s*.82,.84,h-.158),.032)
            for k in range(1,5): caja(F,x+s*.99,.91-.14*k,h+.47,.026,.026,.94)
        for y in [.09,.78,.94]:
            caja(F,x,.91,h+y,2.04,.046,.048)
            for s in [-1,1]: caja(F,x+s*.99,.51,h+y,.04,.82,.045)
        if azar.random()<.66:
            for u in [-.66,.58]: maceta(x+u,.95,h+.795)
def comercio(i):
    m=[B,'Almagre'][i]
    caja(m,0,.14,1.68,6.65,.32,3.36,.018)
    for j in [-1,0,1]:
        caja('Cristal',2*j,.31,1.48,1.87,.06,2.37)
        for y in [.35,2.29]: caja('Latón',2*j,.362,y,1.9,.055,.041)
        if not i:
            caja(B,2*j,.37,.605,1.89,.09,.844,.017)
            caja(M,2*j,.41,1.032,1.89,.17,.086,.013)
            if j:
                for t in range(5):
                    torno([B,'Almagre','Mostaza'][t%3],2*j+(t-2)*.24,.42,1.075,[(.065,0),(.063,.26),(.029,.31),(.028,.403)],8)
                    cilindro('Lino',2*j+(t-2)*.24,.42,1.217,.067,.119,8)
            else:
                caja(M,0,.448,1.33,1.63,.127,2.53,.014)
                caja('Cristal',0,.528,1.65,1.39,.047,1.72)
                caja('Latón',.592,.576,1.23,.05,.062,.36)
            continue
        for k in range(2):
            caja(M,2*j,.397,.38+k*.66,1.77,.16,.07)
            for t in range(11):
                alto=entre(.18,.43)
                caja(elegir(['Lino','Mostaza','Cereza',B,'Petróleo','Arena']),2*j+(t-5)*.148,.41,.42+k*.66+alto/2,.132,.11,alto)
    if i: rotulo('Rótulo1',0,.315,3.02,5.6,.72)
    else:
        caja(B,0,1.475,2.568,5.21,.06,.47,.012)
        rotulo('Rótulo0',0,1.509,2.568,5.18,.46)
    if not i: toldo(0,6.48,'Lona')
    uso('escaparate',sitio(-1.12,1.64),sitio(1.12,1.64))
def portal():
    caja(P,0,.22,.075,2.86,1.72,.15,.018)
    caja(P,0,.32,.222,2.58,.85,.155,.018)
    caja(D,0,.12,1.77,2.36,.29,3.02)
    for s in [-1,1]:
        caja(C,1.21*s,.185,1.81,.26,.38,3.22,.02)
        caja(M,.49*s,.282,1.59,.968,.11,2.58,.02)
        for y in [.74,1.53,2.34]:
            caja('Almagre',.49*s,.35,y,.75,.05,.65,.02)
            caja(M,.49*s,.38,y,.63,.03,.54,.009)
        barra('Latón',(.14*s,.44,1.24),(.14*s,.44,1.65),.034)
    caja(F,1.24,.39,1.46,.194,.065,.37,.017)
    for j in range(4): caja('Latón',1.24,.43,1.369+.05*j,.123,.02,.031)
    caja(C,0,.24,3.32,2.92,.49,.21,.024)
    obst(2.87,1.12,.3,0,.54)
    uso('portal',sitio(0,1.72))
    datos['entradas'].append(dict(id='portal_1',**sitio(0,1.72,0)))
def edificio(a,f,m,i):
    h=[10.44,10.94,10.61,10.23,10.75][i%5]
    caja(m,0,-f/2,h/2,a,f,h)
    obst(a,f+.57,h,0,-f/2+.285)
    caja(P,0,.062,.36,a,.145,.72)
    for y in [3.51,6.87,h-.42,h]:
        caja(C,0,.099,y,a,.25,.135)
    caja('Barro',0,-f/2+.16,h+.137,a,f+.32,.16,.024)
    for s in [-1,1]:
        cilindro('Zinc',s*(a/2-.23),.22,5,.062,10,8)
    for j in range(3):
        x=(j-1)*a*.31
        for piso in [0,1]: ventana(x,3.87+piso*3.23,piso==0 or (i+j)%3==0)
        if i not in (1,3) and (i!=2 or j!=1): ventana(x,.84,False)
    if i==2: portal()
    if i in (1,3): comercio(i//2)
    if i in (0,4,6): toldo(0,2.85,B)
for i,m in enumerate(['Oliva','Albero','Salmón','Cal','Albero']):
    situar(-16+8*i,-10.65)
    edificio(8,3.35,m,i)
for i,m in enumerate(['Cal','Salmón','Oliva']):
    situar(-16.58,-7.75+i*5.8,pi/2)
    edificio(5.8,3.42,m,5+i)
# Mobiliario
for x,z,g in [(-5.1,.5,.18),(4.68,-3.1,-.38),(13.7,.3,-1.34)]:
    situar(x,z,g)
    obst(2.12,.76,.93,0,-.07)
    uso('banco',*[sitio(u,0,0,.46) for u in [-.63,0,.63]])
    for i in range(5): caja('Madera',0,(i-2)*.103,.43,2.1,.095,.06,.008)
    for i in range(3): caja(M,0,-.266-i*.036,.598+i*.129,2.1,.044,.116,.008,-.25)
    for u in [-.84,.84]:
        for s in [-1,1]:
            barra(F,(u,.255*s,.024),(u,.132*s,.39),.046,8)
            cilindro(F,u,s*.255,.024,.076,.048)
        caja(F,u,0,.365,.095,.53,.071,.01)
        barra(F,(u,-.18,.36),(u,-.38,.904),.036)
        barra(F,(u,.18,.44),(u,.18,.67),.024)
        caja(F,u,-.065,.677,.067,.543,.053,.015)
for x,z in [(-13,5.9),(-2.2,-5.7),(3.12,5.75),(15,-5.7)]:
    situar(x,z)
    obst(.235,0,4.81)
    torno(F,0,0,0,[(.22,0),(.22,.08),(.175,.12),(.15,.24),(.145,.65),(.166,.7),(.16,.76),(.095,.88),(.084,1.14),(.066,3.54),(.111,3.6),(.094,3.72),(.26,3.87),(.26,3.94)])
    for h in [.18,.8,1.15,3.52]: cilindro('Latón',0,0,h,.18 if h<.8 else .112,.033)
    pieza('Ópalo',0,0,4.195,'cone(.223,.335,.54,segs=6)')
    for i in range(6):
        a=i*pi/3
        barra(F,(cos(a)*.23,sin(a)*.23,3.92),(cos(a)*.34,sin(a)*.34,4.47),.024)
    torno(F,0,0,4.45,[(.39,0),(.39,.07),(.14,.209),(.06,.262),(.04,.375)],6)
situar(-1.6,2.2)
obst(.39,.77,1.17,0,.134)
uso('fuente',sitio(0,.98))
torno(B,0,0,0,[(.19,0),(.19,.07),(.14,.12),(.097,.82),(.16,.88),(.13,1.02),(.165,1.08),(.08,1.17)])
torno(F,0,.284,.61,[(.057,0),(.19,.081),(.217,.158),(.212,.182),(.185,.174),(.15,.101),(.041,.059)])
barra('Latón',(0,.074,.98),(0,.3,.98),.035,12)
cilindro('Latón',0,.28,.942,.04,.108)
cilindro('Latón',0,.17,1.037,.043,.063)
# Quiosco de chapa con mostrador, expositores y cubierta a cuatro aguas
situar(-11.55,-.56,.36)
obst(3.43,2.48,3.47,0,.15)
uso('quiosco',sitio(-.48,1.99),sitio(.48,1.99))
caja(B,0,0,1.31,3.36,2.1,2.62,.043)
caja(D,0,1.06,1.69,3,.04,1.52)
caja(M,0,1.19,1,3.36,.41,.098,.019)
for s in [-1,1]:
    caja('Latón',s*1.61,1.06,1.32,.052,.06,2.58)
    rotulo('Revistas',s*.986,1.097,1.71,1.01,1.265)
    lamina('Revistas',punto(s*1.686,0,1.5),Vector((0,s*.87,0)),Vector((0,0,.93)))
for j in range(3):
    for lado in [-1,1]:
        caja('Latón',lado*.986,1.126,1.088+.316*j,1.015,.043,.019)
for j in range(3):
    caja('Lino',.14,1.27,1.078+j*.042,.47,.228,.039,.006)
caja('Petróleo',-.29,1.158,1.36,.27,.12,.43,.01)
for j in range(5): caja('Lino',-.29,1.222,1.25+.05*j,.175,.012,.014)
for j in [-1,0,1]:
    rotulo('Revistas',j*.972,1.057,.51,.905,.74)
    caja('Latón',j*.972,1.094,.467,.91,.032,.02)
caja(B,0,0,2.74,3.91,2.8,.47,.03)
rotulo('Rótulo2',0,1.409,2.736,3.12,.4)
caja('Latón',0,0,2.985,3.99,2.87,.05,.009)
pieza(B,0,0,3,'loft([(0,[(-2,-1.45),(2,-1.45),(2,1.45),(-2,1.45)]),(.46,[(-1,-.47),(1,-.47),(1,.47),(-1,.47)])],segs=8)')
caja(F,0,0,3.46,2.04,.98,.08,.019)
# Marquesina
situar(12.5,5.03)
obst(4.22,1.57,2.71)
uso('parada',*[sitio(x,1.31,0) for x in [-1,0,1]])
for x in [-1.97,0,1.97]:
    cilindro(F,x,-.69,1.26,.066,2.52)
    barra(F,(x,-.69,2.02),(x,.53,2.57),.04)
for s in [-1,1]:
    caja('Vidrio',s*.982,-.702,1.33,1.89,.04,2.06)
    caja('Mostaza',s*.982,-.67,1.32,1.88,.036,.056)
caja(F,0,0,2.59,4.33,1.79,.16,.031)
caja('Petróleo',0,.85,2.49,4.25,.134,.45,.026)
rotulo('Rótulo3',0,.921,2.49,3.26,.405)
caja(F,2,0,1.29,.1,1.42,2.52,.019)
rotulo('Revistas',-1.42,-.651,1.68,.74,.96)
for x,z in [(-8.89,.57),(15.46,5.61),(-3.43,-5.77)]:
    situar(x,z)
    obst(.265,0,.865)
    torno(B,0,0,0,[(.19,0),(.217,.1),(.24,.74),(.256,.78),(.256,.84),(.215,.84),(.2,.62)])
    cilindro(D,0,0,.658,.201,.02)
    for i in range(12):
        a=i*pi/6
        barra(F,(.2*sin(a),.2*cos(a),.109),(.24*sin(a),.24*cos(a),.762),.013)
    uso('apoyo',sitio(0,.83))
for x in [-15,-10,-7,-4,0,3.67,8.48,17.4,19.5]:
    situar(x,6.53)
    obst(.115,0,.8)
    torno(F,0,0,0,[(.104,0),(.104,.07),(.07,.105),(.058,.65),(.085,.72),(.06,.777),(.025,.8)],10)
    cilindro('Marfil',0,0,.61,.065,.065,10)
situar(5.44,-8.14)
obst(.34,0,1.42)
torno('Mostaza',0,0,0,[(.33,0),(.32,.08),(.245,.159),(.245,.96),(.265,1.06),(.265,1.29),(.31,1.32),(.265,1.36),(.087,1.434)])
caja(F,0,.258,1.133,.396,.075,.126,.018)
caja('Latón',0,.301,1.21,.434,.132,.046,.01)
caja('Lino',0,.252,.827,.235,.024,.29)
uso('apoyo',sitio(0,.89))
situar(8.06,6.43,-.75)
obst(.09,0,3.04)
cilindro('Zinc',0,0,1.372,.046,2.744)
caja('Zinc',0,0,2.62,.836,.059,.836,.016)
rotulo('Paso',0,.031,2.62,.81,.81)
# Terraza con tableros de mármol y sillas de tubo
for x in [-9.69,-6.61]:
    situar(x,-6.41)
    obst(.49,0,.773)
    cilindro(C,0,0,.746,.48,.052,24)
    torno(F,0,0,0,[(.294,0),(.276,.05),(.068,.137),(.048,.64),(.18,.72)])
    for s in [-1,1]:
        cilindro('Marfil',s*.18,.04,.828,.065,.112)
        situar(x+s*.87,-6.41,-s*1.35)
        obst(.53,.58,.885)
        for u in [-.205,.205]:
            for v in [-.202,.202]: barra(F,(u,v,0),(u*.83,v*.83,.462),.018)
            barra(F,(u,-.174,.441),(u,-.263,.877),.018)
        for i in range(4): caja(M,0,i*.108-.16,.45,.457,.095,.034,.006)
        for h in [.722,.828]: caja(M,0,-.24,h,.474,.045,.086,.009)
    situar(x,-6.41)
    uso('apoyo',sitio(0,1.11))
for x,z in [(-13.71,-4.29),(-4.83,-8.82),(3.48,-8.79),(17.2,2.76)]:
    situar(x,z)
    obst(1.74,.81,.92)
    caja('Barro',0,0,.264,1.67,.76,.528,.043)
    caja('Arena',0,0,.49,1.74,.81,.1,.02)
    caja('Tierra',0,0,.548,1.58,.69,.028)
    for i in range(17):
        a,b=entre(-.73,.73),entre(-.26,.26)
        hojas(a,b,.55,.44,11)
        pieza(elegir(['Lona','Lino','Mostaza']),a,b,.84,'icosphere(.056,subdiv=0)')
# Naranjos
for x,z in [(-8.1,3.64),(2.11,-2.16),(10.75,-4.59)]:
    situar(x,z)
    obst(1.48,1.48,5.85)
    caja('Tierra',0,0,.008,1.38,1.38,.028)
    for s in [-1,1]:
        caja(P,.69*s,0,.026,.106,1.48,.066,.01)
        caja(P,0,.69*s,.026,1.27,.106,.066,.01)
    for j in range(7):
        a=j*tau/7
        barra('Corteza',(0,0,.44),(.49*cos(a),.49*sin(a),.03),.108,7,.28)
    barra('Corteza',(0,0,0),(.106,0,.96),.24,10,.73)
    barra('Corteza',(.099,0,.88),(-.067,.035,1.89),.183,10,.77)
    for j in range(11):
        a=j*2.4
        r=entre(1.13,1.73) if j<8 else entre(.32,.93)
        cima=entre(3.01,4.28) if j<8 else entre(4.35,5.03)
        p=(cos(a)*r*.53,sin(a)*r*.53,entre(2.15,2.81))
        barra('Corteza',(-.045,0,entre(1.44,1.84)),p,.1,8,.64)
        for k in range(4):
            q=(r*cos(a)+entre(-.55,.55),r*sin(a)+entre(-.55,.55),cima+entre(-.46,.44))
            codo=tuple(.56*u+.44*v+azar.uniform(-.165,.165) for u,v in zip(p,q))
            barra('Corteza',p,codo,.056,7,.697)
            barra('Corteza',codo,q,.04,6,.31)
            for l in range(24):
                u,v,h=[b+entre(-.43,.43) for b in q]
                hojas(u,v,h,.472,5)
                if azar.random()<.14: pieza('Naranja',u,v,h,'icosphere(.068,subdiv=0)')
trazar(datos)
Path('Calle.json').write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n')
for nombre,(v,f,uv,s) in grupos.items():
    if not v: continue
    m=bpy.data.meshes.new(nombre)
    m.from_pydata(v,[],f)
    m.materials.append(bpy.data.materials[nombre])
    m.uv_layers.new().data.foreach_set('uv',[x for par in uv for x in par])
    m.update()
    o=bpy.data.objects.new(nombre,m)
    bpy.context.collection.objects.link(o)
print('Triángulos',sum(len(f)-2 for _,caras,_,_ in grupos.values() for f in caras),flush=True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath('Calle.glb'),export_format='GLB',export_yup=True,export_image_format='AUTO')
# El exportador omite la multiplicación de color del nodo MixRGB.
import struct
archivo=Path('Calle.glb')
glb=archivo.read_bytes()
largo=struct.unpack_from('<I',glb,12)[0]
modelo=json.loads(glb[20:20+largo])
for mat in modelo['materials']:
    if mat['name'] in tintes:
        mat['pbrMetallicRoughness']['baseColorFactor']=tintes[mat['name']]
cabecera=json.dumps(modelo,separators=(',',':')).encode()
cabecera+=b' '*(-len(cabecera)%4)
archivo.write_bytes(glb[:8]+struct.pack('<II',len(glb)+len(cabecera)-largo,len(cabecera))+b'JSON'+cabecera+glb[20+largo:])
# Solo en las fotografías
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath("Calle.glb"))
esc=bpy.context.scene
esc.render.engine='CYCLES'
esc.cycles.device='CPU'
esc.cycles.samples=4
esc.cycles.max_bounces=3
esc.cycles.transparent_max_bounces=16
esc.cycles.use_denoising=True
esc.render.resolution_x=1280
esc.render.resolution_y=720
esc.render.resolution_percentage=100
esc.world=bpy.data.worlds.new('Tarde')
esc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.42,.58,.85,1)
esc.view_settings.view_transform='AgX'
esc.view_settings.look='AgX - Medium High Contrast'
bpy.ops.object.light_add(type='SUN')
sol=bpy.context.object
sol.data.energy=6
sol.data.angle=.079
sol.data.color=(1,.72,.44)
sol.rotation_euler=Vector((-.9,.53,-.57)).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam=esc.camera=bpy.context.object
for i,(desde,hacia,lente) in enumerate([((1.37,13.89,1.66),(-1.32,-4.5,3.46),35),((15,35,25),(.3,0,2.4),27),((-12.27,6.99,1.68),(-10.04,-1,1.93),36)],1):
    cam.location=punto(*desde)
    cam.rotation_euler=(punto(*hacia)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lente
    esc.render.filepath=os.path.abspath(f'Vista-{i}.png')
    bpy.ops.render.render(write_still=True)
# En este equipo PulseAudio puede bloquear el cierre normal de Blender.
# Solo en el proceso por lotes y tras completar las tres escrituras síncronas.
if bpy.app.background and os.environ.get('LOTE_CALLE')=='1':
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)
