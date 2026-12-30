"""Falda de tablas en una sola pieza. El patrón liso cae antes de abrir las tablas."""
from civil_ropa import *
from cuerpo import FC,UVc,W,recorta
import ropa as tela
import os

def reparto(v,q):
    x,y,h=v.T
    pierna=paso(q[0,2]+.025,q[6,2]-.176,h)
    izquierda=paso(-.063,.063,x)
    w=np.zeros((len(v),54))
    w[:,0]=1-pierna
    w[:,6]=pierna*(1-izquierda)
    w[:,29]=pierna*izquierda
    # La vuelta posterior del bajo acompaña la pantorrilla al doblar la rodilla.
    rodilla=paso(q[7,2]+.057,q[7,2]-.119,h)*(.83+.17*paso(-.14,.02,y))
    # La espalda de la falda tiende un paño entre la cadera y el talón.
    # Sin el apoyo superior la tela gira con la rodilla y pasa por dentro del gemelo.
    trasera=paso(-.052,.056,y)
    puente=trasera*np.interp(h,[.31,.41,.54,.67,.8,.93],[.115,.21,.43,.63,.54,0])
    w[:,0]+=puente*pierna
    w[:,[6,29]]*=1-puente[:,None]
    rodilla*=1-.08*trasera
    for j in (6,29):
        w[:,j+1]=rodilla*w[:,j]
        w[:,j]-=w[:,j+1]
    return w

def falda(x,q,cin):
    n=ficha.tablas*4
    m=21
    bajo=q[7,2]-ficha.bajo_rodilla
    a=np.arange(n)[:,None]*2*pi/n
    z=np.broadcast_to(np.linspace(cin-.037,bajo,m),(n,m))
    d=cin-z
    rx=np.interp(d,[0,.04,.135,.215,cin-bajo],[.161,.177,.219,.234,ficha.vuelo])
    ry=np.interp(d,[0,.04,.16,.28,cin-bajo],[.122,.132,.164,.18,ficha.vuelo*.77])
    eje=np.interp(d,[0,.16,.32,cin-bajo],[-.047,-.021,-.021,-.039])
    v=np.stack([rx*np.sin(a),eje-ry*np.cos(a),z],2).reshape(-1,3)
    caras=rejilla(n,m,True)
    ruta=SAL+'caida-falda.npz'
    if os.path.exists(ruta) and np.array_equal(np.load(ruta)['v'],v) and np.array_equal(np.load(ruta)['x'],x):
        caida=np.load(ruta)['caida']
    else:
        campo=tela.campo([tela.cierra(x,fs)],.0035)
        caida=tela.teje('falda',v,caras,v,v[:,2]>cin-.039,.006,campo,(1e-7,1.3e-6,9e-7),90,sub=9,propia=1)
        np.savez(ruta,v=v,x=x,caida=caida)
    v+=.38*(caida-v)
    # Quiebre exterior e interior con el mismo sentido en toda la circunferencia.
    fase=np.arange(n)%4
    radio=np.array([.008,.008,-.009,-.008])[fase,None]*paso(.038,.169,d)
    radio+=.003*np.cos(5*a+3*z)*paso(.08,.38,d)
    v[:,0]+=(radio*np.sin(a)).ravel()
    v[:,1]-=(radio*np.cos(a)).ravel()
    v[:,2]+=(.004*np.sin(a*6)*paso(.31,.67,d)).ravel()
    p=pieza('pantalon',v,caras,'sarga')
    p['w']=reparto(v,q)
    p['col']=np.repeat(np.repeat(np.array([1.,.92,.49,.73])[fase],m)[:,None],3,1)
    # Cinturilla doble y pespunte. El dobladillo es solidario con el último anillo.
    t=np.arange(96)*pi/48
    cen=[]
    for h in [0,.003,.022,.044,.048]:
        cen.append(np.stack([(.169+h*.28)*np.sin(t),-.047+h*.21-(.122+.32*h)*np.cos(t),cin-h+0*t],1))
    vv,f=lamina(np.stack(cen,1),.0025,True)
    pieza('bolsillos',vv,f,'sarga',0)
    for c in (cen[0],cen[-1]):
        cordon('costado',np.vstack([c,c[0]]),.0014,'sarga',0)
    c=v[m-1::m]
    borde=cordon('costado',np.vstack([c,c[0]]),.0017,'sarga')
    borde['w']=reparto(borde['v'],q)
    cordon('costado',[[0,.079,cin-.006],[0,.084,cin-.019],[0,.09,cin-.031]],.002,'sarga',0)

def vestir_falda(x,q,cin):
    falda(x,q,cin)
    centro=x[FC].mean(1)
    sel=(centro[:,2]<q[7,2]+.014)&(centro[:,2]>.075)&(W[:,[6,7,8,29,30,31]].sum(1)[FC].mean(1)>.45)
    i,f=recorta(FC[sel])
    pon('piernas',x[i],f,'piernas',UVc.reshape(-1,4,2)[sel].reshape(-1,2))
    piezas[-1]['w']=W[i]
    # Continuación del cuello hasta el pico.
    zona=(abs(centro[:,0])<.123)&(centro[:,1]<0)&(centro[:,2]>q[11,2]-.112-.126*paso(.085,.042,abs(centro[:,0])))&(W[FC][:,:,[4,5]].sum((1,2))<=.6)
    i,f=recorta(FC[zona])
    # El fondo del pico también queda cubierto visto desde la coronilla.
    pon("escote",x[i],f,"cuerpo",UVc.reshape(-1,4,2)[zona].reshape(-1,2))
    piezas[-1]["w"]=W[i]
    for lado in (-1,1):
        a=np.array([.070*lado,-.041,x[OJOS['l'],2].mean()-.057])
        cordon('joyas',[a+[.009*lado*np.sin(t),-.013*np.sin(t),.018*np.cos(t)] for t in np.linspace(0,2*pi,36)],.00135,'oro',5,7)
