"""Escudo UIP en ejes locales de glTF. El origen permanece en el asa."""
import numpy as np
from math import pi
ALTO,ANCHO,RADIO=1.070,.310,.042
CENTRO=-.134
EJE=-.076

def unidad(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True)

def geometria(tam):
    # La pared se curva hacia el agente en los extremos. Compensar el canto.
    n,lados,vueltas={512:(2,3,5),1024:(3,4,6),2048:(5,5,8),4096:(8,7,12)}[tam]
    r=.003
    a=ANCHO/2-r
    h=ALTO/2-r
    radio=RADIO-r
    t=np.linspace(0,pi/2,n+1)
    derecha=a-radio+radio*np.sin(t)
    z=np.r_[-derecha[::-1],np.linspace(-derecha[0],derecha[0],2*n+1)[1:-1],derecha]
    y=h-radio+np.sqrt(np.maximum(0,radio**2-np.maximum(0,abs(z)-a+radio)**2))
    def fondo(z):return .150-.022*(z/a)**2
    def franja(z,base,tope,extra=0,signo=1):
        m=len(z)
        v=np.stack([np.repeat(fondo(z)+extra,2),np.stack([base+0*z,tope+0*z],1).ravel(),np.repeat(z+EJE,2)],1)
        normal=unidad(np.stack([np.ones(m),z*0,.044*z/a**2],1)).repeat(2,0)*signo
        uv=np.stack([np.repeat(.5-z/(2*a),2),np.tile([1,0],m)],1)
        f=(2*np.arange(m-1)[:,None]+[0,1,2,2,1,3]).reshape(-1,3)
        return v,normal,uv,f if signo==1 else f[:,::-1]
    def junta(*piezas):
        k=0
        caras=[]
        for v,_,_,f in piezas:
            caras.append(f+k)
            k+=len(v)
        return (*[np.vstack(x) for x in list(zip(*piezas))[:3]],np.vstack(caras))
    tabla=franja(z,CENTRO-y,CENTRO+y)
    # Tubo continuo, sin costura al cerrar ni caras interiores en las esquinas.
    p=np.vstack([tabla[0][::2],tabla[0][1::2][::-1]])
    tangente=unidad(unidad(np.roll(p,-1,0)-p)+unidad(p-np.roll(p,1,0)))
    normal=unidad(np.cross(tangente,[1,0,0]))
    b=np.cross(tangente,normal)
    u=2*pi*np.arange(lados)/lados
    N=(normal[:,None]*np.cos(u)[:,None]+b[:,None]*np.sin(u)[:,None])
    v=(p[:,None]+r*N).reshape(-1,3)
    for eje,centro,medida in [(1,CENTRO,ALTO),(2,EJE,ANCHO)]:
        v[:,eje]=centro+medida*((v[:,eje]-v[:,eje].min())/np.ptp(v[:,eje])-.5)
    i=np.arange(len(v)).reshape(len(p),lados)
    j=np.roll(i,-1,1)
    k=np.roll(i,-1,0)
    f=np.stack([i,j,k,j,np.roll(k,-1,1),k],2).reshape(-1,3)
    canto=(v,N.reshape(-1,3),v[:,1:],f)
    # Vinilo de 3,2 a 1 sobre el fondo oscuro de la banda, sin deformar la tipografía.
    z=np.linspace(-a,a,2*n+1)
    cy=CENTRO+.125
    alto=np.hypot(np.diff(z),np.diff(fondo(z))).sum()/3.2
    letras=franja(z,cy-alto/2,cy+alto/2,.0025)
    banda=junta(franja(z,cy-.080,cy+.080,.001),franja(z,cy-.080,cy+.080,-.002,-1))
    # Dos pletinas interiores enlazan los anclajes con la curvatura del tablero.
    for centro in (0,-.115):
        z=np.array([centro-.024,centro+.024])-EJE
        cara=franja(z,-.113,.119,-.002)
        dorso=franja(z,-.113,.119,-.025,-1)
        puntos=np.vstack([cara[0],dorso[0]])
        f=np.array([[0,2,6,4],[2,3,7,6],[3,1,5,7],[1,0,4,5]])
        contorno=puntos[f]
        normales=unidad(np.cross(contorno[:,1]-contorno[:,0],contorno[:,2]-contorno[:,0]))
        lados_caja=(contorno.reshape(-1,3),normales.repeat(4,0),contorno.reshape(-1,3)[:,1:],
                    (np.arange(4)[:,None]*4+[0,1,2,0,2,3]).reshape(-1,3))
        banda=junta(banda,cara,dorso,lados_caja)
    def remache(z,y,x,r):
        angulo=2*pi*np.arange(vueltas)/vueltas
        e=np.stack([angulo*0,np.cos(angulo),np.sin(angulo)],1)
        v=np.vstack([e*r+[-.010,0,0],e*r,[.003,0,0]])+[x,y,z]
        normal=np.vstack([e,unidad(e+[.6,0,0]),[1,0,0]])
        i=np.arange(vueltas)
        j=(i+1)%vueltas
        f=np.stack([i,j,i+vueltas,j,j+vueltas,i+vueltas,i+vueltas,j+vueltas,i*0+2*vueltas],1).reshape(-1,3)
        return v,normal,v[:,1:],f
    tornillos=[remache(EJE+s*.096,CENTRO+dy,fondo(.096)+.004,.008)
               for s in (-1,1) for dy in (.330,-.035,-.263)]
    for s in (-1,1):
        tornillos.extend([remache(0,s*.09,.153,.007),remache(-.115,.002+s*.098,.156,.008)])
    return dict(tablero=tabla,canto=canto,acero=junta(*tornillos),policia=letras,nylon=banda)
