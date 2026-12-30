"""Traslada la microtextura del retrato al UV de la malla, retirando la luz de estudio."""
from fichero import SAL,carpeta,ficha as f,base
import numpy as np
from PIL import Image,ImageFilter,ImageColor
from pathlib import Path
def rgb(c):return np.array(ImageColor.getrgb(c),dtype='f')
def paso(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def foto(n):return Image.open(carpeta+'/fotos/'+n+'.png').convert('RGB')
def matriz(im):return np.asarray(im,dtype='f')
def salida(n,c):Image.fromarray(np.uint8(np.clip(c,0,255))).save(SAL+n+'.png')
def mezcla(a,b,w):return a+(b-a)*w[...,None]
def piel():
    a=foto(getattr(f,'frontal','03-cara-frente'))
    if getattr(f,'fila_uip',False):
        from PIL import ImageOps
        a=ImageOps.fit(a,(1086,1448))
    perfil=foto("04-cara-perfil").crop((887,0,1774,887))
    lateral=matriz(perfil);dif=lateral-matriz(perfil.filter(ImageFilter.GaussianBlur(19)))
    imagen=matriz(a);suave=matriz(a.filter(ImageFilter.GaussianBlur(24)))
    poro=matriz(a.filter(ImageFilter.GaussianBlur(2)))
    mapa=np.load(SAL+'mapa.npy',mmap_mode='r')
    oz=float(np.load(SAL+'anatomia.npz')['oz'])
    al,an=mapa.shape[:2]
    basepiel=rgb(f.piel)*[1.0,1.01,1.018]
    cuerpo=Image.open(SAL+'piel_cuerpo.png').convert('RGB')
    c=np.clip(np.load(SAL+"tono.npy"),0,255) if Path(SAL+"tono.npy").exists() else matriz(cuerpo)
    np.save(SAL+"tono.npy",c)
    print('color',np.median(c[c[:,:,0]>110],0))
    c*=basepiel/np.median(c[c[:,:,0]>110],0)
    c=basepiel+(c-basepiel)*.48
    a6=foto("06-manos");alta=matriz(a6)-matriz(a6.filter(ImageFilter.GaussianBlur(13)))
    mapa_brazo=np.load(SAL+"brazo.npy")
    # Los mapas de Blender crecen hacia arriba y los PNG se leen desde arriba.
    if getattr(f,'militar',False) or getattr(f,'civil',False):mapa_brazo=mapa_brazo[::-1]
    xx,yy,zz=np.nan_to_num(mapa_brazo).transpose(2,0,1)
    u0,v0,esc=f.brazo
    px=np.clip((u0+xx*esc).astype(int),0,550);py=np.clip((v0-zz*esc).astype(int),0,a6.height-1)
    w=np.isfinite(mapa_brazo[...,0])*paso(.038,.002,yy)*paso(.215,.175,zz)*paso(-.065,-.028,zz)*paso(.043,.029,abs(xx))*paso(10,45,matriz(a6)[py,px,0]-matriz(a6)[py,px,2])
    if getattr(f,"civil",False):w*=paso(230,302,py)*.74
    if getattr(f,"maduro",0):w*=paso(330,410,py)
    elif f.peinado=="plata":w*=paso(105,245,py)
    if f.peinado=='ondulado':w*=paso(133,211,py)
    if f.peinado=='pulido':
        w*=paso(117,192,py)*.74
        np.clip(alta,-19,19,out=alta)
    if hasattr(f,"soporte_barba"):w*=paso(.03,.13,zz)
    if getattr(f,'recoger',None):
        # La muñeca ya lleva el mapa de dorso. Evitar duplicar el vello en la unión.
        w*=paso(.01,.12,zz)*.65
    if getattr(f,'corte_fila',None)=='rizos':w*=paso(130,234,py)*.84
    c+=alta[py,px]*w[...,None]*1.13
    c+=np.random.default_rng(312).normal(0,2.4,xx.shape)[...,None]
    # Relieve longitudinal de los extensores y cabeza de cada metacarpiano.
    dorso=np.isfinite(mapa_brazo[...,0])*paso(.004,-.012,yy)
    if hasattr(f,"soporte_barba"):dorso*=paso(.03,.13,zz)
    for met in [-.028,-.010,.009,.027]:
        distancia=xx-met*np.clip(.34-zz*7,.16,1.3)
        tendones=(np.exp(-(distancia/.0029)**2)-.73*np.exp(-((distancia+.004)/.0027)**2))*paso(.035,-.01,zz)*paso(-.098,-.066,zz)
        nudillo=np.exp(-((xx-met)/.009)**2-((zz+.083)/.012)**2)
        c+=(dorso*tendones)[...,None]*[12,11,10]
        c-=(dorso*nudillo)[...,None]*[0,21,19]
    if getattr(f,'militar',False) or getattr(f,'civil',False):
        altura=np.nan_to_num(np.load(SAL+"altura_piel.npy")[::-1],nan=1.5)
        piernas=paso(1.,.76,altura)*(1-np.isfinite(mapa_brazo[...,0]))
        factor=np.array([.91,1.005,1.135] if f.barba else [.93,1.01,1.16])
        mano=np.isfinite(mapa_brazo[...,0])*paso(.12,.03,zz) if f.barba else np.zeros_like(zz)
        if getattr(f,"recoger",None) or getattr(f,"civil",False):mano*=0
        c*=1+(factor-1)*(1-mano[...,None])+piernas[...,None]*[.035,.069,.083]
    cuerpo_final=c*([.945,.902,.859] if f.barba else [1,.969,.95])
    if hasattr(f,"ceja_foto"):
        cuerpo_final*=np.array([.947,.907,.840] if f.barba else [.928,.914,.862])
    if hasattr(f,"mano_aprobada"):
        with np.load(SAL+f.mano_aprobada) as mano:
            cuerpo_final.reshape(-1,3)[mano["indice"]]=mano["rgb"]
    if hasattr(f,"ceja_foto"):
        c=cuerpo_final/([.945,.902,.859] if f.barba else [1,.969,.95])
    if getattr(f,"matiz_oscuro",False):
        from matices_barrio import palma
        palma(cuerpo_final,mapa_brazo,yy,zz,paso)
    if f.peinado in ("afro","platino"):
        from matices_barrio import cuello
        cuerpo_final+=cuello(altura-oz,paso)[...,None]*([17,16,11] if f.peinado=="afro" else [-44,-18,-6])
    if getattr(f,"patio",False):
        from pigmento_nispero import cuerpo
        cuerpo(cuerpo_final,altura-oz,mapa_brazo,yy,zz,f,paso)
    if hasattr(f,"labio"):
        import cutis_vecinos
        cuerpo_final=cutis_vecinos.cuerpo(c,basepiel)
    salida("piel_cuerpo",cuerpo_final)
    original=matriz(Image.fromarray(np.uint8(c.clip(0,255))).crop((1294,340,2044,1770)).resize((an,al)))[::-1]
    res=np.empty_like(original);h=np.zeros((al,an),'f')
    r=np.random.default_rng(16)
    for i in range(0,al,128):
        m=slice(i,i+128)
        x,y,z=np.nan_to_num(mapa[m]).transpose(2,0,1)
        z=z-oz
        u=f.centro[0]+x*f.escala
        v=f.centro[1]-z*f.escala
        u+=np.interp(z,[-.11,-.068,-.04,0,.1],f.desvio)
        v+=np.interp(z,[-.11,-.065,-.04,0,.1],f.vertical)
        ix=np.clip(u.round().astype(int),0,imagen.shape[1]-1);iy=np.clip(v.round().astype(int),0,imagen.shape[0]-1)
        tono=imagen[iy,ix]
        # Evitar proyectar pelo, pestañas, esclerótica y sombras del contorno sobre la cara.
        a=np.abs(x)
        peso=paso(.063,.040,a)*paso(-.086,-.119,y)*paso(-.125,-.099,z)
        peso*=paso(np.interp(x,*f.frente)*.001,np.interp(x,*f.frente)*.001-.009,z)
        ojo=np.hypot((a-.031)/.016,(z-.0005)/.0058)
        peso*=paso(1.05,1.42,ojo)
        peso*=paso(.115,.093,np.hypot(z,1.52*a)*paso(-.015,-.055,z))
        peso*=paso(-.066,-.125,y)*paso(.065,.049,a)
        col=basepiel+(.36*(suave[iy,ix]-basepiel)+(tono-suave[iy,ix])*.85)
        col+=(tono-poro[iy,ix])*.24
        if f.barba:
            arruga=np.maximum(paso(.021,.028,z),paso(-.003,-.009,z)*paso(-.033,-.019,z)*paso(.01,.023,a))
            col-=(tono-suave[iy,ix])*((.22 if f.peinado=="plata" else .47)*arruga[...,None])
            col=mezcla(col,basepiel,paso(.041,.052,a)*paso(.004,.012,z)*paso(.028,.021,z))
        if f.barba:
            ceja=np.exp(-((a-.031)/.017)**4-((z-.010)/.0048)**2)
            col*=1-.36*ceja[...,None]
        else:
            sombra=np.exp(-((a-.032)/.019)**4-((z-.009)/.005)**2)
            surco=np.exp(-(x/.0026)**2-((z+.054)/.005)**2)
            col*=1-.17*sombra[...,None]-.13*surco[...,None]
        if f.peinado=="rizado":
            arco=.020+.003*np.sin(np.clip((a-.013)/.037,0,1)*np.pi)
            col*=1-.12*(np.exp(-((a-.030)/.019)**4-((z-arco)/.0045)**2))[...,None]
        if getattr(f,"suap",False):
            atenuacion=np.exp(-((a-.029)/.008)**2-((z+.065)/.008)**2) if f.peinado=="rizado" else np.exp(-((a-.028)/.010)**2-((z+.052)/.018)**2)
            col=mezcla(col,basepiel,atenuacion*.61)
        if hasattr(f,'suavidad_rostro'):
            frente=paso(.023,.037,z)*paso(.060,.042,a)
            ojeras=np.exp(-((a-.031)/.021)**4-((z+.014)/.009)**2)*paso(-.004,-.009,z)
            pliegue=np.exp(-((a-.026+.53*(z+.049))/.009)**2-((z+.050)/.018)**4)
            suave_local=f.suavidad_rostro*np.maximum.reduce([frente,ojeras,pliegue])
            col=mezcla(col,basepiel+(tono-poro[iy,ix])*.75,suave_local)
        if getattr(f,'militar',False) or getattr(f,'civil',False):
            # Las cejas se construyen sobre la piel, sin duplicar la cola de la foto.
            zona=paso(.007,.012,z)*paso(.037,.029,z)*paso(.062,.047,a)
            if f.peinado=="plata":
                # Conservar el entrecejo y recuperar la textura que se pierde en la sien.
                zona*=paso(.004,.013,a)*paso(.029,.020,z)
                sien=paso(.040,.049,a)*paso(.061,.053,a)*paso(-.022,-.012,z)*paso(.009,.002,z)
                peso=np.maximum(peso,sien*.64)
                col=mezcla(col,basepiel+(tono-suave[iy,ix])*.73,sien)
            col=mezcla(col,basepiel+(tono-poro[iy,ix])*.18,zona)
            peso*=1-.38*zona
            if f.peinado=="pulido" and not getattr(f,"fila_uip",False):
                arco=np.where(x>0,np.interp(a,[.011,.020,.030,.041,.051,.058],[.012,.018,.024,.027,.025,.017]),np.interp(a,[.011,.020,.030,.041,.051,.058],[.012,.016,.018,.019,.017,.013]))
                col*=1-.24*(np.exp(-((z-arco)/.0038)**2)*paso(.009,.015,a)*paso(.057,.039,a))[...,None]
                col*=1-np.exp(-((z+.076)/.0078)**2-(a/.022)**4)[...,None]*[.055,.245,.09]
        cr=original[m]
        cr=mezcla(cr,basepiel,paso(-.108,-.075,z)*.98)
        cr=mezcla(cr,basepiel,paso(-.109,-.055,z)*paso(-.06,-.12,y)*.86)
        cy,alto,d=f.camara[:3]
        j=np.clip((443+(y-cy)*887/alto).astype(int),0,886)
        k=np.clip((443-(z+d)*887/alto).astype(int),0,886)
        lado=paso(.024,.049,a)*paso(-.031,-.072,y)*paso(.004,-.027,z)*paso(-.13,-.101,z)*paso(224,286,k)*paso(412,350,j)*paso(-.095,-.057,z)
        if getattr(f,"gafas",False):lado*=paso(-.016,-.029,z)
        if hasattr(f,"ceja_foto"):lado*=.08
        cr=mezcla(cr,basepiel+.8*dif[k,j]+.20*(lateral[k,j]-basepiel),lado)
        if getattr(f,'corte_fila',None):
            from matiz_fila import matiz
            matiz(col,z,a,f)
        if not getattr(f,"fila_uip",False):col*=1-np.exp(-((z+.067)/.006)**2-(a/.026)**4)[...,None]*[.02,.16,.09]
        cr=mezcla(cr,basepiel,paso(-.151,-.12,z)*paso(-.061,-.092,z)*.93)
        if getattr(f,"civil",False):
            from piel_civil import limpiar
            col=limpiar(col,basepiel,tono,x,z,paso,f.barba)
        if getattr(f,"maduro",0):
            cr+=.32*(tono-suave[iy,ix])*peso[...,None]
        if getattr(f,"oficio","")=="GEO" and f.barba:
            from piel_geo import mirada
            col=mirada(col,x,z,paso)
        res[m]=mezcla(cr,col,peso)
        if getattr(f,'sombra_afeitado',0):
            from vello import densidad
            sombra=densidad(x,y,z)*f.sombra_afeitado
            if getattr(f,"maduro",0):sombra*=.05
            res[m]*=1-sombra[...,None]*np.array([.15,.095,.07])
            res[m]+=sombra[...,None]*r.normal(0,5,x.shape)[...,None]
        if hasattr(f,"linea"):
            from vello import densidad
            # Penumbra interior solo en la zona ya cubierta por las raíces.
            az=np.abs(np.degrees(np.arctan2(x,f.craneo-y)))
            el=np.degrees(np.arctan2(z-.012,np.hypot(x,y-f.craneo)))
            borde=np.interp(az,[0,20,36,49,60,67,76,88,102,115,130,155,180],f.linea)
            if getattr(f,"oficio","")=="GEO" and not f.barba:
                from piel_geo import entrada
                borde+=entrada(az*np.sign(x))
            raiz=paso(-2,8,el-borde)*paso(-.08,-.045,z)
            if f.peinado=="rizado":
                raiz=np.maximum(raiz,paso(117,149,az)*paso(-.075,-.043,z)*paso(-.019,.003,y)*.87)
            if f.barba:raiz*=paso(-.077,-.029,z)*(.35+.65*paso(3,14,el-borde))
            if f.barba:
                nuca=paso(119,143,az)*paso(-.082,-.036,z)*paso(-.015,.002,y)
                raiz=np.maximum(raiz,nuca*(.77+.22*r.random(x.shape)))
            if f.peinado=="degradado":
                from piel_civil import fundido
                raiz=fundido(az,el,borde,z,y,paso,r)
            if hasattr(f,"ceja_foto"):
                from raices import fondo,pigmento
                raiz=pigmento(f,az,el,borde,x,y,z,paso,r)
                if getattr(f,"patio",False):
                    import pigmento_nispero
                    raiz=pigmento_nispero.raiz(f,az,el,borde,x,y,z,paso,r)
                res[m]=mezcla(res[m],rgb(f.cejas),fondo(f,x,y,z,paso,r))
            res[m]=mezcla(res[m],rgb(f.pelo),raiz)
        if f.barba:
            sombra=densidad(x,y,z)
            if getattr(f,"maduro",0):sombra*=.05
            if f.peinado=="plata":
                bigote=paso(.031,.017,a)*paso(-.056,-.062,z)*paso(-.074,-.068,z)*paso(-.141,-.158,y)
                sombra=np.maximum(sombra*paso(-.052,-.066,z)+sombra*paso(.026,.043,a)*paso(-.066,-.052,z),bigote*1.6)
            if f.peinado=="degradado":
                from piel_civil import foliculos
                sombra=foliculos(x,y,z,paso)
                if hasattr(f,"ceja_foto"):sombra*=.42+.2*paso(-.095,-.123,z)
                if getattr(f,"espiral",False):
                    from raices import menton
                    sombra+=.083*menton(x,y,z)
                res[m]=mezcla(res[m],rgb(f.cejas),np.minimum(sombra*.49,.68))
            if getattr(f,"oficio","")=="GEO":
                from piel_geo import foliculos
                sombra=foliculos(x,y,z,paso)
                res[m]=mezcla(res[m],rgb(f.cejas),np.minimum(sombra*.59,.72))
            res[m]*=1-sombra[...,None]*np.array([.23,.26,.26])
            res[m]+=sombra[...,None]*r.normal(0,8,x.shape)[...,None]
        if getattr(f,"fila_uip",False) and f.barba:
            from pigmento_fila import rapado
            rapado(f,res[m],x,y,z,paso,r)
        h[m]=((tono-poro[iy,ix]).mean(2)*.011+(tono-suave[iy,ix]).mean(2)*.002)*peso+r.normal(0,.032,x.shape)
        if hasattr(f,'suavidad_rostro'):h[m]*=1-suave_local
        if f.barba:h[m]*=1-.5*arruga
        rubor=np.exp(-((abs(x)-.042)/.028)**2-((z+.027)/.027)**2)+.7*np.exp(-(x/.017)**2-((z+.037)/.019)**2)+paso(.066,.077,abs(x))*paso(.03,0,z)
        res[m]+=rubor[...,None]*[6,-5,-5]
        if hasattr(f,"labio"):
            res[m]=cutis_vecinos.rostro(f,basepiel,x,y,z,tono,suave[iy,ix],poro[iy,ix],peso,paso,r,rgb)
            continue
    if hasattr(f,"labio"):
        from piel_geo import union
        union(res,original,mapa,oz,paso,f.barba)
        return guarda_cutis(h,res) 
    if getattr(f,'militar',False) or getattr(f,'civil',False):res*=[.92,1.01,1.115] if f.barba else ([.94,1.01,1.044] if hasattr(f,"ceja_foto") else [.933,1.015,1.13])
    if getattr(f,"oficio","")=="GEO" or hasattr(f,"ceja_foto"):
        from piel_geo import union
        union(res,original,mapa,oz,paso,f.barba)
    res*=([.945,.902,.859] if f.barba else [1,.969,.95])
    if getattr(f,"espiral",False):res*=[1.016,.964,.895]
    if getattr(f,"peinado","")=="ondas":res*=[.962,.932,.946]
    if f.peinado in ("afro","platino"):
        from matices_barrio import cutis
        cutis(res,mapa,oz,f,paso)
    if getattr(f,"patio",False):
        from pigmento_nispero import cutis
        cutis(res,h,mapa,oz,f,paso)
    guarda_cutis(h,res)
def guarda_cutis(h,res):
    gy,gx=np.gradient(h*1.29)
    n=np.stack([-gx,-gy,np.ones_like(h)],2)
    salida('piel_cabeza',res[::-1])
    salida('piel_cabeza_n',(127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True))[::-1])
    iris()
def iris():
    ojos=Path.home()/'.config/blender/5.3/extensions/.user/user_default/mpfb/data/eyes/materials/brownlight_eye.png'
    ojo=matriz(Image.open(ojos).convert('RGBA'))
    c=ojo[:,:,:3];l=c.mean(2)
    c[:]=.82*c+.18*l[...,None]
    c[:]=mezcla(c,(.68*rgb(f.iris)+.32*rgb(f.iris).mean())*(l[...,None]/103),paso(196,120,l)*.89)
    c*=np.array([.88,.831,.823])
    yy,xx=np.mgrid[:1024,:1024]
    for cx,cy in [(300,718),(723,303)]:
        radio=np.hypot(xx-cx,yy-cy)
        tono=rgb(f.iris)*np.clip(l[...,None]/111,.36,1.16)
        tono*=1-.69*paso(82,113,radio)[...,None]
        tono=mezcla(tono,np.array([8,6,6]),paso(47,35,radio))
        c[:]=mezcla(c,tono,paso(122,111,radio))
        c*=1-.29*(paso(12,-96,yy-cy)*paso(275,137,radio))[...,None]
    salida('iris',ojo)
def atlas():
    if getattr(f,"segunda",False):
        ruta=Path(base).parent/"Registro"/"pelo-mixto"
        for tipo,n in [("onda" if f.barba else "rizo","mechon_c"),("onda","mechon_f")]:
            Image.open(ruta/(tipo+"-2048.png")).save(SAL+n+".png")
            if n=="mechon_c":Image.open(ruta/(tipo+"-2048-n.jpg")).save(SAL+"mechon_n.png")
        return
    import shutil
    shutil.copyfile(base+'/datos/mechon_n.png',SAL+'mechon_n.png')
    for n in ('mechon_c','mechon_f'):
        c=matriz(Image.open(base+'/datos/'+n+'.png').convert('RGBA'))
        l=c[:,:,:3].mean(2)
        c[:,:,:3]=rgb(f.pelo)*(np.maximum(l[...,None],12)/146)**1.37
        if hasattr(f,"reflejo"):
            c[:,:,:3]=rgb(f.pelo)*.70+(rgb(f.reflejo)-rgb(f.pelo)*.70)*paso(80,235,l)[...,None]
            c[:,:,3]*=paso(0, .08,np.arange(len(c))[:,None]/len(c))
            # Separar pequeños haces de hebras incluso en la capa interior más tupida.
            haces=np.random.default_rng(70).uniform(.64 if f.barba else .46,1,(1,c.shape[1]))
            c[:,:,3]*=haces
            if getattr(f,'militar',False) or getattr(f,'civil',False):
                c[:,:,3]*=paso(.0,.115,1-np.arange(len(c))[:,None]/len(c))
        if getattr(f,"peinado","")=="ondas":
            from raices import fibras_miel
            fibras_miel(c,l)
        if f.peinado in ("afro","platino"):
            from matices_barrio import tinte
            tinte(c,l,f,paso)
        salida(n,c)
def dorso():
    a=foto('06-manos')
    c=matriz(a)
    d=c-matriz(a.filter(ImageFilter.GaussianBlur(7)))
    u=np.arange(a.width)[None,:]
    peso=paso(9,53,c[:,:,0]-c[:,:,2])*paso(489,440,u)*paso(155,205,u)
    peso=matriz(Image.fromarray(np.uint8(255*peso)).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.GaussianBlur(5)))/255
    peso*=paso(110,240,np.arange(a.height)[:,None]) if f.peinado=="plata" else paso(80,125,np.arange(a.height)[:,None])
    if f.peinado=='ondulado':peso*=paso(130,192,np.arange(a.height)[:,None])
    if getattr(f,"civil",False):peso*=paso(226,294,np.arange(a.height)[:,None])*.7
    if getattr(f,'corte_fila',None)=='rizos':peso*=paso(120,214,np.arange(a.height)[:,None])
    intensidad=1.05 if getattr(f,'recoger',None) else 2.1
    if hasattr(f,"ceja_foto"):intensidad=.95
    salida("dorso",127.5+np.clip(d,-42,35)*peso[...,None]*intensidad)
if __name__=='__main__':
    import sys
    if 'iris' in sys.argv:
        iris()
    else:
        piel()
        atlas()
        dorso()
