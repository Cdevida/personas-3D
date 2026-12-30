"""Superficie de los dos retratos aprobados. Trabajar siempre desde los GLB de entrada."""
import remate_yeray as r
from remate_yeray import paso,Image,ImageFilter,BytesIO,np,Path,runpy
from PIL import ImageOps
nombre,*niveles=r.argumentos
assert nombre in ('Araceli','Begona')
b=nombre=='Begona'
r.R=Path('Registro/piel-ab')/nombre
r.P=Path('Personajes')/nombre
d=r.P/'datos'
f=runpy.run_path(str(r.P/'ficha.py'))
base=np.array([197,150,126] if b else [222,179,161],dtype='f')
def matriz(i):return np.asarray(i,dtype='f')
def dif(i,k):return matriz(i)-matriz(i.filter(ImageFilter.GaussianBlur(k)))
def imagen(c):return Image.fromarray(np.uint8(np.clip(c+.5,0,255)))
def mezcla(c,t,w):return c+(t-c)*w[...,None]
def mapas():
    r.carga('cine')
    retrato=ImageOps.fit(Image.open(r.P/'fotos/03-cara-frente.png').convert('L'),(1086,1448))
    # Solo bandas de detalle de la foto, sin gradientes de iluminación.
    detalle=dif(retrato.filter(ImageFilter.GaussianBlur(.8)),4)
    im=r.imagen(0)
    color=matriz(im)
    grano=dif(im,9)
    mapa=np.load(d/'mapa.npy',mmap_mode='r')[::-1]
    oz=float(np.load(d/'anatomia.npz')['oz'])
    h=np.zeros(mapa.shape[:2],'f')
    for j in range(0,len(h),96):
        m=slice(j,j+96)
        x,y,z=np.nan_to_num(mapa[m]).transpose(2,0,1)*1000
        z-=oz*1000
        a=abs(x)
        frente=paso(-55,-98,y)
        def zona(cx,cz,rx,rz):return np.exp(-((a-cx)/rx)**2-((z-cz)/rz)**2)*frente
        u=f['centro'][0]+x*4.12+np.interp(z,[-110,-68,-40,0,100],f['desvio'])
        v=f['centro'][1]-z*4.12+np.interp(z,[-110,-65,-40,0,100],f['vertical'])
        t=detalle[np.clip(v.round().astype(int),0,1447),np.clip(u.round().astype(int),0,1085)]
        pliegue=zona(19-.50*(z+42),-52,6,16)
        patas=zona(51,-5,9,10)*paso(43,49,a)
        arruga=np.minimum(1,zona(0,39,39,15)+patas+pliegue+zona(32,-12,16,6)*paso(-5,-10,z))
        poro=np.clip(t,-22,18)*arruga
        h[m]=poro*.063
        # Recuperar el grano original en la nuca y en los márgenes de las islas.
        # El bronceado facial de Araceli se pierde gradualmente bajo la barbilla.
        verano=paso(-128,-87,z)*paso(14,-70,y)
        tono=base if b else base-verano[...,None]*[27,28,30]
        c=tono+grano[m]*.92
        rasgo=np.minimum(1,zona(31,1,22,10)*1.6+zona(0,-39,18,10)+zona(0,-70,30,14))
        c=mezcla(c,color[m]+tono-([193,154,134] if b else [192,154,140]),rasgo*.76)
        # Variación amplia de melanina en la zona más expuesta al sol.
        c+=zona(0,51,84,38)[...,None]*([-23,-17,-11] if b else [-18,-11,-6])
        rubor=zona(40,-24,24,17)+zona(0,-36,14,18)+.78*zona(0,-96,22,15)
        if not b:
            rubor*=1+.34*np.tanh(x/25)
        c+=zona(33,-47,30,18)[...,None]*([-9,-10,-11] if b else [-14,-15,-13])
        c+=rubor[...,None]*([2,0,9] if b else [8,-2,6])
        c+=zona(32,-12,18,7)[...,None]*[-12,-14,-8]+poro[...,None]*.88
        for px,py,radio in f['lunares']:
            c-=np.exp(-((u-px)**2+(v-py)**2)/(1.5*radio)**2)[...,None]*frente[...,None]*[47,40,32]
        # Pecas de la foto a ambos lados de la nariz.
        c+=np.clip(t+4,-28,0)[...,None]*zona(34,-26,24,13)[...,None]*(1.18 if b else .7)
        centro=(-69.6 if b else -74)+(3 if b else 1.4)*(a/26)**2
        grosor=6.6*np.sqrt(np.maximum(.001,1-(a/(30 if b else 27))**2))
        labios=paso(grosor+2.6,grosor-2.1,abs(z-centro))*paso(31 if b else 29,24 if b else 23,a)*frente
        c=mezcla(c,([164,94,105] if b else [171,100,112])+grano[m]*.82,labios*.69)
        color[m]=c
    ny,nx=np.gradient(h)
    normal=matriz(r.imagen(1))/127.5-1
    normal[:,:,0]-=nx
    normal[:,:,1]+=ny
    normal=r.u(normal)
    cuerpo=r.imagen(2)
    piel=base+dif(cuerpo,12)
    brazos=np.load(d/'brazo.npy',mmap_mode='r')[::-1]
    # Bronceado gradual de las extremidades, con el mismo pigmento hasta las uñas.
    expuesto=paso(.55,.29,np.nan_to_num(brazos[:,:,2],nan=1.))
    piel+=expuesto[...,None]*([23,13,7] if b else [-5,-9,-12])
    # Como en Yeray, prolongar el pigmento común en ambos márgenes UV del cuello.
    limite=1555 if b else 1600
    comun=set.intersection(*[{tuple(q.round(2)) for q in r.pos(k) if q[1]<limite} for k in ('cabeza','cuerpo')])
    for k,c in [('cabeza',color),('cuerpo',piel)]:
        tam=c.shape[1],c.shape[0]
        margen=Image.new('L',tam)
        dibujo=r.ImageDraw.Draw(margen)
        uv=r.atributo(k,'TEXCOORD_0')*tam
        toca=np.array([tuple(q.round(2)) in comun for q in r.pos(k)])
        ancho=round(tam[0]*(.025 if k=='cabeza' else .008))
        for tr in r.caras(k):
            if toca[tr].sum()<2:continue
            for i,j in zip(tr,np.roll(tr,1)):
                if toca[i] and toca[j]:dibujo.line([tuple(uv[i]),tuple(uv[j])],255,ancho*2)
        w=matriz(margen.filter(ImageFilter.GaussianBlur(ancho*.8)))/255
        union=base if b else base-[10,11,12]
        c[:]=mezcla(c,union,paso(0,.68,w))
    return imagen(color),imagen(127.5*(1+normal)),imagen(piel)
def cejas():
    # Solo las hebras de las cejas. El soporte facial queda intacto.
    k='ceja_uip'
    p=r.atributo(k,'POSITION').copy()
    a=abs(p[:,0])*1000
    dz=2.1*paso(30,14,a)-2.4*np.exp(-((a-42)/12)**2)
    p[:,1]+=dz*.001
    p[:,2]+=(.54+.7*paso(39,51,a)-.12*dz)*.001
    r.cambia(r.piezas[k]['attributes']['POSITION'],p)
    tono=np.array([.023,.014,.010])+paso(27,12,a)[:,None]*[.12,.071,.044]
    r.piezas[k]['attributes']['COLOR_0']=r.nuevo(tono.astype('<f4'),'VEC3',34962)
    next(m for m in r.g['materials'] if m['name']==k)['pbrMetallicRoughness']['baseColorFactor']=[1,1,1,1]
texturas=mapas()
for nivel in niveles:
    r.carga(nivel)
    for i,img in enumerate(texturas):
        salida=BytesIO()
        img.resize(r.imagen(i).size,Image.Resampling.LANCZOS).save(salida,'JPEG',quality=97,subsampling=0)
        r.cambios[r.g['images'][i]['bufferView']]=salida.getvalue()
    for mat in r.g['materials']:
        if mat['name'] in ('cabeza','cuerpo'):
            mat['pbrMetallicRoughness'].update(baseColorFactor=[.96,.99,1.,1.],roughnessFactor=.88)
    if b:cejas()
    r.guarda()
    (d/('remate-'+nivel+'.glb')).replace(r.P/'modelo'/r.ruta.name)
