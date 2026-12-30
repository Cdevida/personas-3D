"""Comprueba los GLB exportados leyéndolos del disco, sin usar nada del exportador."""
import sys,json,struct,glob,os
AQ=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQ+'/../../py');import numpy as np
RE=AQ+'/../../Reparto/'
def lee(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),b[28+n:]
def dat(g,b,i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];t={5126:'f4',5123:'u2',5125:'u4',5121:'u1'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];return np.frombuffer(b,'<'+t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
def mat(q,t):
    x,y,z,w=q;M=np.eye(4);M[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]];M[:3,3]=t;return M
ref=lee(sorted(glob.glob(RE+'Prueba-24/Policia_*/*LOD0.glb'))[0])[0];nr=[n['name'] for n in ref['nodes']];jr=[ref['nodes'][i]['name'] for i in ref['skins'][0]['joints']]
def aviso_hombros(g,b):
    """Distancia entre centros articulares en reposo, con la altura que lee el visor."""
    datos=g['scenes'][0].get('extras',{})
    sexo=datos.get('sexo')
    h=datos.get('coronilla',0)
    if sexo not in ('H','M') or h<=0:return
    nodos=g['nodes']
    local=[[n.get('rotation',[0,0,0,1]),n.get('translation',[0,0,0])] for n in nodos]
    reposo=next((a for a in g.get('animations',[]) if a['name']=='reposo'),None)
    if not reposo:return
    for canal in reposo['channels']:
        d=canal['target']
        if d['path'] in ('rotation','translation'):
            local[d['node']][int(d['path']=='translation')]=dat(g,b,reposo['samplers'][canal['sampler']]['output'])[0]
    padre={hijo:i for i,n in enumerate(nodos) for hijo in n.get('children',[])}
    def mundo(i):
        m=mat(*local[i])
        return mundo(padre[i])@m if i in padre else m
    hombros=[mundo(i)[:3,3] for i,n in enumerate(nodos) if n.get('name') in ('Bip01 L UpperArm','Bip01 R UpperArm')]
    if len(hombros)!=2:return
    ancho=np.linalg.norm(hombros[1]-hombros[0])
    porcentaje=100*ancho/h
    minimo,maximo=(19,21.5) if sexo=='H' else (18,20.5)
    aviso='AVISO fuera de intervalo' if not minimo<=porcentaje<=maximo else 'dentro del intervalo'
    print(datos.get('id',''),'hombros',f'{ancho*100:.2f} cm / {100*h:.2f} cm = {porcentaje:.2f} %',aviso,f'({minimo}–{maximo} %)')

errores=0
for f in sys.argv[1:]:
    g,b=lee(f);N=g['nodes'];J=g['skins'][0]['joints'];nom=[N[i]['name'] for i in J];mal=[];pad={h:i for i,n in enumerate(N) for h in n.get('children',[])}
    if __name__=='__main__':aviso_hombros(g,b)
    if __name__=='__main__':
        from control_boca import avisos
        for aviso in avisos(g,b,dat):print(os.path.basename(f),'AVISO de boca',aviso)
    if nom!=jr:mal.append('orden de huesos')
    if f.endswith('_LOD0.glb') and g['scenes'][0].get('extras',{}).get('sexo')=='H' and nom==jr:
        from contorno_torso import mide,ALTURAS
        if any(a['name']=='reposo' for a in g.get('animations',[])):
            medidas=mide(g,b,dat,mat)
            if medidas is not None:
                z=medidas[:,2]
                recta=np.interp(ALTURAS,[ALTURAS[0],ALTURAS[-1]],[z[0],z[-1]])
                print('Polo en reposo, ancho, fondo y saliente en mm',medidas.round(1).tolist())
                if max(abs(z-recta))>12 or max(z[2:])-z[0]>7 or z[0]-z[-1]>19:
                    mal.append('comparar caída del delantero con el perfil vestido')
    fal=set(nr)-{n['name'] for n in N}-{ref['nodes'][1]['name']}
    if g['scenes'][0].get('extras',{}).get('servicio') in ('SUAP','Militar'):
        fal-={'funda','pistola_en_funda','mano_al_desenfundar','porra','mano_a_la_porra','tahalí'}
        if len(J)!=54:mal.append('esqueleto incompleto')
    if fal:mal.append(f'nodos que faltan {fal}')
    def glo(i,L):M=mat(*L[i]);return glo(pad[i],L)@M if i in pad else M
    L={i:(n.get('rotation',[0,0,0,1]),n.get('translation',[0,0,0])) for i,n in enumerate(N)};IB=dat(g,b,g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);re=max(np.abs(glo(i,L)@m-np.eye(4)).max() for i,m in zip(J,IB))
    if re>1e-3:mal.append(f'reposo {re}')
    tri=0;act=np.zeros(17);us=set()
    for m in g['meshes']:
        for p in m['primitives']:
            A=p['attributes'];n=len(dat(g,b,A['POSITION']));t=dat(g,b,p['indices']).ravel();tri+=len(t)//3
            if t.max()>=n:mal.append('índices')
            for k,i in A.items():
                x=dat(g,b,i)
                if len(x)!=n or not np.isfinite(x).all():mal.append(k)
            nn=np.linalg.norm(dat(g,b,A['NORMAL']),axis=1)
            if np.abs(nn-1).max()>.01:mal.append(('normales',p.get('extras'),int((np.abs(nn-1)>.01).sum())))
            if 'JOINTS_0' in A:
                w=dat(g,b,A['WEIGHTS_0']);us|=set(dat(g,b,A['JOINTS_0'])[w>0].tolist())
                if np.abs(w.sum(1)-1).max()>1e-4 or w.min()<0:mal.append('pesos')
                act=np.maximum(act,[np.abs(dat(g,b,q['POSITION'])).max() for q in p['targets']])
    dentales=set()
    for pieza in g['meshes'][0]['primitives']:
        if pieza.get('extras',{}).get('nombre')!='dientes':continue
        material=g['materials'][pieza['material']]
        nombre=material['name']
        if nombre in ('lengua','paladar'):continue
        dentales.add(nombre)
        color=material['pbrMetallicRoughness']['baseColorFactor'][:3]
        if min(color)<.72 or max(color)-min(color)>.21:mal.append(f'{nombre} dental oscuro {color}')
        if nombre.startswith('esmalte'):
            if 'COLOR_0' not in pieza['attributes']:mal.append('falta sombreado interdental')
            else:
                rgb=dat(g,b,pieza['attributes']['COLOR_0'])[:,:3]*color
                luz=rgb.mean(1)
                if luz.mean()<.075 or luz.max()>.58 or np.ptp(luz)<.055 or rgb[:,0].mean()<=rgb[:,2].mean():
                    mal.append('esmalte fuera de la gama marfil o sin sombras')
    if 'dientes' not in dentales or not {'esmalte','esmalte_dental'}&dentales:mal.append('falta dentadura clara')
    T=g['meshes'][0]['extras']['targetNames'];q=[t for t,a in zip(T,act) if a<1e-4]
    if q:mal.append(f'expresiones vacías {q}')
    errores+=bool(mal)
    print(os.path.basename(f),tri,'triángulos |',len(g['materials']),'materiales |',len(us),'huesos con peso |',len(T),'expresiones |',[(a['name'],round(float(dat(g,b,a['samplers'][0]['input']).max()),2)) for a in g['animations']],'| reposo',f'{re:.1e}','|',mal or 'todo bien')

if __name__=='__main__' and errores:sys.exit(1)
