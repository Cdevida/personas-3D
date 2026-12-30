"""GLB de juego: 54 huesos, 16 expresiones y corrección del gesto, animaciones y cuatro niveles (cine, LOD0, LOD1, LOD2).
Uso: blender -b -P exporta.py -- cine|LOD0|LOD1|LOD2 [LOD1…]   (antes: ver8.py, agarra() y texturas.py)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,struct,time;from mats import *;from gesto import *;import melena as ML;import boca;import gorra as GO_,arrugas as AR
from prendas import repara_pliegue,afina_recogido,bajo_polo,bandas,estabiliza_manga,accesorios,calzado,entalla,uñas,interior,canesu,mechon,delantero,remate
from base_juego import comun,malla_base,vivo
from mathutils.kdtree import KDTree
from fichero import SAL,carpeta,ficha
AQ=os.path.dirname(os.path.abspath(__file__));ID=ficha.oficio+'_'+os.path.basename(carpeta);SALE=carpeta+'/modelo';os.makedirs(SALE,exist_ok=True)
G=np.array([[1,0,0],[0,0,1],[0,-1,0.]])            # Blender → glTF
EXPR=['parpadeo','entornar','ojos_abiertos','mira_izq','mira_der','mira_arriba','mira_abajo','abrir','sonrisa','labios_o','labios_anchos','labio_alto','labio_bajo','cejas_altas','cejas_bajas','disgusto'];TODAS=EXPR+['corr_espalda']
_x='expression/units/caucasian/';RECETA={'parpadeo':{'eye-left-closure':1.,'eye-right-closure':1.,'eye-left-opened-up':-.36,'eye-right-opened-up':-.34},'entornar':{'eye-left-slit':.8,'eye-right-slit':.8},'ojos_abiertos':{'eye-left-opened-up':.8,'eye-right-opened-up':.8},
'mira_arriba':{'eye-left-opened-up':.25,'eye-right-opened-up':.25},'mira_abajo':{'eye-left-closure':.30,'eye-right-closure':.30},'abrir':{'mouth-open':1.},'sonrisa':{'mouth-elevation':.52,'mouth-upward-retraction':.28,'mouth-corner-puller':.50,'mouth-depression-retraction':.46,'nose-left-elevation':.22,'nose-right-elevation':.22,'eye-left-slit':.45,'eye-right-slit':.45},'labios_o':{'mouth-protusion':.7,'mouth-pursing':.6,'mouth-open':.22},'labios_anchos':{'mouth-retraction':.9},
'labio_alto':{'mouth-elevation':.8},'labio_bajo':{'mouth-depression':.8},'cejas_altas':{'eyebrows-left-up':.8,'eyebrows-right-up':.8,'eyebrows-left-inner-up':.3,'eyebrows-right-inner-up':.3},'cejas_bajas':{'eyebrows-left-down':1.,'eyebrows-right-down':1.},'disgusto':{'nose-left-elevation':.9,'nose-right-elevation':.9,'mouth-upward-retraction':.35,'eyebrows-left-down':.4,'eyebrows-right-down':.4}}
GRUPO={'polo':('polo','puno','cuello','tapeta','sisa','hombrera','pespunte_puno','pespunte_cuello','pespunte_tapeta','divisa','rotulo_pecho','rotulo_espalda','placa','escudo_manga'),'pantalón cargo':('pantalon','bolsillo','solapa','pespunte_bolsillo','pespunte_solapa','boca_costura','boca_canto','lateral','bragueta','bajo','trabilla'),'cinturón':('cinturon','hebilla','pespunte_cinturon','grilletes','grilletes_solapa','grilletes_canto','guantes','guantes_solapa','guantes_canto','broche','radio','radio_antena','micro','cable','funda_paso','porra_paso'),'piel':('piel','brazos','boca'),'pestañas':('pestanas',),'ojos':('ojos',),'gorra':('gorra','pespunte_gorra','gorra_boton','gorra_ojal','gorra_badana','gorra_tira','gorra_hebilla','gorra_visera','pespunte_visera','gorra_escudo','gorra_rotulo'),'dientes':('dientes','esmalte','lengua','paladar')}
MIL=getattr(ficha,'militar',False)
UIP=ficha.oficio=='UIP'
GEO=ficha.oficio=='GEO'
if MIL:
    if GEO:import geo as CAM
    elif UIP:import uip as CAM
    else:import campamento as CAM
    CAM.materiales(TAB)
def nombre(z):
    if MIL and z['n'] in ('guantes','casco','gafas','puno'):return z['n']
    if MIL and z['n']=='polo':return 'camisola' 
    n=z['n']
    if n=='refuerzo':return 'pantalón cargo'
    if n=='union':return 'polo'
    if n.startswith('pelo') or n in('cejas','goma','barba'):return 'pelo'
    if n.startswith('bota_'):return {'bota_suela':'suela','bota_cordón':'cordones'}.get(n,'botas de servicio')
    if n=='boca' and z['mat']=='hilo2':return 'pantalón cargo'
    if n=='boton':return 'polo' if z['v'][:,2].mean()>1.1 else 'pantalón cargo'
    return next((g for g,l in GRUPO.items() if n in l),n)
def arbol(v):t=KDTree(len(v));[t.insert(a,i) for i,a in enumerate(np.asarray(v).tolist())];t.balance();return t
def reparte(vn,v0,datos,k=3):
    """Lleva datos por vértice de la malla original a otra: media de los tres más cercanos."""
    t=arbol(v0);I=np.zeros((len(vn),k),int);D=np.zeros((len(vn),k))
    for i,a in enumerate(vn.tolist()):
        h=t.find_n(a,k)
        for j in range(k):I[i,j]=h[min(j,len(h)-1)][1];D[i,j]=1/(h[min(j,len(h)-1)][2]+1e-6)**2
    D/=D.sum(1,keepdims=True);return [None if d is None else (d[I]*D.reshape(D.shape+(1,)*(d.ndim-1))).sum(1) for d in datos]
def objeto(v,f,uv):
    m=bpy.data.meshes.new('x');m.from_pydata(np.asarray(v).tolist(),[],[list(map(int,a)) for a in f])
    if uv is not None and len(m.loops)==len(uv):m.uv_layers.new(name='UV').data.foreach_set('uv',np.asarray(uv,'f').ravel())
    m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));o=bpy.data.objects.new('x',m);bpy.context.scene.collection.objects.link(o);return o
def lee(o):
    m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);f=[tuple(p.vertices) for p in m.polygons];uv=None
    if m.uv_layers:uv=np.empty(len(m.loops)*2,'f');m.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2).astype(float)
    return v.reshape(-1,3).astype(float),f,uv
def simplifica(z,tri):
    n=sum(len(a)-2 for a in z['f'])
    if n<=tri*1.05:return z
    def diezma(o):d=o.modifiers.new('d','DECIMATE');d.ratio=tri/n;d.use_collapse_triangulate=True
    return con_datos(z,diezma)
def con_datos(z,op):
    """Cambia la malla llevando pesos, expresiones y normales por ella misma: por cercanía se mezclarían labios y dientes de arriba y de abajo."""
    o=objeto(z['v'],z['f'],z['uv']);N=len(z['v']);b=np.nonzero(z['w'].sum(0))[0];X=[z['w'][:,b]]
    if z.get('D') is not None:X.append(z['D'].reshape(N,-1)*100)
    if z.get('NV') is not None:X.append(z['NV'])
    if z.get('col') is not None:X.append(z['col'])
    X=np.concatenate(X,1);X=np.c_[X,np.zeros((N,-X.shape[1]%3))];K=X.shape[1]//3
    for k in range(K):o.data.attributes.new(f'd{k}','FLOAT_VECTOR','POINT').data.foreach_set('vector',X[:,3*k:3*k+3].astype('f').ravel())
    op(o);v,f,uv=lee(o);m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();Y=np.empty((K,len(v)*3),'f')
    for k in range(K):m.attributes[f'd{k}'].data.foreach_get('vector',Y[k])
    Y=Y.reshape(K,len(v),3).transpose(1,0,2).reshape(len(v),-1).astype(float);bpy.data.objects.remove(o);w=np.zeros((len(v),54));w[:,b]=np.clip(Y[:,:len(b)],0,1);w/=w.sum(1,keepdims=True);c=len(b);D=NV=col=None
    if z.get('D') is not None:D=Y[:,c:c+51].reshape(-1,17,3)/100;c+=51
    if z.get('NV') is not None:NV=Y[:,c:c+3];c+=3
    if z.get('col') is not None:col=Y[:,c:c+3]
    return dict(z,v=v,f=f,uv=uv,w=w,D=D,NV=NV,col=col,nor=None)
def piel_junta(P):
    """Sombreado de la piel entera: cabeza y cuello comparten borde, y por separado se vería el corte."""
    q=[z for z in P if z['n']=='piel' or z['n']=='boca' and z['mat']=='cuerpo'];V=np.concatenate([z['v'] for z in q]);_,i,j=np.unique(np.round(V/2e-6).astype(np.int64),axis=0,return_index=True,return_inverse=True);j=j.ravel();F=[];k=0
    for z in q:F+=[tuple(int(j[a+k]) for a in f) for f in z['f']];k+=len(z['v'])
    N=normales_suaves(dict(n='piel',mat='cabeza',v=V[i],f=F))[j];k=0
    for z in q:z['NV']=N[k:k+len(z['v'])];k+=len(z['v'])
    return P
def arruga(z):
    """Solo en las versiones de cerca: afina la malla de la cara y añade las arrugas."""
    L=AR.curvas(Sup(z['v'],z['f']),DESFASE);n=sum(len(a)-2 for a in z['f']);z=AR.afina(z if z.get('NV') is not None else dict(z,NV=normales_suaves(z)),L);z=AR.surcos(z,[(a,b*(.22*(1-getattr(ficha,'suavidad_rostro',0)) if (SUAP or MIL) and ficha.sexo=='M' else .54 if ficha.sexo=='M' else .42 if MIL else 1.),c,d) for a,b,c,d in L],TODAS);print('cara',n,'→',sum(len(a)-2 for a in z['f']),'triángulos');return z
def destapa(P):
    """Quita la piel que siempre queda bajo la ropa, dejando 5 cm de margen desde lo que se ve."""
    from mathutils.bvhtree import BVHTree
    B=[BVHTree.FromPolygons(z['v'].tolist(),[tuple(map(int,a)) for a in z['f']]) for z in P if z['n'] in('polo','pantalon','puno','cuello')]
    for z in P:
        if not(z['n']=='brazos' or z['n']=='boca' and z['mat']=='cuerpo'):continue
        n=normales_suaves(z);tap=np.array([any(b.ray_cast(a,c,.06)[0] is not None for b in B) for a,c in zip(z['v'].tolist(),n.tolist())]);t=arbol(z['v'][~tap]);d=np.array([t.find(a)[2] for a in z['v'].tolist()]);z['v']=z['v']-n*(.003*paso(.010,.030,d))[:,None]
        ok=np.array([(d[list(a)]<(.05 if z['n']=='brazos' else .03)).any() for a in z['f']]);c=np.concatenate([[len(a)]*len(a) for a in z['f']]);q=np.repeat(ok,[len(a) for a in z['f']]);z['uv']=np.asarray(z['uv'])[q] if z['uv'] is not None else None;f=[a for a,k in zip(z['f'],ok) if k]
        us=np.unique(np.concatenate([np.array(a) for a in f]));nu=-np.ones(len(z['v']),int);nu[us]=np.arange(len(us));z['f']=[tuple(int(nu[k]) for k in a) for a in f];print(z['n'],'caras',len(ok),'→',len(f))
        for k in('v','w','D','NV'):
            if z.get(k) is not None:z[k]=z[k][us]
        if z.get('nor') is not None:z['nor']=np.asarray(z['nor'])[q]
        z.pop('idx',None)
def subdivide1(z):
    """Un nivel de subdivisión para posición, UV, pesos y expresiones a la vez."""
    def pasa(c,uv=None):o=objeto(c,z['f'],uv);d=o.modifiers.new('s','SUBSURF');d.levels=1;d.render_levels=1;r=lee(o);bpy.data.objects.remove(o);return r
    v,f,uv=pasa(z['v'],z['uv']);b=np.nonzero(z['w'].sum(0))[0];w=np.zeros((len(v),54))
    for i in range(0,len(b),3):c=np.zeros((len(z['v']),3));q=b[i:i+3];c[:,:len(q)]=z['w'][:,q];w[:,q]=np.clip(pasa(c)[0][:,:len(q)],0,1)
    if z.get('D') is None:return dict(z,v=v,f=f,uv=uv,w=w,NV=None)
    D=np.stack([pasa(z['v']+z['D'][:,k]*50)[0] if np.abs(z['D'][:,k]).max()>1e-7 else v for k in range(len(TODAS))],1);return dict(z,v=v,f=f,uv=uv,w=w,D=(D-v[:,None])/50,NV=None)
def sin_surcos(E,d):
    """Reparte el movimiento alrededor de la boca, sin tocar los labios, para que no se abran surcos duros."""
    x=E['x'];r=np.hypot(np.maximum(np.abs(x[:,0])-.022,0),x[:,2]-E['oz']+.067);m=(paso(.007,.016,r)*paso(.062,.048,r)*(x[:,1]<-.055))[:,None];e=vecinos(FC,len(x));n=np.maximum(np.bincount(e.ravel(),minlength=len(x)),1)[:,None]
    for _ in range(14):s=np.zeros_like(d);np.add.at(s,e[:,0],d[e[:,1]]);np.add.at(s,e[:,1],d[e[:,0]]);d=d+m*.6*(s/n-d)
    return d
def expresiones(E):
    """Posición en reposo de toda la malla HM08 con cada expresión."""
    R={}
    for k in EXPR:
        d=np.zeros_like(E['v'])
        for n,w in RECETA.get(k,{}).items():i,a=target(_x+n);d[i]+=np.stack([a[:,0],-a[:,2],a[:,1]],1)*.1*w
        if any(n.startswith('mouth') or n.startswith('nose') for n in RECETA.get(k,{})):d=sin_surcos(E,d)
        if k=='sonrisa':     # la mejilla sube y se redondea
            x=E['x'];b=np.exp(-((np.abs(x[:,0])-.036)/.013)**2-((x[:,2]-E['oz']+.037)/.013)**2)*(x[:,1]<-.07);d=d+b[:,None]*[0,-.0036,.0032]
        x=deforma(E['v']+d,W,E['p'],E['Q'],E['q']-[0,0,E['alza0']]);R[k]=x+[0,0,E['alza0']]
    return R
def prepara(P,E,A):
    """Expresiones y corrección del gesto por pieza."""
    from piel import complemento as _c
    E['oz']=E['x'][OJOS['l'],2].mean();q0=posar(E['p'],E['Q']);E['alza0']=(E['q']-q0)[0,2];X=expresiones(E);x0=E['x'];x1=deforma(E['v'],W,E['p'],E['Q'],q0)+[0,0,E['alza0']];print('reposo reproducido',np.abs(x1-x0)[cuerpo].max().round(6));RU={'ojos':'eyes/high-poly/high-poly','pestanas':'eyelashes/eyelashes02/eyelashes02','dientes':'teeth/teeth_base/teeth_base','lengua':'tongue/tongue01/tongue01'}
    Q,q=manos_atras(E,1.,A);R=np.einsum('nij,nkj->nik',Q,E['Q']);T=q-np.einsum('nij,nj->ni',R,E['q']);meta=fija(P,E,Q,q);ca=[i for i in cuerpo if W[i,4:6].sum()>.8];t=arbol(x0[ca]);ca=np.array(ca)
    for z,m in zip(P,meta):
        n=len(z['v']);D=np.zeros((n,len(TODAS),3));z['D']=None
        if z['n'] in('piel','boca') and 'idx' in z:
            for k,e in enumerate(EXPR):D[:,k]=X[e][z['idx']]-x0[z['idx']]
            z['D']=D
        elif z['n'] in RU:
            b=complemento(U+RU[z['n']]+'.mhclo',x0)[0]
            for k,e in enumerate(EXPR):
                if e in RECETA and z['n']!='ojos':D[:,k]=complemento(U+RU[z['n']]+'.mhclo',X[e])[0]-b
                if z['n']=='ojos' and e.startswith('mira'):
                    for l in(1,-1):
                        s=z['v'][:,0]*l>0;c=z['v'][s].mean(0)+[0,.001,0];a={'mira_izq':rot([0,0,1],24),'mira_der':rot([0,0,1],-24),'mira_arriba':rot([1,0,0],-18),'mira_abajo':rot([1,0,0],20)}[e];D[s,k]=(z['v'][s]-c)@a.T+c-z['v'][s]
            # La arcada y el avance de la lengua se ajustan después del encaje.
            z['D']=D
        elif z['n'] in ('cejas','barba'):
            I=np.array([[h[1] for h in t.find_n(a,3)] for a in z['v'].tolist()])
            for k,e in enumerate(EXPR):D[:,k]=(X[e]-x0)[ca[I]].mean(1)
            z['D']=D
        elif z.get('hueso') is None and not z['n'].startswith(('pelo','bota','goma')):
            M=np.einsum('vn,nij->vij',z['w'],R);l=np.einsum('vij,vj->vi',M,z['v'])+z['w']@T;d=m-l
            if np.abs(d).max()>4e-4:MT=np.swapaxes(M,1,2);D[:,16]=np.einsum('vij,vj->vi',MT,np.linalg.solve(M@MT+4e-3*np.eye(3),d[...,None])[...,0]);z['D']=D
        z['NV']=normales_suaves(z)
    return P
def normales_suaves(z):
    if z['n'] in('hebilla','micro','radio','grilletes','guantes','trabilla','chaleco','rodilleras','cargo','parche') or z['mat'] in('pistola0','pistola3','funda0','metal','plastico2'):return None
    v,n=z['v'],np.zeros_like(z['v'])
    for a in z['f']:
        q=v[list(a)];c=np.cross(q[1]-q[0],q[2]-q[0])+(np.cross(q[2]-q[0],q[3]-q[0]) if len(a)>3 else 0);n[list(a)]+=c
    return u(n)
PRESU=dict(LOD0=dict(porra=590,polo=5900,pantalon=4700,bota_cuero=4500,bota_suela=900,bota_cordón=1150,bota_ojal=500,brazos=4300,piel=7028,boca=1700,ojos=1000,dientes=800,esmalte=3050,lengua=250,cejas=2600,funda=2000,pistola=2300,cable=900,puno=700,cuello=900,cinturon=900,bolsillo=700,bajo=500,goma=300,costuras=700),
LOD1=dict(porra=234,polo=4200,pantalon=3400,bota_cuero=2600,bota_suela=400,bota_cordón=540,bota_ojal=150,brazos=3000,piel=4200,boca=500,ojos=500,dientes=200,esmalte=1000,lengua=0,cejas=900,funda=900,pistola=900,cable=300,puno=320,cuello=420,cinturon=420,bolsillo=300,bajo=240,goma=120,costuras=0),
LOD2=dict(porra=72,polo=1700,pantalon=1500,bota_cuero=900,bota_suela=160,bota_cordón=0,bota_ojal=0,brazos=1300,piel=1700,boca=260,ojos=220,dientes=98,esmalte=248,lengua=0,cejas=300,funda=350,pistola=350,cable=0,puno=120,cuello=200,cinturon=180,bolsillo=120,bajo=100,goma=48,costuras=0))
COSTURAS=('pespunte_gorra','pespunte_visera','sisa','lateral','pespunte_puno','pespunte_cuello','pespunte_tapeta','pespunte_cinturon','pespunte_bolsillo','pespunte_solapa')
def embebe(z,E):
    """Dentro de la manga el brazo se estrecha más: con menos triángulos no debe asomar."""
    v=z['v'].copy()
    for s in(0,23):
        a,b=E['q'][11+s],E['q'][12+s];e=u(b-a);k=v[:,0]*(1 if s else -1)>0;r=v[k]-a;ax=(r@e)[:,None]*e;f=paso(E['manga']-.022,E['manga']+.004,v[k,2])*.35;v[k]=a+ax+(r-ax)*(1-f)[:,None]
    return dict(z,v=v)
def nivela(P,E,niv,A):
    global DESFASE
    DESFASE=E['oz']-1.629
    GO_.PIEL=next(z['v'] for z in P if z['n']=='piel')
    GO_.O[:]=[0,ficha.craneo,E['oz']+.034]
    V=GO_.al(GO_.PIEL);V=V[V[:,2]>-.001]
    GO_.A=max(abs(V[:,0]))+.010
    GO_.CY=(V[:,1].min()+V[:,1].max())/2
    GO_.B=np.ptp(V[:,1])/2+.008
    GO_.H=V[:,2].max()+.014
    vestido=niv!='cuerpo'
    G=GO_.gorra() if vestido and not SUAP and not MIL else []
    for z in G:
        z['v']=GO_.redondea(z['v'])
        if z['mat']=='sarga':z['mat']='pino'
    P=[dict(z) for z in P]
    if niv=='cuerpo':
        P=interior(P,E)+[z for z in P if z['n']=='gafas'];niv='LOD0'
        Q,q=manos_atras(E,1.,A)
        R=Q@E['Q'].transpose(0,2,1)
        for z in P:
            if z['n'] not in ('tirantes','brazos'):continue
            w,v=z['w'],z['v']
            d=deforma(v,w,E['q'],R,q,.65)-deforma(v,w,E['q'],R,q,0.)
            M=np.einsum('vn,nij->vij',w,R)
            k=paso(E['q'][11,2]-.26,E['q'][11,2]-.09,v[:,2])
            z['D']=np.zeros((len(v),17,3))
            z['D'][:,16]=np.linalg.solve(M+.002*np.eye(3),d[...,None])[...,0]*k[:,None]

    if MIL:
        import confeccion
        if not GEO and not getattr(ficha,'fila_uip',False):confeccion.nacimiento(P)
        if vestido:
            if UIP or GEO:CAM.ajusta_prendas(P,E,niv)
            else:
                CAM.ajuste(P,E)
                confeccion.remata(P,E,niv)
    if vestido and SUAP:repara_pliegue(next(z for z in P if z['n']=='polo'),E['q'])
    if vestido and not MIL:delantero(P,E['q']);remate(P,E);entalla(P,E)
    for z in P:
        if G and z['n'].startswith('pelo') and z['n']!='pelo_moño' and not (z['n']=='pelo_hebras' and z['v'][:,2].mean()<E['oz']-.026):z['v']=GO_.redondea(GO_.aplasta(z['v']))
    if vestido and SUAP:bajo_polo(P,E)
    if ficha.peinado=="coleta":afina_recogido(P,E["oz"])
    if SUAP:
        for z in P:
            if hasattr(ficha,'escala_cuello') and z['n'] in ('piel','boca','brazos'):
                v=z['v'].copy()
                x,y,h=(v-[0,0,E['oz']]).T
                k=paso(-.098,-.133,h)*paso(-.214,-.158,h)*paso(.098,.063,abs(x))*paso(-.12,-.085,y)
                v[:,0]*=1+(ficha.escala_cuello-1)*k
                z['v']=v
            if z['n']=='cejas' and hasattr(ficha,'ancho_ceja'):
                par=z['v'].copy().reshape(-1,3,3)
                eje=par.mean(1,keepdims=True)
                par=eje+(par-eje)*ficha.ancho_ceja/.00027
                par[:,:,1]-=.00015
                z['v']=par.reshape(-1,3)
    if vestido:calzado(P,E)
    if G:accesorios(P,E)
    if ficha.peinado=='recogido':
        for z in P:
            if z['n']=='pelo_base':
                z['mat']='mechon_f'
                pares=z['v'].copy().reshape(-1,14,2,3)
                eje=pares.mean(2,keepdims=True)
                t=np.linspace(0,1,14)
                factor=.12+.88*paso(0,.22,t)*paso(1.,.79,t)
                z['v']=(eje+(pares-eje)*factor[None,:,None,None]).reshape(-1,3)
            if z['n'] in ('pelo_base','pelo_capa','pelo_finos','pelo_sueltos','pelo_nacimiento','pelo_raya'):
                v=z['v'].copy()
                k=paso(-.036,.003,v[:,1])*paso(E['oz']-.012,E['oz']-.054,v[:,2])
                v[:,0]*=1-.18*k
                v[:,1]-=k*.007
                v[:,2]+=k*.006
                z['v']=v
            if z['n']=='pelo_moño' or (z['n']=='pelo_hebras' and z['v'][:,2].mean()<E['oz']-.026):
                v=z['v'].copy()
                v[:,1]-=.006*paso(.0,.032,v[:,1])
                z['v']=v
    if MIL and vestido:P=[z for z in P if z['n']!='uña']
    boca.ajusta(P,E['x'],niv)
    if niv=='cine':
        P=piel_junta([dict(subdivide1(z)) if z.get('sub') else z for z in P])
        return [arruga(z) if z['n']=='piel' else z for z in P]+G
    piel_junta(P)
    P+=G
    B=PRESU[niv];O=[];tot={}
    for z in P:tot[z['n']]=tot.get(z['n'],0)+sum(len(a)-2 for a in z['f'])
    if MIL:
        B=dict(B)
        for k,lim in dict(casco=(1750,840,380),chaleco=(6080,2850,1030),guantes=(3800,1720,700),gafas=(1750,790,360),rodilleras=(1360,680,320),radio=(540,270,130),polo=(8400,4250,1470),pantalon=(7200,3850,1370),brazos=(3600,1500,650),parche=(420,220,110)).items():
            B[k]=lim[int(niv[-1])]
    co=sum(tot.get(k,0) for k in COSTURAS)
    for z in P:
        if vestido and not MIL and z['n']=='brazos':z=embebe(z,E)
        n=z['n'];t=sum(len(a)-2 for a in z['f'])
        if n in ('esmalte','dientes','paladar'):O.append(z);continue
        if MIL and niv=='LOD1' and n=='chaleco' and z['mat']=='costura' and t>24:continue
        if MIL and niv=='LOD2' and (z['mat']=='costura' or (n=='chaleco' and t<48 and z['mat']=='borde')):continue
        if MIL and n=='casco' and niv=='LOD2' and z['mat'] in ('borde','boscoso','oliva'):
            if z['mat']!='oliva':O.append(confeccion.casco_lejano(z))
            continue
        if MIL and n=='bota_refuerzo':O.append(simplifica(z,max(24,int(t*(.61 if niv=='LOD0' else .30)))));continue
        if MIL and z['mat']=='oro':O.append(z);continue
        if MIL and n in B and n in ('chaleco','guantes','gafas','casco','rodilleras','parche','radio'):
            O.append(simplifica(z,max(10,int(B[n]*t/tot[n]))));continue
        if n=='pelo_cabo' and getattr(ficha,'corte_ab',None):
            O.append(simplifica(z,dict(LOD0=1000,LOD1=450,LOD2=122)[niv]))
            continue
        if n=='pelo_goma':
            O.append(simplifica(z,dict(LOD0=356,LOD1=160,LOD2=64)[niv]))
            continue
        if (UIP or GEO) and n=='barba' and niv=='LOD0':O.append(z);continue
        if UIP and n=='cejas' and getattr(ficha,'fila_uip',False):
            from geo import cejas
            O.append(cejas(z,niv))
            continue
        if UIP and n=='cejas' and not ficha.barba:
            O.append(CAM.cejas(z,niv))
            continue
        if n.startswith('pelo') or n=='barba':O.append(mechon(z,niv));continue
        if GEO and n=='cejas':O.append(CAM.cejas(z,niv));continue
        if n=='cejas':
            O.append(simplifica(z,B[n]));continue
        if not vestido and n=='brazos':O.append(z);continue
        if n=='uña' and niv!='LOD0':continue
        if n in COSTURAS or(n=='boca' and z['mat']=='hilo2'):      # puntadas: solo la cara que se ve, una de cada tantas
            if not B['costuras'] or n in('pespunte_gorra','pespunte_visera'):continue
            k=max(1,int(np.ceil(co/4/B['costuras'])));q=len(z['v'])//12;c=np.arange(len(z['v'])).reshape(-1,12)[::k] if len(z['v'])%12==0 else None
            if c is None:continue
            f=[];v=[];w=[]
            for i,a in enumerate(c):m=z['v'][a[4:8]].mean(0);e=z['v'][a[8:]].mean(0)-z['v'][a[:4]].mean(0);h=m-(z['v'][a[8:]].mean(0)+z['v'][a[:4]].mean(0))/2;l=u(np.cross(e,h))*.0005;p0,p1=z['v'][a[:4]].mean(0),z['v'][a[8:]].mean(0);e=(p1-p0)*min(1.2,(k-1)*.45);v+=[p0-l+h,p1+e-l+h,p1+e+l+h,p0+l+h];w+=[z['w'][a[0]]]*4;f+=[(4*i,4*i+1,4*i+2,4*i+3)]
            z=dict(z,v=np.array(v),f=f,w=np.array(w),uv=np.zeros((4*len(f),2)),D=reparte(np.array(v),z['v'],[z['D']],1)[0] if z['D'] is not None else None,NV=None,nor=None);O.append(z);continue
        if n=='divisa':O.append(dict(z,v=z['v']+normales_suaves(z)*.0009));continue
        if n in B:
            if B[n]==0:continue
            z=simplifica(z,max(4,int(B[n]*t/tot[n])))
        elif niv=='LOD1':z=simplifica(z,max(12,t//(7 if n in ('gorra','gorra_visera') else 4)))
        elif niv=='LOD2':
            if t<60 and n!='divisa' or n in('boton','broche','boca_canto','bragueta','trabilla','micro','radio_antena','porra_paso','funda_paso') or n.endswith('canto'):continue
            z=simplifica(z,max(12,t//10))
        else:z=simplifica(z,max(24,int(t*(.135 if n in('gorra','gorra_visera') else .43))))
        O.append(z)
    if niv=='LOD0':O=[arruga(z) if z['n']=='piel' else z for z in O]
    return O
class Glb:
    def __init__(s):s.b=bytearray();s.j=dict(asset=dict(version='2.0',generator='pn25/exporta.py'),accessors=[],bufferViews=[],buffers=[],images=[],textures=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)],materials=[],meshes=[],nodes=[],skins=[],animations=[]);s.tx={};s.mt={};s.ce={}
    def vista(s,d,t=None):
        while len(s.b)%4:s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=len(d))
        if t:v['target']=t
        s.b+=d;s.j['bufferViews'].append(v);return len(s.j['bufferViews'])-1
    def dato(s,a,tipo,t=None,lim=False):
        a=np.ascontiguousarray(a);c={'f':5126,'H':5123,'I':5125,'B':5121}[a.dtype.char];o=dict(bufferView=s.vista(a.tobytes(),t),componentType=c,count=len(a),type=tipo)
        if lim:o['min']=np.atleast_1d(a.min(0)).tolist();o['max']=np.atleast_1d(a.max(0)).tolist()
        s.j['accessors'].append(o);return len(s.j['accessors'])-1
    def textura(s,n,tam):
        if n in s.tx:return s.tx[n]
        f=next(p for p in(f'{SAL}tex_{tam}/{n}.jpg',f'{SAL}tex_{tam}/{n}.png') if os.path.exists(p));s.j['images'].append(dict(name=n,mimeType='image/jpeg' if f.endswith('jpg') else 'image/png',bufferView=s.vista(open(f,'rb').read())));s.j['textures'].append(dict(sampler=0,source=len(s.j['images'])-1));s.tx[n]=len(s.j['textures'])-1;return s.tx[n]
    def material(s,k,tam):
        if k=='esmalte':k='esmalte_dental'
        if k in s.mt:return s.mt[k]
        c,r,me,tc,tn,fu=TAB.get(k,TAB['plastico']);m=dict(name=k,doubleSided=k not in('polo',),pbrMetallicRoughness=dict(baseColorFactor=[*map(float,c),1.],metallicFactor=float(me),roughnessFactor=float(r)));nm=lambda t:os.path.basename(t).replace('.png','')
        if getattr(ficha,'barba_veterano',False) and k=='barba_uip':
            m['pbrMetallicRoughness']['baseColorFactor']=[.073,.028,.018,1.]
        if k=='dientes':
            tc=None
            m['pbrMetallicRoughness']['roughnessFactor']=.84
        if tc:m['pbrMetallicRoughness']['baseColorTexture']=dict(index=s.textura(nm(tc),tam))
        if tn:m['normalTexture']=dict(index=s.textura(nm(tn),tam),scale=float(fu))
        if k in ('esmalte_dental','dientes'):boca.acabado(m)
        if k=='mechon':m['alphaMode']='MASK';m['alphaCutoff']=.23
        elif k in ALFA:m['alphaMode']='BLEND'
        if (SUAP or MIL) and k in ('mechon','brillo','ceja','cana'):
            if k=="mechon":m["pbrMetallicRoughness"]["baseColorFactor"]=[*getattr(ficha,'matiz_pelo',(.68,.78,.85)),1.]
            if k=='brillo' and hasattr(ficha,'matiz_pelo'):
                m['pbrMetallicRoughness']['baseColorFactor']=[*map(float,np.array(c)*ficha.matiz_pelo),1.]
            m.pop('normalTexture',None)
            m['pbrMetallicRoughness']['roughnessFactor']=.76
            m['extensions']=dict(KHR_materials_specular=dict(specularFactor=.18))
            s.j['extensionsUsed']=['KHR_materials_specular']
        elif k in ('mechon','mechon_f') and ficha.peinado=='recogido':
            # Con el brillo rasante de Estudio, una tangente invertida en la nuca producía puntos blancos.
            m.pop('normalTexture',None)
            m['pbrMetallicRoughness']['roughnessFactor']=.73
        elif k in('mechon','mechon_f','pelo'):m['extensions']=dict(KHR_materials_anisotropy=dict(anisotropyStrength=.31));s.j['extensionsUsed']=['KHR_materials_anisotropy']
        if MIL and k=='lente':
            m['alphaMode']='BLEND'
            m['pbrMetallicRoughness']['baseColorFactor'][3]=.045
            m['extensions']=dict(KHR_materials_specular=dict(specularFactor=0.))
        s.j['materials'].append(m);s.mt[k]=len(s.j['materials'])-1;return s.mt[k]
    def guarda(s,f):
        while len(s.b)%4:s.b.append(0)
        s.j['buffers']=[dict(byteLength=len(s.b))]
        for k in list(s.j):
            if s.j[k]==[]:del s.j[k]
        t=json.dumps(s.j,ensure_ascii=False,separators=(',',':')).encode();t+=b' '*(-len(t)%4);open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(t)+len(s.b))+struct.pack('<II',len(t),0x4E4F534A)+t+struct.pack('<II',len(s.b),0x004E4942)+bytes(s.b));return 28+len(t)+len(s.b)
def esquinas(z):
    """Triángulos con normal por esquina; devuelve vértices únicos."""
    if z.get('nor') is not None:no=np.asarray(z['nor'])
    elif z.get('NV') is not None:no=u(z['NV'])[np.concatenate([np.array(a) for a in z['f']])]
    else:
        o=objeto(z['v'],z['f'],None)
        if z['n'] in('hebilla','micro','radio','grilletes','guantes','trabilla','chaleco','rodilleras','cargo','parche') or z['mat'] in('pistola0','pistola3','funda0','metal','plastico2'):o.data.set_sharp_from_angle(angle=.7)
        no=np.empty(len(o.data.loops)*3,'f');o.data.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3);bpy.data.objects.remove(o)
    T=[];k=0
    for a in z['f']:
        for i in range(1,len(a)-1):T.append((k,k+i,k+i+1))
        k+=len(a)
    vi=np.concatenate([np.array(a) for a in z['f']]);uv=np.asarray(z['uv']) if z['uv'] is not None else np.zeros((k,2));q=np.c_[vi,np.round(no,3),np.round(uv,5)];_,i,j=np.unique(q,axis=0,return_index=True,return_inverse=True);T=j.ravel()[np.array(T)];a=vi[i];ok=(a[T[:,0]]!=a[T[:,1]])&(a[T[:,1]]!=a[T[:,2]])&(a[T[:,2]]!=a[T[:,0]]);no=no[i].copy();no[np.linalg.norm(no,axis=1)<1e-6]=[0,0,1];return a,u(no),uv[i],T[ok]
def cuat(R):q=quat(R);return np.c_[q[:,1:],q[:,0]]
def anima(E,A):
    """Giros locales por fotograma, a 30 por segundo."""
    B=np.einsum('ij,njk->nik',np.eye(3),enlace(E['p']));pa=padre
    def loc(Q):R=np.einsum('nij,njk->nik',Q,B);L=np.array([R[i] if pa[i]<0 else R[pa[i]].T@R[i] for i in range(54)]);L[0]=G@R[0];return cuat(L)
    def alienta(Q,s):
        Q=Q.copy()
        for i,a in((2,-.35),(3,-.75),(4,.35)):Q[i]=rot([1,0,0],a*s)@Q[i]
        for i,g in((10,-1),(33,1)):Q[i]=rot([0,1,0],-g*.7*s)@rot([1,0,0],-.5*s)@Q[i]
        return Q
    def par(t,t0):return float(np.interp(t-t0,[0,.07,.11,.24],[0,1,1,0]))
    o={}
    n=121;t=np.arange(n)/30;s=(1-np.cos(t/4*2*np.pi))/2;w=np.zeros((n,17));w[:,0]=[max(par(a,1.1),par(a,3.0)) for a in t];o['reposo']=(t,[loc(alienta(E['Q'],b)) for b in s],w)
    n=55;t=np.arange(n)/30;w=np.zeros((n,17));w[:,16]=[suav(np.clip((a/t[-1]-.10)/.80,0,1)) for a in t];w[:,0]=[par(a,.35) for a in t];o['manos_a_la_espalda']=(t,[loc(manos_atras(E,a/t[-1],A)[0]) for a in t],w)
    F=manos_atras(E,1.,A)[0];n=121;t=np.arange(n)/30;w=np.zeros((n,17));w[:,16]=1;w[:,0]=[max(par(a,.9),par(a,2.7)) for a in t];o['firme_espalda']=(t,[loc(alienta(F,b*.8)) for b in s],w)
    # Sonrisa y risa con los tiempos medidos en gente: la comisura tarda medio segundo, los ojos van detrás y la risa late a unos 5 golpes por segundo.
    S,A_,N_,CA=(TODAS.index(k) for k in('sonrisa','abrir','entornar','cejas_altas'));sube=lambda t,a,b,c,d:suav((t-a)/(b-a))*(1-suav((t-c)/(d-c)))
    def mueve(Q,tor,cab,lad,hom):
        """Tronco y cabeza hacia delante (+) o atrás (-), cabeza ladeada y hombros que suben, en grados."""
        Q=Q.copy()
        for i,k in((1,.3),(2,.6),(3,1.)):Q[i]=rot([1,0,0],tor*k)@Q[i]
        for i,k in((4,.45),(5,1.)):Q[i]=rot([0,1,0],lad*k)@rot([1,0,0],tor*.5+cab*k)@Q[i]
        for i,g in((10,-1),(33,1)):Q[i]=rot([0,1,0],-g*hom)@rot([1,0,0],tor)@Q[i]
        return Q
    n=97;t=np.arange(n)/30;w=np.zeros((n,17));w[:,S]=.60*sube(t,.10,.65,2.0,2.9);w[:,N_]=.22*sube(t,.35,.85,1.9,2.6);w[:,CA]=.40*sube(t,.05,.45,1.2,2.2);w[:,0]=[par(a,2.55) for a in t];c=sube(t,.15,.9,1.9,3.1);o['sonreir']=(t,[loc(mueve(E['Q'],-.8*k,3.0*k,1.4*k,.9*k)) for k in c],w)
    n=133;t=np.arange(n)/30;w=np.zeros((n,17));f=np.clip(t-.55,0,None);gol=(.5-.5*np.cos(2*np.pi*5*f))*(t>.55)*np.interp(t,[.55,.75,1.6,2.55],[.8,1,.75,0]);asp=sube(t,2.45,2.75,2.85,3.3)
    w[:,S]=.81*sube(t,.08,.55,3.0,4.1);w[:,A_]=.13*sube(t,.25,.58,2.6,3.55)+.095*gol+.09*asp;w[:,N_]=.35*sube(t,.30,.80,2.4,3.5);w[:,CA]=.75*sube(t,.05,.4,.9,1.8);w[:,0]=[par(a,3.45) for a in t]
    atr=sube(t,.35,.95,1.2,2.0);ade=sube(t,1.2,2.2,2.7,4.1);o['reir']=(t,[loc(mueve(E['Q'],-2.4*a+5.4*d+.9*g-1.6*i,-5.*a+3.*d+1.6*g-2.*i,1.2*a-1.1*d,3.0*g+2.2*i)) for a,d,g,i in zip(atr,ade,gol,asp)],w)
    vivo.Q=E['Q'];o['reposo_vivo']=vivo(loc,alienta,par)
    if 'giro_funda' in E:
        from desenfunde import trayectoria
        o['sacar_la_pistola'],E['recorrido']=trayectoria(E,loc)
    return o,loc(E['Q'])
def escribe(P,E,A,niv):
    # El delantero y la trasera del tiro siguen los dos auxiliares de tela.
    for z in P:
        if z['n'] in ('pantalon','corto'):
            x,y,h=(z['v']-E['q'][0]).T
            k=.075*paso(.115,.015,abs(x))*paso(.095,.012,abs(h+.038))
            z['w']=z['w']*(1-k[:,None]);z['w'][:,52]+=k*(y<0);z['w'][:,53]+=k*(y>=0)
    for z in P:
        if z['n']=='polo':estabiliza_manga(z,E['q'])
    if UIP or GEO:CAM.vestir(P,E,niv)
    if GEO and niv.startswith('LOD'):
        from sarga_geo import ligera
        P=ligera(P,E,niv,simplifica)
    if UIP and niv.startswith('LOD'):
        from ligera_uip import aligera
        P=aligera(P,E,niv,simplifica)
    if getattr(ficha,'barba_veterano',False):
        from pelo_fila import canas_juego
        canas_juego(P,E['oz'])
    if getattr(ficha,'coleta_fila',False) and niv!='cuerpo':
        from coleta_fila import holgura
        holgura(P,E['oz'])
    if MIL:P=CAM.terminado(P,E,niv!='cuerpo')
    elif SUAP:P=[a for z in P for a in bandas(z,E['q'])]
    else:P=[a for z in P for a in (canesu(z,E['q']) if z['n']=='polo' else [z])]
    g=Glb();j=g.j;tam=dict(cuerpo=2048,cine=4096,LOD0=2048,LOD1=1024,LOD2=512)[niv];an,rep=anima(E,A);q0=E['q'];B=enlace(E['p']);R0_=np.einsum('nij,njk->nik',E['Q'],B)
    rep,R0_,q0,rotaciones,traslaciones=comun(rep,R0_,q0)
    # Nodos: raíz, malla y 54 huesos, como en el resto del reparto.
    j['nodes']=[dict(name='Bip01',extras=dict(percha=1),children=[1,2]),dict(name=ID,mesh=0,skin=0)]
    for i in range(54):t_=G@q0[0] if i==0 else R0_[padre[i]].T@(q0[i]-q0[padre[i]]);j['nodes'].append(dict(name=nombres[i],rotation=rep[i].tolist(),translation=t_.tolist()))
    for i in range(54):
        h=[2+k for k in range(54) if padre[k]==i]
        if h:j['nodes'][2+i]['children']=h
    IB=np.zeros((54,16),'f')
    for i in range(54):M=np.eye(4);M[:3,:3]=G@R0_[i];M[:3,3]=G@q0[i];IB[i]=np.linalg.inv(M).T.ravel()
    j['skins']=[dict(inverseBindMatrices=g.dato(IB,'MAT4'),joints=list(range(2,56)),skeleton=2)]
    # Primitivas agrupadas por nombre y material; el arma y la porra van en nodos aparte.
    AP={'radio':'radio','radio_antena':'radio','funda':'funda','pistola':'pistola_en_funda','porra':'porra','porra_funda':'tahalí'};gr={};ap={};tri={}
    if MIL:
        if UIP:AP.update(visera='visera',escudo='escudo')
        AP.update(casco='casco',gafas='gafas')
        for z in P:
            if getattr(ficha,'coleta_fila',False) and z['n']=='pelo_cola':
                from coleta_fila import sujeta
                sujeta(z,E['oz'])
            elif z['n'].startswith('pelo_'):AP[z['n']]='cabello'
    for z in P:
        if z['n'] in AP:ap.setdefault(AP[z['n']],{}).setdefault(z['mat'],[]).append(z)
        else:gr.setdefault((nombre(z),z['mat']),[]).append(z)
    orden=['piel','ojos','pestañas','pelo','dientes','gorra','polo','cinturón','pantalón cargo','suela','botas de servicio','cordones'];pri=[]
    for (no_,mat),L in sorted(gr.items(),key=lambda k:(orden.index(k[0][0]) if k[0][0] in orden else 99,{'cabeza':0,'mechon_f':1,'mechon':2}.get(k[0][1],3))):
        V,N,T,UVs,WW,DD,CC=[],[],[],[],[],[],[];k=0;hayD=any(z.get('D') is not None for z in L);hayC=any(z.get('col') is not None for z in L)
        for z in L:
            a,n,uv,t=esquinas(z);V.append(z['v'][a]);N.append(n);UVs.append(uv);T.append(t+k);WW.append(z['w'][a]);k+=len(a)
            if hayD:DD.append(z['D'][a] if z.get('D') is not None else np.zeros((len(a),17,3)))
            if hayC:CC.append(z['col'][a] if z.get('col') is not None else np.ones((len(a),3)))
        V,N,UVs,T,WW=map(np.concatenate,(V,N,UVs,T,WW));J=np.argsort(-WW,1)[:,:4];w=np.take_along_axis(WW,J,1);w/=w.sum(1,keepdims=True);J=np.where(w>0,J,0);w=w.astype('f');w[:,0]+=1-w.sum(1)
        if mat=='cabeza':
            hitos=[int(np.argmin(np.sum((V-E['x'][i])**2,1))) for i in boca.HITOS]
        V,N,inversa=malla_base(V,N,J,w,rotaciones,traslaciones)
        at=dict(POSITION=g.dato((V@G.T).astype('f'),'VEC3',34962,True),NORMAL=g.dato((N@G.T).astype('f'),'VEC3',34962),TEXCOORD_0=g.dato(np.c_[UVs[:,0],1-UVs[:,1]].astype('f'),'VEC2',34962),JOINTS_0=g.dato(J.astype('B'),'VEC4',34962),WEIGHTS_0=g.dato(w,'VEC4',34962))
        if hayC:at['COLOR_0']=g.dato(np.c_[np.clip(np.concatenate(CC),0,1.),np.ones(k)].astype('f'),'VEC4',34962)
        cero=None;tg=[];D=np.einsum("nij,nkj->nki",inversa,np.concatenate(DD)) if hayD else None;ND=None
        if hayD and mat=='cabeza':ND=np.concatenate([np.stack([u(normales_suaves(dict(z,v=z['v']+z['D'][:,i])))-u(normales_suaves(z)) if np.abs(z['D'][:,i]).max()>1e-5 else 0*z['v'] for i in range(17)],1)[esquinas(z)[0]] for z in L])
        for i in range(17):
            if hayD and np.abs(D[:,i]).max()>1e-5:tg.append(dict(POSITION=g.dato((D[:,i]@G.T).astype('f'),'VEC3',34962,True)))
            else:
                if cero is None:cero=g.dato(np.zeros((k,3),'f'),'VEC3',34962,True)
                tg.append(dict(POSITION=cero))
            if ND is not None:tg[-1]['NORMAL']=g.dato((ND[:,i]@G.T).astype('f'),'VEC3',34962) if np.abs(ND[:,i]).max()>1e-4 else tg[-1]['POSITION'] if tg[-1]['POSITION']==cero else g.dato(np.zeros((k,3),'f'),'VEC3',34962)
        pri.append(dict(attributes=at,indices=g.dato(T.ravel().astype('I' if k>65535 else 'H'),'SCALAR',34963),material=g.material(mat,tam),targets=tg,extras=dict(nombre=no_)));tri[no_]=tri.get(no_,0)+len(T)
    j['meshes'].append(dict(name=ID,primitives=pri,weights=[0.]*17,extras=dict(targetNames=TODAS,labios=hitos)))
    M=np.array([[1,0,0],[0,0,-1],[0,1,0.]]);RP=G@R0_[0];pp=G@q0[0];f0=G@E['sitio_funda'];po=G@E['sitio_porra']
    M=G@E.get('giro_funda',np.eye(3))@G.T@M
    if 'radio' in ap:
        puntos=np.concatenate([z['v'] for grupo in ap['radio'].values() for z in grupo])
        centro=G@(puntos.min(0)+puntos.max(0))/2
    else:centro=G@np.array([-.11,.118,E['q'][0,2]+.06])
    if MIL:
        CAM.separables(g,ap,pri,E,tam,G,rotaciones@R0_,E['q'],esquinas,cuat)
    for nom,Rn,tn in (('radio',np.eye(3),centro),('funda',M,f0),('pistola_en_funda',M,f0),('mano_al_desenfundar',M,f0),('porra',np.eye(3),po),('mano_a_la_porra',np.eye(3),po+[0,.062,0]),('tahalí',np.eye(3),po)):
        if UIP and nom=='radio' and not ficha.capitan:continue
        if (MIL or SUAP) and not UIP and nom!='radio' and not GEO:continue
        X=np.eye(4);X[:3,:3]=Rn;X[:3,3]=tn;nd=dict(name=nom,rotation=cuat((RP.T@Rn)[None])[0].tolist(),translation=(RP.T@(tn-pp)).tolist(),extras=dict(hueso=0,reposo=X.tolist()))
        if nom in ap:
            pr=[]
            for mat,L in ap[nom].items():
                V,N,UVs,T=[],[],[],[];k=0
                for z in L:a,n,uv,t=esquinas(z);V.append(z['v'][a]);N.append(n);UVs.append(uv);T.append(t+k);k+=len(a)
                V,N,UVs,T=map(np.concatenate,(V,N,UVs,T));pr.append(dict(extras=dict(nombre=nom),attributes=dict(POSITION=g.dato((((V@G.T)-tn)@Rn).astype('f'),'VEC3',34962,True),NORMAL=g.dato((N@G.T@Rn).astype('f'),'VEC3',34962),TEXCOORD_0=g.dato(np.c_[UVs[:,0],1-UVs[:,1]].astype('f'),'VEC2',34962)),indices=g.dato(T.ravel().astype('I' if k>65535 else 'H'),'SCALAR',34963),material=g.material(mat,tam)));tri[nom]=tri.get(nom,0)+len(T)
            j['meshes'].append(dict(name=nom,primitives=pr));nd['mesh']=len(j['meshes'])-1
        if MIL and nom=='radio':
            h=3
            nd.update(rotation=cuat(((G@rotaciones[h]@R0_[h]).T@Rn)[None])[0].tolist(),translation=((G@rotaciones[h]@R0_[h]).T@(tn-G@E['q'][h])).tolist())
            nd['extras']['hueso']=h
        j['nodes'][2+(3 if MIL and nom=='radio' else 0)].setdefault('children',[]).append(len(j['nodes']));j['nodes'].append(nd)
    if UIP and 'escudo' in ap:CAM.reposo_escudo(j,an)
    for nom,(t,Ls,w) in an.items():
        ti=g.dato(t.astype('f'),'SCALAR',None,True);L=np.array(Ls);sa,ch=[],[]
        for i in range(54):
            q=L[:,i].copy()
            for k in range(1,len(q)):
                if q[k]@q[k-1]<0:q[k]*=-1
            if np.abs(q-q[0]).max()<1e-6 and np.abs(q[0]-rep[i]).max()<1e-6:continue
            sa.append(dict(input=ti,output=g.dato(q.astype('f'),'VEC4'),interpolation='LINEAR'));ch.append(dict(sampler=len(sa)-1,target=dict(node=2+i,path='rotation')))
        if nom=='sacar_la_pistola':
            nodo=next(i for i,o in enumerate(j['nodes']) if o['name']=='pistola_en_funda')
            tras=np.array([RP.T@(G@v-pp) for v,R in E['recorrido']])
            M_BASE=G.T
            giro=cuat(np.array([RP.T@G@R@G.T@M_BASE for v,R in E['recorrido']]))
            for i in range(1,len(giro)):
                if giro[i]@giro[i-1]<0:giro[i]*=-1
            for canal,datos,tipo in [('translation',tras,'VEC3'),('rotation',giro,'VEC4')]:
                ch.append(dict(sampler=len(sa),target=dict(node=nodo,path=canal)))
                sa.append(dict(input=ti,output=g.dato(datos.astype('f'),tipo),interpolation='LINEAR'))
        sa.append(dict(input=ti,output=g.dato(w.ravel().astype('f'),'SCALAR'),interpolation='LINEAR'));ch.append(dict(sampler=len(sa)-1,target=dict(node=1,path='weights')));j['animations'].append(dict(name=nom,samplers=sa,channels=ch))
    x=E['x'];zc=x[cuerpo,2].max();ba=x[cuerpo][(np.abs(x[cuerpo,0])<.012)&(x[cuerpo,2]>E['oz']-.135)&(x[cuerpo,1]<-.06)];ba=ba[ba[:,1]<ba[:,1].min()+.045][:,2].min();j['scenes']=[dict(name='Scene',nodes=[0],extras=dict(coronilla=float(zc),barbilla=float(ba),id=ID,sexo=ficha.sexo,edad=ficha.edad,percha=1,zancada=float(.562*zc)))];j['scene']=0
    if MIL:j['scenes'][0]['extras']['servicio']='Militar'
    elif SUAP:j['scenes'][0]['extras']['servicio']='SUAP'
    if UIP or GEO:CAM.finaliza(j)
    if UIP and getattr(ficha,"vello_dirigido",False):
        from remate_vello import acabado
        acabado(g,niv)
    f=f'{SALE}/{ID}_{niv}.glb';by=g.guarda(f);print(niv,'triángulos',sum(tri.values()),tri,'MB',round(by/1e6,1));return f
if __name__=='__main__':      # -- prepara   y después, uno a uno, -- LOD0, -- LOD1…
    t0=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);ar=sys.argv[sys.argv.index('--')+1:sys.argv.index('--persona')];LI=SAL+'preparado.pkl'
    if ar[0]=='prepara':
        P,E=pickle.load(open(SAL+'agente.pkl','rb'));A=dict(np.load(SAL+'agarre.npz'));uñas(P,E);CAM.prepara_equipo(P,E) if MIL else None;P=prepara(P,E,A);None if MIL else destapa(P);pickle.dump((P,E,A),open(LI,'wb'));print('preparada',round(time.time()-t0,1));ar=ar[1:]
    elif ar[0]=='destapa':P,E,A=pickle.load(open(LI,'rb'));destapa(P);pickle.dump((P,E,A),open(LI,'wb'));ar=ar[1:]
    else:P,E,A=pickle.load(open(LI,'rb'))
    for n in ar:escribe(nivela(P,E,n,A),E,A,n);print(round(time.time()-t0,1))
