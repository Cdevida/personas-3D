from cuerpo import *
def deportiva(x,q,añade):
    # Cortes sobre la superficie de apoyo. Las dos prendas son mallas opacas independientes.
    h=ficha.altura
    c=x[FC].mean(1)
    brazo=W[:,[*range(11,29),*range(34,52)]].sum(1)[FC].mean(1)
    a=np.abs(c[:,0])/abs(q[11,0])
    z=(c[:,2]-q[11,2])/h
    cuello=np.where(c[:,1]<q[4,1],-.019,-.002)+.08*(a/.48)**2
    talle=q[0,2]+.051*h+.069*getattr(ficha,"madura",0)
    if getattr(ficha,"maduro",0):talle+=.103*ficha.maduro
    base=(brazo<.42)&(c[:,2]>q[0,2]-.16*h)
    top=base&(c[:,2]>talle-.047)&(z<cuello)&((a<.91)|(z<-.054))&(z<.07)
    corto=base&(c[:,2]<talle)&(c[:,2]>q[0,2]-.135*h)
    for nombre,m,color in [('tirantes',top,(.045,.088,.12)),('corto',corto,(.019,.032,.052))]:
        i,f=recorta(FC[m])
        t=x[i].copy()
        e=vecinos(f,len(i));n=normales(x,FC)[i]
        t+=n*(.0025 if nombre=='tirantes' else .016)
        for _ in range(12):
            t=alisa(t,e,1,.40)
            t+=n*np.maximum(0,(.0025 if nombre=="tirantes" else .017)-((t-x[i])*n).sum(1))[:,None]
        if nombre=="tirantes":
            k=(abs(t[:,0])<.13)& (t[:,1]<-.066)&(t[:,2]<q[11,2]-.035)
            t[k,1]-=.009
            for _ in range(25):t[k,1]=alisa(t,e,1,.55)[k,1]
        borde=np.unique(bordes(f))
        if nombre=="corto":t[borde,2]=np.where(t[borde,2]>q[0,2],talle,q[0,2]-.135*h)
        else:
            for _ in range(8):t[borde]=alisa(t,bordes(f),1,.48)[borde]
            k=t[:,2]>q[11,2]-.07
            h0,nn,_=Sup(x,fs).cerca(t[k]);t[k]=h0+nn*.002
            t[borde[t[borde,2]<talle+.03],2]=talle-.047
            from liso import liso
            t=liso(t,f,altura=q[11,2]-.11)
            k=t[:,2]<q[11,2]-.07
            t[k,0]*=1.025
            t[k,1]+=np.sign(t[k,1]+.018)*.005
            t[:,2]-=.008*paso(talle+.03,talle,t[:,2])
        if hasattr(ficha,"ceja_foto") and nombre=="tirantes":
            # Recoger el bajo dentro de la cinturilla del pantalón de estudio.
            t[:,1]-=np.sign(t[:,1]+.018)*.014*paso(talle+.037,talle-.009,t[:,2])
        if getattr(ficha,"maduro",0) or getattr(ficha,"madura",0):
            from nispero import cintura
            cintura(t,x,i,talle,nombre)
        añade(nombre,t,f,W[i])
    return base&(c[:,2]<q[11,2]-.119)&(c[:,2]>q[0,2]-.11*h)
