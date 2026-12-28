"""Vello fino y barba de otro proyecto propio proyectados al atlas para seguir los gestos."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from lectura import datos

def paso(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

def pinta(foto,origen):
    from lectura import lee
    g,b=lee(origen/'lod0.glb')
    m=g['meshes'][0]['primitives'][0]
    uv=datos(g,b,m['attributes']['TEXCOORD_0'])
    q=np.load(origen/'raices.npz')
    p,t,n,w=q['p'],q['t'],q['n'],q['peso']
    x,y,z=p.T*1000
    u,v=uv.T
    ancho=foto.width
    r=np.random.default_rng(411)
    quien=origen.name.split('_')[-1]
    mujer=quien in ('Carmen','Lucia')
    color={'Mateo':(43,29,24),'Lucia':(88,58,39),'Carmen':(58,33,23),'Ramon':(51,46,44)}[quien]

    def base(peso,color,opacidad):
        mascara=Image.new('L',foto.size)
        trazo=ImageDraw.Draw(mascara)
        for tri in t[peso[t].max(1)>.02]:
            puntos=uv[tri]*ancho
            if np.ptp(puntos[:,0])<ancho*.15:
                trazo.polygon(puntos.ravel().tolist(),int(peso[tri].mean()*opacidad))
        capa=Image.new(foto.mode,foto.size,color)
        foto.paste(capa,mask=mascara.filter(ImageFilter.GaussianBlur(5)))

    def siembra(peso,cantidad):
        # Muestreo de área ponderado, con las coordenadas baricéntricas de la raíz.
        e=p[t]
        area=np.linalg.norm(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]),axis=1)
        prob=area*peso[t].mean(1)
        tri=t[r.choice(len(t),cantidad,p=prob/prob.sum())]
        bar=r.dirichlet([1,1,1],cantidad)
        return (uv[tri]*bar[:,:,None]).sum(1)*ancho,(p[tri]*bar[:,:,None]).sum(1)*1000

    def vello():
        # La interpolación por triángulos ensanchaba la línea del pelo en la
        # frente. Limitar el fondo de las raíces donde la malla tiene menos puntos.
        fondo=w.copy()
        if quien=='Carmen':
            fondo*=1-paso(59,38,abs(x))*paso(59,35,y)*paso(84,68,z)
        if quien=='Ramon':
            fondo*=1-paso(75,55,abs(x))*paso(54,24,y)*paso(77,59,z)
        base(fondo,color,235)
        raices,pos=siembra(w*(1-w)+.018*w,12000)
        trazo=ImageDraw.Draw(foto)
        for (i,j),(a,f,h) in zip(raices,pos):
            if quien=='Carmen' and h>35 and abs(a)<48 and f<50 and h<69-(a/54)**2*8:continue
            if quien=='Ramon' and abs(a)<61 and f<34 and h<60-(a/54)**2*6:continue
            tono=r.uniform(.65,1.35)
            sentido=np.sign(a)
            if h>40:dx,dy=(sentido if mujer else -.32),.58
            else:dx,dy=sentido*.4,-.92
            largo=r.uniform(2,12)
            trazo.line((i,j,i+dx*largo,j+dy*largo),tuple(int(k*tono) for k in color))

    def barba():
        # Patilla, mandíbula, bigote y mentón. Dejar libres los labios.
        a=np.abs(x)
        lab=(v>.451)&(v<.491)&(abs(u-.5)<.05)
        zl=np.median(z[lab])
        linea=zl+15+np.clip(y+10,0,65)*.63-5*np.exp(-((a-24)/10)**2)
        peso=paso(3,-4,z-linea)*paso(zl-54,zl-39,z)*paso(68,45,y)
        peso*=paso(0,5,np.maximum(a-30,abs(z-zl)-9))
        peso*=1-.8*(a<3)*(z>zl+8)
        peso*=paso(.55,-.05,n[:,1])
        peso*=1-((abs(u-.5)<.051)&(v>.448)&(v<.492)).astype(float)
        base(peso,(67,56,52),50)
        raices,pos=siembra(peso,11800)
        trazo=ImageDraw.Draw(foto)
        for (i,j),(a,f,h) in zip(raices,pos):
            if abs(i/ancho-.5)<.051 and .449<j/ancho<.49:continue
            bigote=h>zl+8 and abs(a)<34
            largo=r.uniform(1,4.6)
            dx=(np.sign(a)*.74 if bigote else -.004*a)+r.normal(0,.23)
            gris=r.random()<.19
            tono=r.integers(148,185) if gris else r.integers(42,95)
            trazo.line((i,j,i+dx*largo,j-largo*(.63 if bigote else 1)),(int(tono+9),int(tono),int(tono-3)))

    if quien=='Carmen':
        # Evitar que asome el sombreado de las raíces bajo la raya desplazada.
        piel=np.array(foto)
        a,b=np.ogrid[:ancho,:ancho]
        peso=paso(.714,.741,a/ancho)*paso(.80,.762,a/ancho)*paso(.078,.032,abs(b/ancho-.5))
        for canal in range(3):
            zona=piel[:,:,canal]
            tono=np.median(zona[int(.705*ancho):int(.718*ancho),int(.46*ancho):int(.54*ancho)])
            zona[:]=zona+.86*peso*np.maximum(0,tono-zona.astype(float))
        foto=Image.fromarray(piel)
    if quien=='Ramon':
        # El sombreado original de la patilla quedaba por debajo de las canas.
        pix=np.array(foto)
        a,b=np.ogrid[:ancho,:ancho]
        franja=paso(.68,.716,a/ancho)*paso(.082,.115,abs(b/ancho-.5))*paso(.182,.132,abs(b/ancho-.5))
        for canal,tono in enumerate((169,122,98)):
            zona=pix[:,:,canal]
            zona[:]=zona+.74*franja*np.maximum(0,tono-zona.astype(float))
        foto=Image.fromarray(pix)
    vello()
    if quien=='Ramon':barba()
    # Las coordenadas del atlas crecen hacia la frente. Las hebras siguen la
    # curva del arco incluso en los primeros milímetros junto a la nariz.
    pix=np.array(foto)
    y_,x_=np.ogrid[0:ancho,0:ancho]
    a=abs(x_/ancho-.5)
    ini,fin=int(.445*ancho),int(.498*ancho)
    rgb=pix[ini:fin,:,:3]
    mascara=paso(.054,.042,a)*paso(.021,.012,abs(y_[ini:fin]/ancho-.471))
    if mujer:
        rgb[:]=rgb*(1-mascara[:,:,None]*[.014,.055,.022])
    if quien=='Ramon':
        # Cada pliegue lleva sombra en la depresión y una luz en el borde.
        def surco(altura,peso,ancho_px):
            ini=max(0,int(np.min(altura)*ancho)-12)
            fin=min(ancho,int(np.max(altura)*ancho)+12)
            distancia=(y_[ini:fin]/ancho-altura)*ancho
            linea=np.exp(-(distancia/ancho_px)**2)-.45*np.exp(-((distancia+ancho_px*1.52)/ancho_px)**2)
            zona=pix[ini:fin,:,:3]
            zona[:]=np.clip(zona*(1-(peso*linea)[:,:,None]),0,255)
        for centro,amplitud in ((.300,.093),(.267,.106)):
            altura=centro+.005*np.sin(53*a)**2+.00055*np.sin(352*a+centro*600)
            surco(altura,.195*paso(amplitud,.018,a),1.85)
        for pendiente in (-.69,-.26,.19):
            altura=.632+pendiente*np.clip(a-.096,0,.026)+.00065*np.sin(280*a)
            surco(altura,.27*paso(.093,.099,a)*paso(.126,.102,a),1.64)
    foto=Image.fromarray(pix)
    color={'Mateo':(74,54,46),'Lucia':(106,74,53),'Carmen':(93,62,47),'Ramon':(82,69,60)}[quien]
    inicio,alto,arco,cola,grosor={
        'Lucia':(.024,.668,.0085,.013,.0043),
        'Carmen':(.026,.666,.010,.015,.0048),
        'Mateo':(.023,.667,.005,.009,.0059),
        'Ramon':(.025,.666,.006,.011,.0069)}[quien]
    for lado in (-1,1):
        def camino(t,desvio):
            v=alto+arco*paso(.04,.66,t)-cola*paso(.65,1.05,t)
            mitad=grosor*(.82+.18*np.sin(t*np.pi))*(1-.82*paso(.61,1,t))
            return (ancho*(.5+lado*(inicio+(.115-inicio)*t)),ancho*(v+mitad*desvio))
        fondo=Image.new('L',foto.size)
        trazo=ImageDraw.Draw(fondo)
        for s in np.linspace(0,1,190):
            trazo.line([camino(s,-.9),camino(s,.9)],int(138*paso(0,.13,s)*paso(1,.82,s)),2)
        foto.paste(Image.new(foto.mode,foto.size,color),mask=fondo.filter(ImageFilter.GaussianBlur(2.4)))
        trazo=ImageDraw.Draw(foto)
        for _ in range(225 if mujer else 320):
            s=r.uniform(-.012,.936)
            y=r.uniform(-1,1)*(.51+.49*paso(-.015,.09,s))
            largo=r.uniform(.054,.155)*(1-.5*s)
            tono=r.uniform(.77,1.27)+.67*paso(.17,-.01,s)
            puntos=[camino(min(1,s+t*largo),y*(1-.48*t)+.21*np.sin(t*np.pi)) for t in (0,.33,.66,1)]
            trazo.line(puntos,tuple(int(k*tono) for k in color))
    return foto

def relieve(foto,origen):
    # Limitar los picos del mapa de normales en el pliegue superior.
    p=np.array(foto)
    n=foto.width
    i,j=int(n*.632),int(n*.681)
    y,x=np.ogrid[i:j,0:n]
    a=abs(x/n-.5)
    peso=paso(.04,.055,a)*paso(.107,.088,a)*paso(.636,.647,y/n)*paso(.678,.666,y/n)
    zona=p[i:j,:,:3]
    zona[:]=zona+.70*peso[:,:,None]*([128,128,255]-zona)
    if origen.name.endswith('Ramon'):
        # Depresiones suaves en el mapa tangente. La pendiente se suma al
        # relieve de la piel y responde a la dirección de la luz.
        i,j=int(n*.43),int(n*.76)
        l,r=int(n*.412),int(n*.588)
        y,x=np.ogrid[i:j,l:r]
        a=abs(x/n-.5)
        v=y/n
        altura=np.zeros((j-i,r-l))
        for centro,amplitud in ((.703,.06),(.718,.069),(.730,.055)):
            eje=centro+.005*np.sin(53*a)**2+.00046*np.sin(352*a+centro*600)
            altura-=.74*paso(amplitud,.018,a)*np.exp(-((v-eje)/.0031)**2)
        s=(.533-v)/.083
        d=a-(.027+.034*s-.010*s**2)
        altura-=1.62*paso(0,.29,s)*paso(1,.70,s)*np.exp(-(d/.0064)**2)
        dy,dx=np.gradient(altura)
        zona=p[i:j,l:r,:3]
        normal=zona.astype(float)/127.5-1
        normal[:,:,0]-=dx
        normal[:,:,1]-=dy
        normal/=np.maximum(1e-8,np.linalg.norm(normal,axis=2,keepdims=True))
        activo=abs(dx)+abs(dy)>.0005
        zona[activo]=np.rint((normal[activo]+1)*127.5)
    return Image.fromarray(p)

def mate(foto):
    """Reducir la reflexión de las cejas y del borde palpebral."""
    p=np.array(foto)
    n=foto.width
    i,j=int(n*.55),int(n*.71)
    y,x=np.ogrid[i:j,0:n]
    a=abs(x/n-.5)
    mascara=paso(.019,.043,a)*paso(.133,.102,a)*paso(.565,.605,y/n)*paso(.70,.685,y/n)
    zona=p[i:j]
    zona[:,:,1]=np.maximum(zona[:,:,1],mascara*226)
    zona[:,:,0]=np.maximum(zona[:,:,0],mascara*226*paso(.614,.601,y/n))
    luz=paso(.032,.050,a)*paso(.113,.087,a)*paso(.552,.580,y/n)*paso(.615,.605,y/n)
    zona[:,:,0]=np.maximum(zona[:,:,0],luz*249)
    return Image.fromarray(p)
