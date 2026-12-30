"""Remates de la camisa y el lino sobre el patrón simulado ya articulado."""
from plaza_ropa import *
from exporta import normales_suaves

def camisa_remangada(P,tela,largo,holgura,color):
    """Pie y vuelta de una pieza, con abertura solo delante. Largo y holgura en metros."""
    prenda=next(z for z in P if z['n']=='polo')
    S=Sup(prenda['v'],prenda['f'])
    bordes=lazos(prenda['v'],prenda['f'])
    cuello=max(bordes,key=lambda i:prenda['v'][i,2].mean())
    c=alisa_lazo(remuestrea(prenda['v'][cuello],96),2)
    a=np.arctan2(c[:,0],-c[:,1]+c[:,1].mean())%(2*pi)
    # Sustituir solo las dos palas antiguas y su pespunte. Conservar tapeta y botones.
    P[:]=[z for z in P if not (z['n']=='ribete' and z['v'][:,2].max()>c[:,2].max()-.036 and z['v'][:,2].min()<c[:,2].min()-.018)]
    filas=[]
    for t in np.linspace(.36,2*pi-.36,73):
        p=np.array([np.interp(t,a,h,period=2*pi) for h in c.T])
        d=np.array([np.sin(t),-np.cos(t),0])
        punta=paso(1.27,.36,min(t,2*pi-t))
        pie=p+holgura*d
        alto=pie+[0,0,.009]
        canto=alto+.006*d+[0,0,.002]
        b=pie+d*largo+[np.sign(d[0])*.041*punta,-.022*punta,-.018-.010*punta]
        if d[1]<-.23:b[1]=min(b[1],curva(S,b[0],b[2])[1]-.004)
        filas.append([p-[0,0,.003],alto,canto,.5*(canto+b)+.002*d,b])
    inicio=len(piezas)
    paño('ribete',np.array(filas),.0016,'punto')
    cordon('ribete',[f[-1] for f in filas],.00082,'canalé')
    nuevas=piezas[inicio:]
    del piezas[inicio:]
    hereda([(prenda,nuevas)])
    for z in nuevas:
        z['NV']=normales_suaves(z)
        z['D']=None
    P.extend(nuevas)
    TAB['punto']=(color,.93,0,'fibra',tela,.41)

def barba(P,E):
    for z in P:
        if z['n']!='barba':continue
        v=z['v'].reshape(-1,3,3)
        raiz=v[:,:2].mean(1)
        x,y,h=(raiz-[0,0,E['oz']]).T
        zona=paso(.044,.023,abs(x))*paso(-.047,-.058,h)*paso(-.143,-.115,h)
        v[:,:2]=raiz[:,None]+(v[:,:2]-raiz[:,None])*(1.06+.34*zona[:,None,None])
        v[:,2]=raiz+(v[:,2]-raiz)*(1+.17*zona[:,None])

def remata(P,E,modo):
    if ella:
        from plaza_lino import lino
        lino(P,E,modo)
    else:
        barba(P,E)
        if modo!='cuerpo':camisa_remangada(P,**ficha.camisa_calle)
    for m in ['cuerpo','cabeza','piernas']:
        if m in TAB:TAB[m]=((1.,.924,.85),*TAB[m][1:])
