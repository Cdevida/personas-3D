"""Correcciones faciales a partir de la entrega vestida. No acumular pasadas."""
import sys
nombre, *opciones=sys.argv[1:]
from pathlib import Path
import numpy as np
from PIL import Image,ImageEnhance,ImageFilter
from io import BytesIO
import remate_yeray as m
from remate_yeray import paso as s
from exporta_lisa import guarda
m.R=Path('Registro/geo-bd/remate',nombre)
base=Path('Personajes',nombre)
datos=np.load(base/'datos/anatomia.npz')
oz=float(datos['oz'])
h=nombre=='Beltran'
centro=-62 if h else -60
boca=-80 if h else -71
def mover(k,d):
    v=m.atributo(k,'POSITION')+.001*np.linalg.solve(m.liga(k)[:,:3,:3],d[:,:,None])[:,:,0]
    m.cambia(m.piezas[k]['attributes']['POSITION'],v)
def local(k):
    x,y,z=m.pos(k).T
    return x,y-oz*1000-20,z
def forma():
    for k in ('cabeza','barba_uip','cana'):
        if k not in m.piezas:continue
        x,y,z=local(k)
        a=abs(x)
        t=y-boca
        zona=s(49,25,a)*s(25,6,abs(t))*s(119,143,z)
        dx=-x*(.126 if h else .122)*zona
        dy=zona*((.02 if h else .19)*t-(3.4 if h else .72)*s(6,31,a))
        dz=zona*(.25 if h else 1.12)*s(15,6,abs(t))
        if not h:
            dx+=np.sign(x)*2.65*s(32,52,a)*s(82,60,a)*s(-38,-73,y)*s(-117,-92,y)*s(50,96,z)
        mover(k,np.stack([dx,dy,dz],1))
    if 'ceja_uip' in m.piezas:
        x,y,z=local('ceja_uip')
        a=abs(x)
        dy=np.interp(a,[9,15,20,25,30,35,40,45,50,56,60],
            [2.4,1.3,.7,0,-.3,-.4,-.2,.3,1,1,1] if h else [5.6,4.7,3.55,2.4,1.3,.3,0,.2,.4,.5,.5])
        if h:dy+=.21*(y-np.interp(a,[9,23,38,47,58],[11,14,14,12,7]))
        mover('ceja_uip',np.stack([0*x,dy,.55+0*x if h else .7+dy*.57],1))
        if not h:
            mat=m.g['materials'][m.piezas['ceja_uip']['material']]
            mat['pbrMetallicRoughness']['baseColorFactor']=[.042,.022,.013,1]
    for obj in m.g['meshes']:
        for p in obj['primitives']:
            pieza=p.get('extras',{}).get('nombre')
            if pieza!=('pasamontañas' if h else 'camisola'):continue
            m.piezas['tela']=p
            x,y,z=local('tela')
            if h:
                k=s(30,11,abs(x))*s(-62,-35,y)*s(3,-10,y)*s(120,147,z)
                mover('tela',np.stack([0*x,.65*k,3.9*k],1))
            else:
                k=s(94,121,abs(x))*s(189,153,abs(x))*s(-258,-208,y)*s(46,-8,z)
                mover('tela',np.stack([0*x,4*k,-2*k],1))
    if h:
        for a in m.g['animations']:
            if a['name']!='reir':continue
            for c in a['channels']:
                if c['target']['path']!='weights':continue
                i=a['samplers'][c['sampler']]['output']
                v=m.dat(m.g,m.b,i).copy().reshape(-1,17)
                v[:,0]*=.22
                v[:,1]*=.38
                v[:,2]+=.15*v[:,8]
                m.cambia(i,v)
def atlas():
    mapa=np.load(base/'datos/mapa.npy',mmap_mode='r')[::-1]
    im=m.imagen(0).resize(mapa.shape[1::-1],Image.Resampling.LANCZOS)
    tex=np.asarray(im,dtype='f').copy()
    r=np.random.default_rng(763)
    # Distintos tamaños de efélides, de bordes difusos.
    if not h:
        from PIL import ImageDraw
        puntos=Image.new('L',im.size)
        lapiz=ImageDraw.Draw(puntos)
        for u,v in r.random((15800,2))*im.size:
            d=r.uniform(.65,3.6)
            lapiz.ellipse((u-d,v-.8*d,u+d,v+.8*d),int(r.uniform(55,225)))
        manchas=np.asarray(puntos.filter(ImageFilter.GaussianBlur(1.05)))/255
    for i in range(0,len(tex),128):
        p=tex[i:i+128]
        x,f,y=np.nan_to_num(mapa[i:i+128]*1000).transpose(2,0,1)
        y=y-oz*1000
        a=abs(x)
        def pinta(w,color):
            p[:]+=(np.asarray(color)-p)*w[...,None]
        az=np.degrees(np.arctan2(x,centro-f))
        el=np.degrees(np.arctan2(y-12,np.hypot(x,f-centro)))
        borde=np.interp(abs(az),[0,14,26,38,49,60,67,76,88],[33,34,38,43,36,22,10,3,1] if h else [31,32,33,33,29,21,10,3,1])
        ruido=r.normal(0,1,a.shape)
        sien=s(41,65,abs(az))*s(96,78,abs(az))*s(53,26,el)
        raiz=s(-2,2.6,el-borde+.81*ruido+.65*np.sin(az*.52))*s(86,70,abs(az))*s(75,55,el)
        tono=(np.array([36,32,31])+(sien*(85+ruido*41))[...,None] if h else np.array([53,34,25]))+ruido[...,None]*17
        pinta(raiz*.98,tono)
        t=y-boca-(4 if h else 3)*(a/30)**2
        labio=s(32 if h else 28,21,a)*s(8 if h else 9,3,abs(t+.3))*s(130,146,-f)
        if h:
            bigote=s(-54,-64,y)*s(-83,-75,y)*s(40,26,a)
            barba=s(-46-.96*(57-a),-63-.96*(57-a),y)
            barba=np.maximum(barba,s(-88,-104,y))
            barba=np.maximum(barba,s(57,69,a)*s(-3,-44,y)*s(86,75,a)*s(56,85,-f))
            barba=np.maximum(bigote,barba)*s(48,88,-f)*s(-140,-123,y)*(1-labio)
            pinta(.325*barba,np.array([67,59,53])+ruido[...,None]*39)
            pinta(barba*(ruido>1.47)*.76,[191,186,174])
            pinta(labio*.33,[141,78,72])
            ceja=s(9,17,a)*s(60,45,a)*s(7,2,abs(y-np.interp(a,[10,35,44,56],[14,14.6,13,9])))*s(109,130,-f)
            pinta(ceja*.58,[47,36,31])
        else:
            antigua=np.interp(a,[11,17,27,38,46,54],[10,12,15,19,18,13])
            arco=np.interp(a,[11,17,27,38,46,54],[16,16.3,17.4,19,18,14])
            zona=s(7,15,a)*s(56,42,a)*s(102,128,-f)
            pinta(.87*zona*s(5,2,abs(y-antigua)),[201,150,123])
            pinta(.39*zona*s(4.5,1.4,abs(y-arco)),[78,46,33])
            pecas=s(83,122,-f)*s(65,49,y)*s(-111,-91,y)*(1-labio)
            pecas*=1-.88*s(14,6,abs(y))*s(21,12,abs(a-32))
            pinta(pecas*manchas[i:i+128]*(.255+.32*np.exp(-((y+26)/20)**2)),[92,39,19])
            pinta(labio*.41,[177,90,94])
    return Image.fromarray(np.uint8(tex.clip(0,255)))
def pelo(nivel):
    G=np.array([[1,0,0],[0,0,1],[0,-1,0]])
    for obj in m.g['meshes']:
        if obj['name']!='cabello':continue
        for j,p in enumerate(obj['primitives']):
            at=p['attributes']
            v=m.dat(m.g,m.b,at['POSITION'])
            x,f,y=((v@G+datos['q'][5])*1000).T
            y-=oz*1000
            az=np.degrees(np.arctan2(x,centro-f))
            frente=s(77,42,abs(az))*s(104,67,y)
            baja=frente*np.interp(abs(az),[0,16,32,48,67],[4,7,10,8,4] if h else [5,7,8,5,3])
            d=np.stack([np.sign(x)*baja*.17,-baja,.32*baja],1)
            if h:
                uv=m.dat(m.g,m.b,at['TEXCOORD_0']).copy().reshape(-1,6,2)
                zona=(abs(az).reshape(-1,6).mean(1)>52)&(abs(az).reshape(-1,6).mean(1)<93)&(y.reshape(-1,6).mean(1)<57)
                uv[zona,:,1]=uv[zona,:,1]%(.33333333)+2/3
                m.cambia(at['TEXCOORD_0'],uv)
            else:
                fase=.16*f+.089*x+.12*y
                d+=np.stack([2.4*np.sin(fase),1.6*np.cos(fase),1.25*np.sin(fase)],1)*s(2,48,y)[:,None]
                if not j:
                    n,l=[(61,16),(35,12),(19,9)][nivel]
                    b=slice(-2*n*l,None)
                    xx,yy=x[b],y[b]+49
                    t=np.linspace(0,1,l)[None,:,None]
                    a=np.arange(n)[:,None,None]*2.39996
                    giro=(.92*np.sin(t*np.pi)+.38*np.sin(a+7*t)*np.sin(t*np.pi)+.42*t)
                    giro=np.broadcast_to(giro,(n,l,2)).ravel()
                    radio=1+.1*np.sin(3*np.arctan2(yy,xx)+f[b]*.08)
                    d[b,0]=radio*(xx*np.cos(giro)-yy*np.sin(giro))-xx
                    d[b,1]=radio*(yy*np.cos(giro)+xx*np.sin(giro))-yy
                    d[b,2]=3*np.sin(.22*xx+.12*yy)
                else:
                    n,l=[(48,12),(22,8),(8,6)][nivel]
                    b=slice(-2*n*l,None)
                    t=np.tile(np.linspace(0,1,l).repeat(2),n)
                    d[b,0]+=np.sign(x[b])*t*(3+3*np.cos(12*t))
                    d[b,1]-=t*6
                    d[b,2]+=t*4*np.sin(t*12)
            m.cambia(at['POSITION'],v+d*.001)
            i=p['targets'][0]['POSITION']
            m.cambia(i,m.dat(m.g,m.b,i)-d*.001)
for nivel in (['LOD0'] if 'prueba' in opciones else ['LOD0','LOD1','LOD2','cine','cuerpo']):
    m.carga(nivel)
    if nivel=='LOD0':piel=atlas()
    forma()
    pelo({'LOD1':1,'LOD2':2}.get(nivel,0))
    for i,o in enumerate(m.g['images']):
        if o.get('name')=='piel_cabeza':im=piel.resize(m.imagen(i).size,Image.Resampling.LANCZOS)
        elif o.get('name')=='iris' and not h:im=ImageEnhance.Color(Image.open(BytesIO(m.bloque(o['bufferView']))).convert('RGBA')).enhance(.57)
        else:continue
        buf=BytesIO()
        if im.mode=='RGBA':im.save(buf,'PNG')
        else:im.save(buf,'JPEG',quality=97,subsampling=0)
        o['mimeType']='image/png' if im.mode=='RGBA' else 'image/jpeg'
        m.cambios[o['bufferView']]=buf.getvalue()
    guarda(m.g,m.b,m.cambios,base/'modelo'/m.ruta.name)
    print(nivel,flush=True)
