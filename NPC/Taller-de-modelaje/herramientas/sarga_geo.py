"""Intervención. Paños en reposo, con ejes propios en cada segmento."""
import numpy as np
from anat import paso
from fichero import ficha

def ligera(P,E,niv,simplifica):
    from ligera_uip import aligera,reserva_cabello
    i=int(niv[-1])
    # Reservar el relieve de la ropa y los bordes de las piezas desmontables.
    def reducir(z,n):
        if z['n'] in ('polo','pantalon','chaleco') and i<2 and not (ficha.barba and i==0 and z["n"]=="pantalon"):return z
        return simplifica(z,n)
    P=aligera(P,E,niv,reducir)
    limites={'casco':(5000,2540,1170),'chaleco':(8090,3170,1200),
             'gafas':(690,344,154),'pasamontañas':(2730,1480,826),
             'guantes':(5010,2360,920),'cinturon':(740,420,170),
             'puno':(240,130,62),'grilletes':(330,186,72),
             'rodilleras':(2130,1150,497),'cargo':(1160,640,208),
             'radio':(385,221,94),'cuello':(201,120,58),
             'bota_cuero':(2900,1390,492),'parche':(128,78,40)}
    for nombre,L in limites.items():
        partes=[z for z in P if z['n']==nombre and z['mat'] not in ('policia','unidad')]
        cuentas=[sum(len(c)-2 for c in z['f']) for z in partes]
        if sum(cuentas)<=L[i]:continue
        for z,n in zip(partes,cuentas):
            z.update(simplifica(z,max(6,round(n*L[i]/sum(cuentas)))))
    reserva_cabello(P,niv)
    print('Cuenta previa GEO',sum(len(f)-2 for z in P for f in z['f']))
    return P

def arrugas(h,d,puntos,semilla):
    """Pliegues oblicuos de distinta longitud que se extinguen alrededor del miembro."""
    r=np.random.default_rng(semilla)
    a=np.arctan2(d[:,0],-d[:,1])
    pl=h*0
    for centro,ancho,n,altura in puntos:
        for i in range(n):
            t=a-r.uniform(-np.pi,np.pi)
            fase=r.uniform(-1,1)
            z=h-centro-r.uniform(-ancho,ancho)+r.uniform(.012,.049)*np.sin(t+fase)+.006*np.cos(3*t+fase)
            x=z/r.uniform(.008,.021)
            pl+=altura*r.uniform(.65,1.2)*np.exp(1.34*(np.cos(t)-1))*(np.exp(-x*x)-.87*np.exp(-((x-1.42)/.76)**2))
    return .011*np.tanh(pl/.011)

def pliegues(P,q):
    for z in P:
        if z['n'] not in ('polo','pantalon'):continue
        v=z['v']
        manga=z['n']=='polo'
        col=np.full(len(v),.77)
        for g,delta in [(-1,0),(1,23)]:
            j=delta+(11 if manga else 6)
            B,K,M=q[j:j+3]
            i=(v[:,0]*g>0)&(v[:,2]<B[2]+.03)
            if manga:i&=z['w'][:,j:j+3].sum(1)>.38
            h=v[i,2]
            eje=np.stack([np.interp(h,[M[2],K[2],B[2]],[M[l],K[l],B[l]]) for l in (0,1)],1)
            d=v[i,:2]-eje
            R=np.maximum(.001,np.linalg.norm(d,axis=1))
            a=np.arctan2(g*d[:,0],-d[:,1])
            if manga:
                zonas=[(K[2],.079,17,.008),(B[2]-.079,.058,10,.006),(M[2]+.078,.055,12,.006)]
                k=paso(B[2]+.018,B[2]-.074,h)*paso(M[2]+.005,M[2]+.05,h)
                radio=R+k*(.003+.001*np.cos(5*a+19*h))
            else:
                zonas=[(B[2]-.045,.081,15,.008),(K[2],.105,21,.009),(.24,.061,14,.008),(K[2]+.18,.042,6,.006)]
                k=paso(B[2]+.03,B[2]-.06,h)
                base=np.interp(h,[.145,.173,.208,.253,.34,K[2],K[2]+.16,B[2]],[.05,.064,.071,.061,.063,.068,.084,.11])
                radio=R+k*(.84*(base-R)+.0027*np.sin(4*a+11*h))
                v[i,2]+=paso(.25,.152,h)*(.021+.006*np.sin(a*3+g))
            pl=arrugas(h,d,zonas,374+j)*k*(.59 if manga else .72)
            v[i,:2]=eje+d*((radio+pl)/R)[:,None]
            costura=np.exp(-((a-1.55-.085*np.sin(h*21))/.064)**2)
            col[i]=np.clip(.76+pl*23+.15*costura,.37,1)
        z['col']=np.repeat(col[:,None],3,1)
        z['NV']=None

def bolsillo(C,g,j,R,alto,pieza,hilo,alta,manga):
    # Fuelle curvo, solapa superpuesta y costura exterior sobre el mismo patrón.
    for tapa in (False,True):
        a=np.linspace(-.81,.81,8 if alta else 5)[:,None]
        b=np.linspace(.21,.56,3)[None,:] if tapa else np.linspace(-.5,.48,5)[None,:]
        h=alto*b-.007*abs(a)**4
        ang=a+(1.46 if manga else 1.08)
        radio=R+.008*tapa+.006*(1-(a/.82)**4)+.002*np.cos(6*b)+.001*np.cos(8*a+4*b)-.009*(abs(a)/.81)**4
        Q=C+np.stack([g*(radio*np.sin(ang)-(.21 if manga else -.035)*h),-radio*np.cos(ang),h],2)
        from uniforme import lamina
        pieza('cargo',*lamina(Q,.004,False,g),'boscoso',j)
        if alta:
            borde=np.vstack([Q[0,::-1],Q[1:,0],Q[-1,1:]])
            direccion=borde-C
            direccion[:,2]=0
            borde+=.0046*direccion/np.linalg.norm(direccion,axis=1)[:,None]
            hilo('cargo',borde,.0013,'roce',j,4)
        if manga and g==1 and not tapa:
            # La bandera va cosida a la cara del bolsillo, por debajo de la tapeta.
            a=np.linspace(-.44,.44,7 if alta else 4)[:,None]
            for z0,z1,m in [(-.039,-.027,'rojo'),(-.027,-.003,'amarillo'),(-.003,.009,'rojo')]:
                h=np.array([[z0,z1]])+0*a
                radio=R+.015-.01*abs(a)**2
                Q=C+np.stack([radio*np.sin(a+1.46)-.21*h,-radio*np.cos(a+1.46)+0*h,h],2)
                pieza('parche',*lamina(Q,.0015),m,j)

def cazoleta(T,j,pieza,alta):
    n=24 if alta else 12
    a=np.arange(n)*np.pi*2/n
    for m,w,h,desfase in [('nylon',.066,.081,.072),('placas',.055,.065,.081)]:
        arcos=[]
        for r,d in [(.04,.023),(.59,.017),(.83,.009),(.89,.004),(.96,.006),(1,-.002),(.98,-.013)]:
            arcos.append(T+np.stack([w*r*np.sin(a),-desfase-d+.012*(r*np.sin(a))**2,h*r*np.cos(a)],1))
        f=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(6) for i in range(n)]
        f.append(tuple(range(n-1,-1,-1)))
        pieza('rodilleras',np.vstack(arcos),f,m,j)
