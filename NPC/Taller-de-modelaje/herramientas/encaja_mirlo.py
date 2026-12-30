"""Ajuste bilateral de HM08 con las dos proyecciones del Paseo del Mirlo."""
import os,sys,runpy,pickle,json
sys.path.insert(0,'herramientas')
os.environ['MIRLO_BASE']='1'
from anat import *
from cuerpo import FC,vecinos
from fichero import SAL
from pathlib import Path
raiz=Path(SAL)
def modelo():
    v=construye()
    return (v-[0,0,v[OJOS['l'],2].mean()])*1000
def base():
    for k in ('mouth/mouth-trans-up','nose/nose-trans-up','mouth/mouth-scale-depth-incr','mouth/mouth-scale-vert-incr','head/head-square','nose/nose-trans-forward'):
        if os.path.isfile(D+'targets/'+k+'.target.gz'):CARA.setdefault(k,0.)
cx,cy=ficha.centro
escala=ficha.escala/1000,.887/ficha.camara[1]
if ficha.barba:
    filas=[(319,784,398),(319,791,550),(321,786,672),(331,782,790),(361,755,875),(414,708,944)]
    puntos=[(440,486,668,462),(485,543,618,535),(383,544,723,534),(438,527,669,518),(439,559,669,546),(488,691,644,680),(467,796,655,788)]
    alturas=[666,766,792,819,992]
    lateral=[(1151,201),(1125,296),(1060,426),(1105,493),(1105,520),(1113,598),(1324,559),(1472,364),(1402,476)]
else:
    filas=[(370,789,389),(363,797,490),(360,802,595),(377,780,700),(407,747,767),(465,691,826)]
    puntos=[(489,438,675,425),(532,492,633,486),(433,496,733,484),(486,478,679,469),(487,502,679,496),(518,611,651,609),(491,700,682,690)]
    alturas=[592,684,699,729,856]
    lateral=[(1125,200),(1098,276),(1038,382),(1075,442),(1076,464),(1074,523),(1248,517),(1370,374),(1322,462)]
pares=[(n,i,*p) for n,i,p in zip(['ceja','lagrimal','rabillo','superior','inferior','aleta','comisura'],[6952,6850,6805,6785,13370,7098,7167],puntos)]
centro=list(zip(['punta','borde alto','cierre','borde bajo','mentón'],[294,362,474,492,732],[cx]*5,alturas))
perfil=[(n,i,*p) for n,i,p in zip(['frente','entrecejo','punta','labio alto','labio bajo','mentón','ángulo','oreja','lóbulo'],[3750,136,5054,455,495,5162,7691,12012,12093],lateral)]
def prepara(v):
    global marcas
    marcas=[]
    for j,(l,r,h) in enumerate(filas):
        for s,u in [(-1,l),(1,r)]:
            x,y,z=v[cuerpo].T
            k=(y<(-76 if j<3 else -22))&(abs(x)<83)
            i=cuerpo[np.argmax(np.where(k,s*x-.14*(z-(cy-h)/escala[0])**2,-999))]
            marcas.append((0,'contorno '+str(j+1),i,u,h))
    for n,i,l,h,r,t in pares:
        j=cuerpo[np.linalg.norm(v[cuerpo]-v[i]*[-1,1,1],axis=1).argmin()]
        marcas.extend([(0,n,j,l,h),(0,n,i,r,t)])
    marcas.extend((0,*a) for a in centro)
    marcas.extend((1,*a) for a in perfil)
def proyecta(v):
    resultado=[]
    for lado,n,i,u,h in marcas:
        x,y,z=v[i]
        if lado:a,b=1330.5+escala[1]*(y-1000*ficha.camara[0]),443.5-escala[1]*(z+1000*ficha.camara[2])
        else:a,b=cx+escala[0]*x,cy-escala[0]*z
        resultado.append([a,b])
    return np.array(resultado)
def error(v):
    d=np.array([[a,b] for _,_,_,a,b in marcas])
    return (proyecta(v)-d)/np.array([escala[s] for s,*_ in marcas])[:,None]
def informe(v,n):
    e=error(v)
    print(n,np.linalg.norm(e,axis=1).mean())
    json.dump([(s,k,int(i),u,h,*p,float(np.linalg.norm(d))) for (s,k,i,u,h),p,d in zip(marcas,proyecta(v),e)],open(raiz/(n+'.json'),'w'),ensure_ascii=False)
    if n=='ajuste':
        for m,d in zip(marcas,e):print(m[1],int(m[2]),d.round(1))
def ajusta():
    import anat,functools
    anat.target=functools.lru_cache(None)(anat.target)
    base()
    inicial=modelo()
    prepara(inicial)
    informe(inicial,'base')
    nombres=[k for k in CARA if not k.startswith(('asym','ears','forehead','eyebrows'))]
    x0=np.array([CARA[k] for k in nombres])
    def residuo(x):
        CARA.update(zip(nombres,x))
        d=error(modelo())
        # En las secciones horizontales solo depende de la forma el ancho.
        d[:12,1]=0
        return np.r_[d.ravel(),(x-x0)*6.0]
    x=x0.copy()
    for _ in range(3):
        r=residuo(x)
        J=np.array([(residuo(x+e)-r)/.025 for e in np.eye(len(x))*.025]).T
        x=np.clip(x+np.linalg.lstsq(J,-r,rcond=None)[0],-.6,.6)
        for i,k in enumerate(nombres):
            if k in ('head/head-oval','head/head-square'):x[i]=max(0,x[i])
    residuo(x)
    informe(modelo(),'ajuste')
    json.dump({k:round(float(w),4) for k,w in CARA.items() if not k.startswith('asym')},open(raiz/'parametros.json','w'),indent=2)
if __name__=='__main__':ajusta()
