"""Anatomía de la agente de muestra: HM08 (CC0) con medidas propias. Metros, ejes de Blender (x izquierda de ella, -y frente, z arriba)."""
import bpy,gzip,os,json,numpy as np
D=os.path.expanduser('~/.config/blender/5.3/extensions/user_default/mpfb/data/')
U=os.path.expanduser('~/.config/blender/5.3/extensions/.user/user_default/mpfb/data/')
def leer():
    v,vt,f,ft,g=[],[],[],[],[];c=''
    for l in open(D+'3dobjs/base.obj'):
        k=l[:2]
        if k=='v ':v.append([float(a) for a in l.split()[1:4]])
        elif k=='vt':vt.append([float(a) for a in l.split()[1:3]])
        elif k=='g ':c=l[2:].strip()
        elif k=='f ':
            p=[a.split('/') for a in l.split()[1:]];f.append([int(a[0])-1 for a in p]);ft.append([int(a[1])-1 for a in p]);g.append(c)
    return np.array(v),np.array(vt),f,ft,np.array(g)
V0,VT,F,FT,G=leer()
def target(n):
    i,d=[],[]
    for l in gzip.open(D+'targets/'+n+'.target.gz','rt'):
        a=l.split()
        if len(a)==4 and a[0]!='#':i.append(int(a[0]));d.append([float(b) for b in a[1:]])
    return np.array(i,int),np.array(d).reshape(-1,3)
def grupo(n):return np.unique(np.concatenate([F[i] for i in np.where(G==n)[0]]))
OJOS={'l':grupo('helper-l-eye'),'r':grupo('helper-r-eye')}
juntas={g[6:]:grupo(g) for g in np.unique(G) if g.startswith('joint-')}
cuerpo=grupo('body')
def paso(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def suma(v,n,w):
    if abs(w)<1e-6:return
    car,_,t=n.partition('/')
    if w<0:
        for a,b in (('incr','decr'),('up','down'),('in','out'),('forward','backward'),('concave','convex')):
            if t.endswith('-'+a):t=t[:-len(a)]+b;break
            if t.endswith('-'+b):t=t[:-len(b)]+a;break
        w=-w
    pares=car in('eyes','cheek','ears') or (car in('arms','legs','buttocks','breast') and os.path.exists(D+f'targets/{car}/l-{t}.target.gz'))
    for m in ((f'{car}/l-{t}',f'{car}/r-{t}') if pares and '@' not in t else (f'{car}/{t.replace("@","-") if "@" in t else t}',)):
        i,d=target(m);v[i]+=d*w
# --- Ficha -------------------------------------------------------------
MUS,PES,CUP,FIR,PROP,ALT=.68,.45,.10,.85,.60,.115   # 0..1 salvo ALT (-1..1)
def mezcla():
    """Reparto entre los extremos de músculo y peso de HM08."""
    m=[('averagemuscle',1-abs(MUS-.5)*2),('maxmuscle' if MUS>=.5 else 'minmuscle',abs(MUS-.5)*2)];p=[('averageweight',1-abs(PES-.5)*2),('minweight' if PES<.5 else 'maxweight',abs(PES-.5)*2)]
    return [(a+'-'+b,x*y) for a,x in m for b,y in p if x*y>1e-6]
CUERPO={'torso/torso-vshape-incr':.10,'stomach/stomach-tone-incr':.45,'hip/hip-scale-horiz-incr':.06,'legs/upperlegs-height-incr':.12,'legs/lowerlegs-height-incr':.14,'neck/neck-scale-horiz-incr':-.18,'neck/neck-scale-depth-incr':-.10,'arms/upperarm-shoulder-muscle-incr':.55,'arms/upperarm-muscle-incr':.78,'arms/lowerarm-muscle-incr':.58,'arms/upperarm-fat-incr':-.25,'arms/upperarm-scale-depth-incr':.12,'arms/upperarm-scale-horiz-incr':.04,'torso/torso-muscle-dorsi-incr':.18,'hands/l-hand-fingers-distance-incr':-.55,'hands/r-hand-fingers-distance-incr':-.55,'legs/lowerleg-muscle-incr':.15,'buttocks/buttocks-volume-incr':.12}
CARA={'head/head-oval':.55,'head/head-scale-horiz-incr':-.24,'head/head-fat-incr':-.30,'forehead/forehead-scale-vert-incr':-.10,'forehead/forehead-temple-incr':.12,
'cheek/cheek-bones-incr':.42,'cheek/cheek-volume-incr':-.22,'cheek/cheek-trans-up':.18,'cheek/cheek-inner-incr':.10,
'chin/chin-width-incr':-.22,'chin/chin-height-incr':-.10,'chin/chin-prominent-incr':.14,'chin/chin-jaw-drop-incr':-.12,'chin/chin-bones-incr':.08,
'nose/nose-scale-horiz-incr':-.26,'nose/nose-scale-vert-incr':-.12,'nose/nose-point-up':.18,'nose/nose-point-width-incr':-.22,'nose/nose-hump-incr':.06,'nose/nose-width1-incr':-.10,'nose/nose-width2-incr':-.16,'nose/nose-scale-depth-incr':-.10,'nose/nose-nostrils-width-incr':-.16,
'eyes/eye-scale-incr':.14,'eyes/eye-corner2-up':.24,'eyes/eye-height2-incr':.16,'eyes/eye-trans-in':-.30,'eyes/eye-bag-incr':-.12,
'eyebrows/eyebrows-trans-up':.08,'eyebrows/eyebrows-angle-up':.10,
'mouth/mouth-scale-horiz-incr':.10,'mouth/mouth-lowerlip-volume-incr':.30,'mouth/mouth-upperlip-volume-incr':.24,'mouth/mouth-cupidsbow-incr':.22,'mouth/mouth-angles-up':.22,'mouth/mouth-dimples-in':.05,
'ears/ear-scale-incr':-.10,'asym/asym-nose-1-l':.10,'asym/asym-mouth-1-r':.16,'asym/asym-cheek-1-l':.10,'asym/asym-eye-1-r':.10,'asym/asym-brown-1-l':.14}
# Gesto de reposo: sonrisa tímida de boca cerrada y cejas algo alzadas, no del todo iguales.
_e='expression/units/caucasian/'
GESTO={_e+'mouth-corner-puller':.34,_e+'mouth-retraction':.06,_e+'eyebrows-left-up':.50,_e+'eyebrows-right-up':.40,_e+'eyebrows-left-inner-up':.18,_e+'eyebrows-right-inner-up':.16,_e+'eye-left-opened-up':.36,_e+'eye-right-opened-up':.34}
def construye(ajuste=None):
    v=V0.copy()
    sexo='male' if ficha and ficha.sexo=='H' else 'female'
    mayor=np.clip((getattr(ficha,'edad_morfologica',ficha.edad)-25)/55,0,1) if ficha else 0
    for edad,parte in [('young',1-mayor),('old',mayor)]:
        if not parte:continue
        clave=sexo+'-'+edad
        suma(v,'macrodetails/caucasian-'+clave,parte)
        for k,w in mezcla():
            h=clave+'-'+k
            lista=[('macrodetails/universal-'+h,1),('macrodetails/proportions/'+h+'-idealproportions',PROP),('macrodetails/height/'+h+('-maxheight' if ALT>0 else '-minheight'),abs(ALT))]
            if sexo=='female':
                lista.extend(('breast/'+h+'-'+n,x) for n,x in [('mincup-averagefirmness',max(0,.5-CUP)*2),('maxcup-averagefirmness',max(0,CUP-.5)*.7),('maxcup-maxfirmness',max(0,CUP-.5)*1.3),('averagecup-maxfirmness',FIR-.5)])
            for n,x in lista:
                if x>0 and os.path.exists(D+'targets/'+n+'.target.gz'):suma(v,n,w*x*parte)
    for n,w in {**CUERPO,**CARA,**GESTO,**(ajuste or {})}.items():
        try:suma(v,n,w)
        except FileNotFoundError as e:print('FALTA',n,e.filename.split('/')[-1])
    v=np.stack([v[:,0],-v[:,2],v[:,1]],1)*.1
    v[:,2]-=v[cuerpo,2].min()
    if ficha:v*=ficha.altura/v[cuerpo,2].max()
    if not ficha:v=sienes(v)
    elif getattr(ficha,'sienes',None):v=sienes(v,*ficha.sienes)
    v=brazos(v)
    if sexo=='female':v=busto(v)
    if ficha and hasattr(ficha,'ajustes'):
        from encaje import ajusta
        ajusta(v,ficha)
        if getattr(ficha,"maduro",0):
            from nispero import proporcion
            proporcion(v,v[OJOS["l"],2].mean(),ficha)
        if getattr(ficha,"madura",0):
            from madurez_mujer import proporcion
            proporcion(v,v[OJOS["l"],2].mean(),ficha.madura)
    return v
MUSCULO=np.zeros(len(V0))
def brazos(v):
    """Definición de brazo entrenado: bíceps, tríceps, inserción del deltoides y supinador, con sus surcos."""
    v=v.copy();es=np.zeros(len(v),bool);es[cuerpo]=True;b=lambda d,s:np.exp(-(d/s)**2)
    for l,g in(('l',1),('r',-1)):
        A,B,C=(v[juntas[l+k]].mean(0) for k in('-shoulder','-elbow','-hand'))
        for P,Q,parte in((A,B,0),(B,C,1)):
            e=Q-P;L=np.linalg.norm(e);e/=L;t=(v-P)@e/L;r=v-P-((v-P)@e)[:,None]*e;R=np.linalg.norm(r,axis=1);m=es&(v[:,0]*g>.02)&(R<.085)&(t>.05)&(t<1.);f=np.array([0,-1.,0]);f-=e*(f@e);f/=np.linalg.norm(f);s=np.cross(e,f);s*=np.sign(s[2]) # s: cara externa
            x=np.degrees(np.arctan2(r@s,r@f));a=np.abs(x);bo=paso(.05,.20,t)*paso(1.,.88,t)
            if parte==0:d=.0050*b(t-.60,.19)*b(x-5,38)+.0048*b(t-.44,.19)*b(180-a,42)+.0030*b(t-.40,.15)*b(x-128,24)-.0040*b(t-.60,.24)*(b(x-74,15)+b(x+72,15))-.0034*b(t-.40,.055)*b(x-70,40)-.0030*b(t-.74,.10)*b(180-a,20)
            else:d=.0042*b(t-.20,.13)*b(x-48,34)+.0030*b(t-.24,.15)*b(x+58,34)-.0030*b(t-.30,.18)*b(x-4,14)-.0022*b(t-.34,.18)*b(x-98,14)
            k=m&(R>1e-4);v[k]+=(r[k]/R[k,None])*(d*bo*1.3)[k,None];MUSCULO[k]=(d*bo)[k]
    return v
# Pecho: forma propia. Las deformaciones de HM08 lo cargan hacia abajo y lo acaban en punta.
BUSTO=dict(x=.084,z=1.258,arriba=.108,abajo=.070,dentro=.074,fuera=.090,vuelo=.030)   # 20 cm de la horquilla al centro, 7 al pliegue, base de 13-15
def busto(v):
    b=BUSTO;z,x=v[:,2]-b['z'],np.abs(v[:,0])-b['x'];r=np.hypot(x/np.where(x<0,b['dentro'],b['fuera']),z/np.where(z>0,b['arriba'],b['abajo']))
    es=np.zeros(len(v),bool);es[cuerpo]=True;zona=es&(v[:,1]<-.045)&(np.abs(v[:,0])<.172)
    # 1) base lisa: el tórax sin relieve, resuelto como una membrana sujeta por el borde
    e=np.unique(np.sort(np.array([(f[i],f[(i+1)%len(f)]) for f in F for i in range(len(f)) if es[f[0]]]),1),axis=0);n=np.maximum(np.bincount(e.ravel(),minlength=len(v)),1)[:,None]
    k=(paso(1.22,1.02,r)*zona)[:,None];a=v.copy()
    for _ in range(260):
        s=np.zeros_like(a);np.add.at(s,e[:,0],a[e[:,1]]);np.add.at(s,e[:,1],a[e[:,0]]);a[:,1:2]+=k*(s/n-a)[:,1:2]*.8
    # 2) cúpula redonda encima
    z,x=a[:,2]-b['z'],np.abs(a[:,0])-b['x'];r=np.hypot(x/np.where(x<0,b['dentro'],b['fuera']),z/np.where(z>0,b['arriba'],b['abajo']));h=b['vuelo']*np.clip(1-r**2.7,0,1)**1.35*zona
    a[:,1]-=h*.985;a[:,0]+=np.sign(a[:,0])*h*.12;return a
# --- Pesos a los 54 huesos de siempre -----------------------------------
def pesos():
    w=np.zeros((len(V0),54))
    for k,val in json.load(open(D+'rigs/standard/weights.default.json'))['weights'].items():
        s=23 if k.endswith('.L') else 0;b=k.split('.')[0]
        dest={'root':0,'pelvis':0,'spine05':0,'spine04':1,'spine03':2,'spine02':3,'spine01':3,'breast':3,'neck01':4,'neck02':4,'neck03':4,'clavicle':10+s,'shoulder01':10+s,'upperarm01':11+s,'upperarm02':11+s,'lowerarm01':12+s,'lowerarm02':12+s,'wrist':13+s,'upperleg01':6+s,'upperleg02':6+s,'lowerleg01':7+s,'lowerleg02':7+s,'foot':8+s}.get(b,5)
        if b.startswith('metacarpal'):dest=13+s
        if b.startswith('finger'):dest=13+s+3*(int(b[6])-1)+int(b[8])
        if b.startswith('toe'):dest=9+s
        if val:i,p=np.array(val).T;w[i.astype(int),dest]+=p
    return w/np.maximum(w.sum(1,keepdims=True),1e-9)
def malla(nombre,v,f,uv=None,mat=None,suave=True):
    m=bpy.data.meshes.new(nombre);m.from_pydata(np.asarray(v).tolist(),[],[list(map(int,a)) for a in f])
    if uv is not None:m.uv_layers.new(name='UV').data.foreach_set('uv',np.asarray(uv,'f').ravel())
    if suave:m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    o=bpy.data.objects.new(nombre,m);bpy.context.scene.collection.objects.link(o)
    if mat:m.materials.append(mat)
    return o
def complemento(ruta,v):
    """Pieza .mhclo (ojos, pestañas) asentada sobre la persona."""
    datos=[];esc=[];filas=open(ruta).read().splitlines();dentro=False
    for l in filas:
        a=l.split()
        if not a:continue
        if a[0] in('x_scale','y_scale','z_scale'):esc.append((int(a[1]),int(a[2]),float(a[3]),'xyz'.index(a[0][0])))
        if a[0]=='verts':dentro=True;continue
        if dentro:
            if len(a) in(1,9) and a[0].isdigit():datos.append([float(x) for x in a] if len(a)==9 else [float(a[0])]*3+[1,0,0,0,0,0])
            else:dentro=False
    q=np.array(datos);w=np.stack([v[:,0],v[:,2],-v[:,1]],1)*10
    s=np.ones(3)
    for i,j,d,e in esc:s[e]=abs(w[i,e]-w[j,e])/d
    p=(w[q[:,:3].astype(int)]*q[:,3:6,None]).sum(1)+q[:,6:]*s
    p=np.stack([p[:,0],-p[:,2],p[:,1]],1)*.1
    if "eyelashes02" in ruta and hasattr(ficha,"caida_parpado"):
        from encaje import pestanas_geo
        pestanas_geo(p,v,ficha)
    vt,f,ft=[],[],[]
    for l in open(ruta.replace('.mhclo','.obj')):
        a=l.split()
        if l[:3]=='vt ':vt.append([float(a[1]),float(a[2])])
        elif l[:2]=='f ':r=[x.split('/') for x in a[1:]];f.append([int(x[0])-1 for x in r]);ft+=[int(x[1])-1 for x in r]
    return p,f,np.array(vt)[ft]

from fichero import ficha
if ficha:
    MUS,PES,CUP,FIR,PROP,ALT=ficha.musculo,ficha.peso,ficha.copa,ficha.firmeza,ficha.proporcion,ficha.talla
    BUSTO=ficha.busto
    CUERPO.update(ficha.torso)
    CARA.update(ficha.cara)
    GESTO.update({_e+k:t for k,t in ficha.gesto.items()})
def sienes(v,k=.26,ade=.006):
    """Estrecha la cara de la cola del ojo hacia fuera y adelanta la oreja: de la ceja a la oreja había demasiado."""
    v=v.copy();es=np.zeros(len(v),bool);es[cuerpo]=True;zc=v[cuerpo,2].max();a=np.abs(v[:,0]);c=es&(v[:,2]>zc-.235);z0=c&(v[:,2]<zc-.08);y0=v[np.nonzero(z0)[0][a[z0].argmax()],1];m=paso(zc-.225,zc-.165,v[:,2])*c
    d=np.maximum(a-.043,0);v[:,0]-=np.sign(v[:,0])*k*d*d/(d+.008)*m;v[:,1]-=ade*m*paso(.052,.066,a)*paso(y0-.070,y0-.030,v[:,1]);return v
