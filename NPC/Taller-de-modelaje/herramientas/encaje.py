"""Ajuste continuo de secciones y relieves, también en los auxiliares de ojos."""
from anat import OJOS,paso,np
def ajusta(v,f):
    o=v[OJOS['l'],2].mean()
    x,y,z=(v-[0,0,o]).T*1000
    a,b,c=np.array(f.ajustes).T
    cara=paso(0,-95,y)
    v[:,2]+=np.interp(z,a,b)*(.45+.55*cara)*.001
    v[:,0]*=1+(np.interp(z,a,c)-1)*paso(82,60,abs(x))
    v[:,0]*=1+cara*((f.nariz-1)*np.exp(-((z+37)/15)**2-(x/23)**4)+(f.boca-1)*np.exp(-((z+61)/12)**2-(x/37)**4))
    for centro,radios,d in f.relieve:
        peso=np.exp(-np.sum(((np.stack([abs(x),y,z],1)-centro)/radios)**2,axis=1))
        v+=peso[:,None]*np.array(d)*.001*[1,1,1]*np.stack([np.sign(x),np.ones_like(x),np.ones_like(x)],1)
    if hasattr(f,'puente_lateral'):puente_lateral(v,x,y,z,f.puente_lateral)
    if not hasattr(f,'contorno'):return
    a=abs(x)
    borde=np.interp(z,[-165,-110,-91,-78,-55,-28,-12,4,26,80],f.contorno)
    v[:,0]+=np.sign(x)*.001*(borde*paso(41,67,a)+(f.pupila-1)*a*paso(53,38,a)*paso(-105,-131,y)*np.exp(-(z/19)**4))
    # Hélix y lóbulo. Mantener la unión con la mandíbula.
    escala,sube,pliega=f.oreja
    zona=paso(57,72,a)*paso(-78,-58,y)*paso(-9,-25,y)*paso(38,14,z)*paso(-79,-51,z)
    v[:,2]+=zona*((z+10)*(escala-1)+sube)*.001
    v[:,0]-=np.sign(x)*zona*pliega*.001
    # Redondear el lóbulo sin aplastar la concha.
    v[:,0]-=.004*np.sign(x)*zona*paso(-32,-52,z)*paso(62,78,a)
    if hasattr(f,"cuello"):
        # Afinar el cuello por detrás del mentón sin deformar la comisura.
        cuello=paso(-63,-118,z)*paso(-243,-162,z)*paso(139,76,a)*paso(-143,-100,y)
        v[:,0]*=1+(f.cuello[0]-1)*cuello
        v[:,1]+=(y+42)*.001*(f.cuello[1]-1)*cuello
    if getattr(f,"lobulo",False):
        from cuerpo import alisa,vecinos,FC
        zona=paso(59,73,a)*paso(-76,-50,y)*paso(-18,-35,z)*paso(-72,-55,z)
        v+=(alisa(v,vecinos(FC,len(v)),6,.52)-v)*zona[:,None]
        v[:,2]+=zona*.0018
    if hasattr(f,"caida_parpado"):mirada_geo(v,f)
    dx,dz=f.percha
    hombro=paso(62,157,a)*paso(-515,-250,z)*paso(-105,-182,z)
    v[:,2]+=dz*hombro*.001
    # Transición del trapecio a las clavículas elevadas.
    v[:,2]+=.009*np.exp(-((a-83)/41)**2-((z+204)/52)**2-((y+20)/80)**2)
    v[:,0]+=np.sign(x)*dx*paso(70,167,a)*paso(-930,-360,z)*paso(-110,-196,z)*.001

def extremidades(v,p):
    """Relieve definido en reposo a partir de las articulaciones de cada talla."""
    from cuerpo import normales,FC,W,u
    n=normales(v,FC)
    relieve=np.zeros(len(v))
    for k in (0,23):
        eje=u(np.cross(p[17+k]-p[26+k],p[12+k]-p[13+k]))*(1 if k==0 else -1)
        transversal=u(p[17+k]-p[26+k]); tramo=v-p[13+k]
        influencia=W[:,13+k:29+k].sum(1)*paso(.012,.065,np.linalg.norm(tramo,axis=1))
        v+=transversal*((tramo@transversal)*.105*influencia)[:,None]
        dorso=paso(.18,.75,n@eje)
        for i in [17,20,23,26]:
            a=p[13+k];b=p[i+k]
            t=np.clip((v-a)@(b-a)/sum((b-a)**2),0,1)
            d=v-a-t[:,None]*(b-a)
            lat=d@u(np.cross(eje,b-a))
            relieve+=dorso*np.exp(-(lat/.0046)**2)*np.sin(t*np.pi)*.00135*(np.linalg.norm(d,axis=1)<.031)
            for j in (0,1,2):
                centro=p[i+k+j]+eje*(.012 if j==0 else .008)
                relieve+=dorso*.0017*np.exp(-np.sum((v-centro)**2,axis=1)/.011**2)
            # Anchura de la falange distal y ensanchamiento en cada articulación.
            for j in (1,2):
                eje_dedo=u(p[i+k+j]-p[i+k+j-1])
                radio=v-p[i+k+j]
                axial=radio@eje_dedo
                lateral=u(np.cross(eje_dedo,eje))
                ancho=radio@lateral
                influencia=W[:,i+k+j-1:i+k+j+1].sum(1)
                curva=np.exp(-(axial/.009)**2)*.08
                if j==2:curva+=.14*paso(-.003,.009,axial)
                v+=lateral*(ancho*curva*influencia)[:,None]
        relieve+=.003*W[:,11+k]*W[:,12+k]*4*paso(-.6,.6,n[:,1])
    for lado in [-1,1]:
        dx,y,z=(v-[lado*abs(p[7,0]),p[7,1],p[7,2]]).T
        rotula=np.exp(-(dx/.034)**2-(z/.032)**2)
        vasto=np.exp(-((lado*dx+.033)/.032)**2-((z-.084)/.057)**2)
        relieve+=paso(.01,-.044,y)*(.005*rotula+.0045*vasto-.002*np.exp(-((z+.038)/.014)**2-(dx/.045)**2))
        # Gemelos diferenciados y cresta tibial entre rodilla y tobillo.
        largo=p[7,2]-p[8,2]
        t=-z/largo
        lateral=lado*dx-(abs(p[8,0])-abs(p[7,0]))*t
        gemelo=np.exp(-((lateral+.026)/.035)**2-((t-.35)/.18)**2)+.84*np.exp(-((lateral-.033)/.032)**2-((t-.29)/.17)**2)
        relieve+=.009*gemelo*paso(-.036,.025,y)
        relieve+=.003*paso(-.008,-.036,y)*np.exp(-((lateral+.005)/.013)**2-((t-.45)/.31)**2)
        relieve-=.003*np.exp(-(dx/.055)**2-((z+.048)/.021)**2)
    v+=n*relieve[:,None]
    from fichero import ficha
    if hasattr(ficha,"deltoides"):
        for k in (11,34):
            eje=u(p[k+1]-p[k])
            tramo=v-p[k]
            t=tramo@eje
            radial=tramo-eje*t[:,None]
            lado=paso(.118,.17,abs(v[:,0]))*(v[:,0]*p[k,0]>0)
            peso=lado*paso(-.065,.001,t)*paso(.265,.088,t)
            v-=radial*(peso*ficha.deltoides)[:,None]

def torax(v,p,ficha):
    """Relieve sobre HM08, una vez determinadas las articulaciones de reposo."""
    from cuerpo import W,u
    pecho,abdomen,cintura,brazo=np.asarray(ficha.torax)*.001
    x,y,z=v.T
    ancho=abs(x)
    tramo=(p[11,2]-z)/(p[11,2]-p[0,2]-.082)
    tronco=paso(.28,.92,W[:,:4].sum(1))*paso(.03,.24,tramo)*paso(1.05,.83,tramo)
    # Interpolar la caja torácica con una parte plana sobre el esternón.
    profundidad=np.interp(tramo,[.08,.24,.35,.60,.83,1],[pecho-.017,pecho,pecho-.001,abdomen+.002,abdomen,abdomen])
    radio=.90*abs(p[11,0])
    lateral=np.minimum(ancho/radio,1)
    destino=-profundidad+.038*lateral**2+.019*lateral**6
    frente=tronco*paso(-.048,-.119,y)*paso(1.0,.62,lateral)
    y+=frente*(destino-y)*.89
    x+=np.sign(x)*cintura*tronco*paso(.035,.112,ancho)*paso(.30,.66,tramo)
    if brazo:
        for i in (11,34):
            for j in (i,i+1):
                eje=p[j+1]-p[j]
                t=(v-p[j])@eje/(eje@eje)
                radial=v-p[j]-t[:,None]*eje
                k=paso(.15,.80,W[:,j])*paso(.02,.30,t)*paso(1,.70,t)
                v+=u(radial)*(k*brazo*(1 if i==j else .88))[:,None]
    if getattr(ficha,'dorsal',0):
        # Apoyo escapular de Bruno en el patrón HM08. Los ejes p y el pectoral no se mueven.
        a=abs(x)
        h=p[11,2]-z
        dorso=paso(-.065,.047,y)
        lado=paso(.080,.174,a)
        tronco=paso(.92,.24,W[:,11]+W[:,34])*paso(.25,.189,a)
        dorsal=paso(-.07,.108,h)*paso(.38,.115,h)
        redondo=np.exp(-((a-.163)/.067)**2-((h-.078)/.080)**2)
        escapula=np.exp(-(np.maximum(a-.112,0)/.09)**2-((h-.068)/.131)**2)
        trapecio=np.exp(-((a-.102)/.054)**2-((h+.029)/.059)**2)
        k=ficha.dorsal*tronco*paso(-.115,-.060,h)*paso(.42,.33,h)
        x+=k*np.sign(x)*(.009*dorsal*lado*(.52+.48*dorso)+.005*redondo*dorso)
        y+=k*dorso*(paso(-.063,.041,h)*(.019*escapula+.006*redondo+.007*dorsal)+.006*trapecio)

def mirada_geo(v,f):
    from cuerpo import FC
    i=np.unique(FC)
    for indices in OJOS.values():
        u,_,o=v[indices].mean(0)
        x,y,z=(v[i]-[u,0,o]).T*1000
        zona=paso(16,6,abs(x))*paso(-98,-119,y)
        superior=paso(-2,3,z)*paso(16,6,z)
        inferior=paso(0,-4,z)*paso(-12,-5,z)
        v[i,2]+=.001*zona*(.45*inferior-f.caida_parpado*superior)
        v[i,1]-=.001*zona*(.91*superior+.58*inferior-.42*np.exp(-((z-10)/1.7)**2)+.55*np.exp(-((z+10)/3)**2))

def pestanas_geo(p,v,f):
    z=p[:,2]-v[OJOS['l'],2].mean()
    centro=paso(.017,.005,abs(abs(p[:,0])-.03))
    p[:,1]-=.00145*centro+.00035
    p[:,2]-=.001*centro*paso(-.003,.003,z)*f.caida_parpado*.67
    p[:,2]+=.42*np.maximum(0,-z-.004)-.32*np.maximum(0,z-.005)
    if f.barba:p[:,2]-=.55*np.maximum(0,z-.003)
    p[:,0]-=.35*np.sign(p[:,0])*np.maximum(0,abs(p[:,0])-.044)

def puente_lateral(v,x,y,z,desvio):
    """Desviación del caballete que vuelve al eje por encima del filtrum."""
    v[:,0]+=desvio*np.exp(-((z+24)/17)**2-(x/15)**2)*paso(-118,-151,y)
