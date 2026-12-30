"""Trayectoria propia del modelo. Coordenadas de taller en metros, +Z arriba."""
from gesto import np,rot,slerp,suav,marco_mano,brazo,RELAJA

def trayectoria(E,local):
    q0=E['q'];Q0=E['Q'];p=E['p']
    origen=E['sitio_funda'];inicial=E['giro_funda']
    largo=np.linalg.norm(p[20]-p[13])
    # La mano se coloca respecto al lomo de la empuñadura. El índice queda extendido.
    mano=marco_mano(E,0,[0,-.84,-.543],[0,-.543,.84])
    apoyo=np.array([-.030,-.019+.84*largo,-.009+.543*largo])
    cierre=np.array([[27,16,16],[8,9,5],[49,73,43],[52,77,43],[56,81,39]])
    tiempos=np.arange(253)/60
    pesos=np.zeros((len(tiempos),17))
    giros=[];arma=[]
    for i,tiempo in enumerate(tiempos):
        t=min(tiempo,4.2-tiempo)
        sube=lambda a,b:suav((t-a)/(b-a))
        prepara=sube(0,.63);asienta=sube(.43,.86)
        extrae=sube(.92,1.41);adelanta=sube(1.26,1.98)
        toma=sube(.95,1.19)
        R=slerp(inicial@rot([1,0,0],-24*sube(1.11,1.44)),rot([1,0,0],-45),adelanta)
        salida=origen+inicial[:,2]*.158+[-.108,0,0]
        centro=origen+(salida-origen)*extrae
        centro+=(np.array([q0[11,0]-.024,-.391,q0[0,2]+.165])-salida)*adelanta
        centro[0]-=.036*np.sin(np.pi*adelanta)
        arma.append((centro,R))
        Q=Q0.copy();q=q0.copy()
        arriba=origen+inicial@apoyo+[-.075,.007,.063]
        destino=centro+R@apoyo
        W=q0[13]+prepara*(arriba-q0[13])+asienta*(destino-arriba)
        W[0]-=.048*np.sin(np.pi*prepara)
        W+=np.array([-.012,-.009,0])*asienta*(1-toma)
        H=slerp(Q0[13],R@mano,sube(.12,.77))
        dedos=np.array(RELAJA[0])*(1-toma)+cierre*toma
        brazo(E,Q,q,0,-1,W,H,sube(0,.52),dedos,np.array([-.64,.93,.52-.86*adelanta]))
        if t<.24:
            for j in range(11,29):Q[j]=slerp(Q0[j],Q[j],sube(0,.24))
        Q[5]=rot([1,0,0],4.5*(sube(.03,.46)-sube(.86,1.51)))@Q0[5]
        pesos[i,1]=.18*prepara
        giros.append(local(Q))
    return (tiempos,giros,pesos),arma
