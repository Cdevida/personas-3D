"""Reproduce el remate desde las copias anteriores, sin acumular deformaciones."""
import acabado_fila as base
from acabado_fila import Modelo,partes,material,normal,Path,np,io,Image,bruto,argumentos
from PIL import ImageDraw,ImageFilter
def paso(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def covadonga(s):
    for p in partes(s.g):
        m=material(s.g,p)
        a=p['attributes']
        v=s.dato(a['POSITION']).copy()
        x,y,z=v.T
        if m=='mechon':
            caida=paso(y,1.503,1.414)
            j=s.dato(a['JOINTS_0']).copy()
            w=s.dato(a['WEIGHTS_0']).copy()
            inicial=(w*(j==5)).sum(1)
            cabeza=inicial*(1-caida)
            columna=(1-cabeza)*(.45+.5*caida)
            j[:]=[3,4,5,0]
            w[:]=np.c_[columna,1-cabeza-columna,cabeza,0*caida]
            s.pon(a['JOINTS_0'],j)
            s.pon(a['WEIGHTS_0'],w)
            z-=.012*caida
            y+=.009*caida
        elif m=='boscoso' and p['extras']['nombre']=='polo':
            centro=(abs(x)<.012)&(z>.1)
            x[centro]*=.025
        else:continue
        s.pon(a['POSITION'],v)
    for p in partes(s.g,"casco"):
        if material(s.g,p) not in ("nylon","borde"):continue
        i=p["attributes"]["POSITION"]
        v=s.dato(i).copy()
        x,y,z=v.T
        z-=.014*paso(abs(x),.094,.036)*paso(y,-.016,-.086)*paso(z,-.10,-.15)
        s.pon(i,v)
def ejecuta():
    nombre=argumentos[0]
    base.raiz=Path('Personajes',nombre,'datos/remate-cs')
    for nivel in argumentos[1:]:
        s=Modelo(nombre,nivel)
        if nombre=='Covadonga':
            if nivel=='cuerpo':continue
            covadonga(s)
        else:sebastian(s)
        s.guarda()
def mezcla(a,b,t):
    return a+(b-a)*t[:,None]
def atlas(s,p,m):
    mat=s.g['materials'][p['material']]['pbrMetallicRoughness']
    i=s.g['images'][s.g['textures'][mat['baseColorTexture']['index']]['source']]['bufferView']
    im=Image.open(io.BytesIO(bruto(s.g,s.b,i))).convert('RGB')
    # Usar las mismas coordenadas anatómicas para todos los niveles.
    a=ref[m]['attributes']
    v=origen.dato(a['POSITION'])
    uv=origen.dato(a['TEXCOORD_0'])*im.size
    tri=origen.dato(ref[m]['indices']).reshape(-1,3)
    if m=='cuerpo':tri=tri[v[tri,1].max(1)>1.49]
    indice=Image.new('I',im.size)
    dibujo=ImageDraw.Draw(indice)
    for k,t in enumerate(uv[tri]):dibujo.polygon(t.ravel().tolist(),k+1)
    # Extender a los márgenes de las islas UV.
    mascara=Image.fromarray(np.uint8(np.asarray(indice)>0)*255)
    original=np.asarray(im)
    suave=np.asarray(im.filter(ImageFilter.GaussianBlur(5)))
    salida=original.copy()
    azar=np.random.default_rng(42)
    for fila in range(0,im.height,72):
        r,c=np.where(np.asarray(indice)[fila:fila+72])
        if not len(r):continue
        r+=fila
        t=tri[np.asarray(indice)[r,c]-1]
        A,B,C=uv[t].transpose(1,0,2)
        def cruz(u,v):return u[:,0]*v[:,1]-u[:,1]*v[:,0]
        d=cruz(B-A,C-A)
        d[abs(d)<1.e-7]=1
        g=np.c_[c,r]+.5-A
        u=np.clip(cruz(g,C-A)/d,0,1)
        w=np.clip(cruz(B-A,g)/d,0,1-u)
        x,y,z=((1-u-w)[:,None]*v[t[:,0]]+u[:,None]*v[t[:,1]]+w[:,None]*v[t[:,2]]).T
        x=abs(x)
        color=original[r,c].astype(float)
        grano=(color-suave[r,c]).mean(1)[:,None]
        piel=np.array([210.,159.,130.])/(np.array(mat['baseColorFactor'][:3])**.45)+grano*.53
        if m=='cuerpo':
            color=mezcla(color,piel,paso(y,1.51,1.566))
        else:
            color=mezcla(color,piel,paso(y,1.693+.014*paso(z,.15,.10),1.65+.027*paso(z,.15,.10)))
            labio=paso(x,.033,.026)*paso(y,1.663,1.671)*paso(y,1.690,1.684)
            boca=paso(z,.165,.19)*paso(y,1.709,1.694)*(1-labio)
            color=mezcla(color,piel,boca*.82)
        if y.max()>1.59:
            labio=paso(x,.033,.026)*paso(y,1.663,1.671)*paso(y,1.690,1.684)
            limite=np.interp(z,[.073,.093,.119,.155,.18,.194,.21],[1.754,1.748,1.72,1.696,1.684,1.673,1.669])
            barba=paso(y,limite+.009,limite-.004)*paso(z,.086,.112)*paso(x,.085,.077)
            bigote=paso(y,1.704,1.693)*paso(y,1.681,1.687)*paso(z,.176,.193)
            barba=np.maximum(barba,bigote)*(1-labio)*paso(y,1.608,1.638)*paso(z,.074,.115)
            cana=paso(y,1.675,1.643)*paso(x,.056,.022)
            vello=mezcla(np.array([159.,132.,110.]),np.array([168.,158.,148.]),cana)
            vello+=grano+azar.normal(0,19,(len(r),1))
            color=mezcla(color,vello,barba*.75)
        salida[r,c]=np.clip(color,0,255)
    # Sangrado del color corregido en los bordes para el filtrado de la textura.
    img=Image.fromarray(salida)
    for _ in range(3):
        grande=mascara.filter(ImageFilter.MaxFilter(3))
        borde=np.asarray(grande)>np.asarray(mascara)
        fondo=np.asarray(Image.composite(img,Image.new('RGB',im.size),mascara).filter(ImageFilter.BoxBlur(1)))
        salida[borde]=np.clip(fondo[borde]*255./np.maximum(1,np.asarray(mascara.filter(ImageFilter.BoxBlur(1)))[borde,None]),0,255)
        mascara=grande
        img=Image.fromarray(salida)
    buf=io.BytesIO()
    img.save(buf,'JPEG',quality=96,subsampling=0)
    s.c[i]=buf.getvalue()
def sebastian(s):
    azar=np.random.default_rng(39)
    for p in partes(s.g):
        m=material(s.g,p)
        if m not in ('cuerpo','cabeza','cana','barba_uip'):continue
        if m in ('cuerpo','cabeza'):atlas(s,p,m)
        if m=='cuerpo':continue
        a=p['attributes']
        v=s.dato(a['POSITION']).copy()
        x,y,z=v.T
        i=p['targets'][8]['POSITION']
        sonrisa=s.dato(i).copy()
        comisura=np.exp(-((abs(x)-.032)/.016)**2-((y-1.677)/.015)**2)
        mejilla=np.exp(-((abs(x)-.044)/.025)**2-((y-1.709)/.021)**2)
        sonrisa[:,1]+=(.0045*comisura+.003*mejilla)*paso(z,.133,.178)
        sonrisa[:,2]+=.0016*mejilla*paso(z,.14,.18)
        s.pon(i,sonrisa)
        if m=='cabeza':continue
        t=s.dato(p['indices']).reshape(-1,3)
        assert len(np.unique(t))==t.size
        raiz=v[t[:,:2]].mean(1)
        x,y,z=raiz.T
        n=normal(np.c_[x/.069,np.clip((y-1.656)/.029,-1,0),np.maximum(.10,(z-.119)/.076)])
        bigote=(abs(x)<.034)&(y>1.68)
        lado=np.where(bigote,.84,.16)*np.sign(x)+azar.normal(0,.15,len(x))
        eje=np.c_[lado,-np.ones(len(x)),np.where(bigote,0,-.35)]
        ancho=normal(np.cross(eje,n))
        caida=np.cross(n,ancho)
        fino=1 if m=="cana" else 1-.54*paso(y,1.67,1.64)*paso(abs(x),.049,.021)
        r=raiz+n*azar.uniform(.0005,.0016,(len(x),1))
        semiancho=ancho*azar.uniform(.000105,.000212,(len(x),1))
        if m!="cana":semiancho*=(fino*np.where(bigote,1.,.68))[:,None]
        largo=np.where(bigote,.0031,.0046)*azar.uniform(.7,1.24,len(x))
        v[t[:,0]]=r-semiancho
        v[t[:,1]]=r+semiancho
        v[t[:,2]]=r+(caida+.19*n)*largo[:,None]
        s.pon(a['POSITION'],v)
        normales=s.dato(a['NORMAL']).copy()
        normales[t]=n[:,None]
        s.pon(a['NORMAL'],normales)
    risa=next(a for a in s.g['animations'] if a['name']=='reir')
    i=risa['samplers'][-1]['output']
    w=s.dato(i).copy().reshape(-1,17)
    w[:,1]*=.52
    w[:,7]*=.63
    w[:,13]*=.52
    w[:,14:16]*=.12
    s.pon(i,w.reshape(-1,1))
if argumentos[0]=='Sebastian':
    base.raiz=Path('Personajes/Sebastian/datos/remate-cs')
    origen=Modelo('Sebastian','LOD0')
    ref={material(origen.g,p):p for p in partes(origen.g)}
ejecuta()
