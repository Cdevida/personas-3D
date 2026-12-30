"""Ajuste bilateral de HM08 con las dos proyecciones de Yeray."""
import os,sys,runpy,pickle,json
sys.path.insert(0,'herramientas')
from anat import *
from cuerpo import FC,vecinos
from fichero import SAL
from pathlib import Path
raiz=Path('Registro/cara-yeray')
P,E,A=pickle.load(open('Registro/antes-cara-yeray/datos/preparado.pkl','rb'))
def local(v):return (v-[0,0,v[OJOS['l'],2].mean()])*1000
Y=runpy.run_path('Personajes/Yunes/ficha.py')
ant=local(E['x'])
def acompasa(v):
    # Conservar bóveda, orejas con pendientes y apoyo inferior de la cadena.
    x,y,z=ant.T
    borde=(-174,-139) if __name__=='__main__' else (-160,-128)
    k=paso(59,25,z)*paso(*borde,z)*(1-paso(-92,-60,y)*paso(-96,-56,z))
    if __name__!='__main__':
        # El plano de los trapecios alcanza la misma altura que la garganta.
        k*=paso(88,65,abs(x))
    return ant+(v-ant)*k[:,None]
def modelo():
    return acompasa(local(construye()))
def base():
    # Recrear la partida aun si la ficha actual ya contiene el resultado revisado.
    original=runpy.run_path('Registro/antes-cara-yeray/ficha.py')
    for clave in list(CARA):
        if clave in ('mouth/mouth-trans-up','nose/nose-trans-up','mouth/mouth-scale-depth-incr','mouth/mouth-scale-vert-incr','head/head-square','nose/nose-trans-forward','nose/nose-nostrils-angle-up'):del CARA[clave]
    CARA.update({'nose/nose-nostrils-width-incr':-.16,'chin/chin-bones-incr':.08,'eyes/eye-trans-in':-.30,'eyes/eye-corner2-up':.24,'mouth/mouth-cupidsbow-incr':.22})
    if hasattr(ficha,'caida_parpado'):del ficha.caida_parpado
    GESTO.update({'expression/units/caucasian/'+k:v for k,v in original['gesto'].items()})
    CARA.update(Y['cara'])
    ficha.relieve=[Y['relieve'][3],Y['relieve'][5]]
    ficha.cuello=(.907,.97)
    ficha.contorno=[0]*10
    ficha.nariz=1.15
    ficha.boca=1.15
    ficha.pupila=.985
    CARA.update({'cheek/cheek-volume-incr':.27,'cheek/cheek-bones-incr':.07,'head/head-fat-incr':.08,'eyes/eye-scale-incr':.24,'eyes/eye-height2-incr':.22,'mouth/mouth-angles-up':.26,'eyes/eye-bag-incr':0,'mouth/mouth-upperlip-volume-incr':.37,'chin/chin-width-incr':.2,'head/head-oval':.09})
    for n in ('mouth/mouth-trans-up','nose/nose-trans-up','mouth/mouth-scale-depth-incr','mouth/mouth-scale-vert-incr','head/head-square','nose/nose-trans-forward'):
        if os.path.isfile(D+'targets/'+n+'.target.gz'):CARA[n]=0.
# Registro en los originales. Eje frontal en la línea de pupilas.
escala=3.10,1.82
filas=[(332,771,404),(326,772,509),(336,766,612),(348,756,716),(378,723,792),(355,746,852)]
pares=[('ceja',6952,456,443,646,441),('lagrimal',6850,505,503,600,499),('rabillo',6805,402,508,705,503),('superior',6785,455,486,645,481),('inferior',13370,455,509,645,504),('aleta',7098,492,613,617,613),('comisura',7167,461,705,644,705)]
centro=[('punta',294,554,596),('borde alto',362,553,684),('cierre',474,553,709),('borde bajo',492,553,745),('mentón',732,553,880)]
perfil=[('frente',3750,1164,222),('entrecejo',136,1149,293),('punta',5054,1097,364),('labio alto',455,1123,420),('labio bajo',495,1124,447),('mentón',5162,1125,500),('ángulo',7691,1307,468),('oreja',12012,1378,301),('lóbulo',12093,1353,414)]
def prepara(v):
    global marcas
    marcas=[]
    for j,(l,r,h) in enumerate(filas):
        for s,u in [(-1,l),(1,r)]:
            x,y,z=v[cuerpo].T
            k=(y<(-76 if j<3 else -22))&(abs(x)<83)
            i=cuerpo[np.argmax(np.where(k,s*x-.14*(z-(496-h)/escala[0])**2,-999))]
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
        if lado:a,b=1419+1.82*y,303-1.82*z
        else:a,b=551+3.10*x,496-3.10*z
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
        return np.r_[d.ravel(),(x-x0)*4.0]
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
