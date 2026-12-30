"""Protecciones comunes en metros y ejes glTF. Conservar brazos y correas originales."""
import io,json,struct,sys,copy
from pathlib import Path
import numpy as np
from PIL import Image

def atlas(lado):
    # Tres islas horizontales. La distancia al borde da el roce y el escalón de la costura.
    y,x=np.mgrid[:lado,:lado].astype('f')
    u=x/lado*2-1
    v=(y*3/lado%1)*2-1
    fila=(y*3//lado).astype(int)
    k=np.choose(fila,[5.,2.,5.])
    d=1-(abs(u)**k+abs(v)**k)**(1/k)
    r=np.random.default_rng(746)
    grano=r.normal(0,1,u.shape)
    trama=np.sin((x+y)*2.1)*np.cos((x-y)*1.6)
    raya=np.sin(155*u+v*39+np.sin(72*v))
    nervio=np.exp(-((abs(u)-.65)/.052)**2)*(fila==2)*np.clip((.87-abs(v))*12,0,1)
    canto=np.exp(-((d-.074)/.032)**2)
    hilo=np.exp(-((d-.143)/.016)**2)*(np.cos(92*u+39*v)>.05)*(fila==0)
    luz=55+grano*7+trama*4+np.clip(raya*grano-1.6,0,3)*13+52*canto+22*hilo-17*nervio
    luz-=29*np.clip((.068-d)*16,0,1)+12*np.exp(-((d-.124)/.017)**2)
    altura=grano*.064+trama*.07+(canto*.46+hilo*.35-nervio*.9+np.clip(d*12,0,1)*2)*lado/512
    b,a=np.gradient(altura)
    normal=np.stack([-a,b,np.ones_like(a)],2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    for matriz in (luz[...,None]+[0,1,5],127.5+127.5*normal):
        buf=io.BytesIO()
        Image.fromarray(matriz.clip(0,255).astype('uint8')).save(buf,'PNG')
        yield buf.getvalue()

def blindaje(q,nivel):
    puntos=[];indices=[];uv=[];huesos=[]
    # Contornos concéntricos de borde y cúpula. Solo los perfiles llevan geometría.
    def pieza(hueso,c,w,h,giro,tipo,pendiente,respaldo=False):
        n=[[12,20,16],[8,14,12],[6,8,8],[24,32,28]][nivel][tipo]
        if respaldo:n=[16,10,6,20][nivel]
        t=np.arange(n)*2*np.pi/n
        ex=.4 if tipo!=1 else 1
        x=np.sign(np.cos(t))*abs(np.cos(t))**ex
        y=np.sign(np.sin(t))*abs(np.sin(t))**ex
        seno,coseno=np.sin(giro),np.cos(giro)
        anillos=[(1,-.027),(.99,-.006),(.932,.002),(.7,.005),(.39,.007)]
        if tipo==1:anillos=[(1,-.023),(.99,-.005),(.915,.001),(.84,.005),(.61,.014),(.35,.020)]
        if nivel==1:anillos=[anillos[i] for i in ([0,2,4] if tipo!=1 else [0,2,3,5])]
        if nivel==2:anillos=[anillos[0],anillos[2]]+([anillos[-2]] if tipo==1 else [])
        if respaldo:anillos=[(1,-.027),(.97,-.003),(.92,.001)][:2 if nivel else 3]
        for j,(radio,alto) in enumerate(anillos+[(0,.022 if tipo==1 else .008)]):
            inicio=len(puntos)
            for i in range(n if radio else 1):
                a,b=x[i]*radio,y[i]*radio
                z=b*h/2
                lateral=a*w/2*(1+b*(.15 if tipo==2 else .025))
                fondo=alto-a*a*[.018,0,.026][tipo]
                puntos.append(c+[lateral*coseno+fondo*seno+pendiente[0]*z,z,
                                 fondo*coseno-lateral*seno+pendiente[1]*z])
                uv.append([.01,.01] if respaldo else [.5+.47*a,(tipo+.5-.47*b)/3])
                huesos.append([hueso,0,0,0])
            if not j:continue
            for i in range(n):
                a=inicio-n+i;b=inicio-n+(i+1)%n
                indices.append([a,b,b+n if radio else inicio])
                if radio:indices.append([a,b+n,a+n])
    for h,s in [(6,-1),(29,1)]:
        l,t,p=q[h:h+3]
        eje=(l-t)/(l[1]-t[1])
        g=s*.42
        pieza(h,t+(l-t)*.57+np.array([np.sin(g),0,np.cos(g)])*.104,.147,.251,g,0,(eje[0],eje[2]+.078),True)
        pieza(h+1,t+[0,.003,.078],.162,.166,0,0,(0,0),True)
        for i in range(4):
            centro=t+(l-t)*.57+eje*((i-1.5)*.059)
            centro+=np.array([np.sin(g),0,np.cos(g)])*(.106+.004*i)
            pieza(h,centro,.124+.005*i,.056,g,0,(eje[0],eje[2]+.078))
        pieza(h+1,t+[0,.003,.089],.144,.145,0,1,(0,0))
        eje=(t-p)/(t[1]-p[1])
        alto=t[1]-.076-(p[1]+.117)
        centro=t-eje*(.076+alto/2)+[0,0,.086]
        pieza(h+1,centro,.143,alto,0,2,(eje[0],eje[2]+.065))
    v=np.array(puntos,dtype='f')
    tri=np.array(indices,dtype='uint16')
    a,b,c=v[tri].transpose(1,0,2)
    normales=np.zeros_like(v)
    n=np.cross(b-a,c-a)
    n/=np.maximum(1e-12,np.linalg.norm(n,axis=1,keepdims=True))
    for i in tri.T:np.add.at(normales,i,n)
    normales/=np.maximum(1e-12,np.linalg.norm(normales,axis=1,keepdims=True))
    return v,normales,np.array(uv,'f'),np.array(huesos,'uint8'),tri

def cambia(origen,salida):
    # Las primitivas de rodilleras comparten material con los codos. Filtrar por articulación.
    from comprueba import lee,dat
    base,b=lee(origen)
    g=copy.deepcopy(base)
    assert all(m.get('name')!='carbon_uip' for m in g['materials'])
    nivel=['LOD0','LOD1','LOD2','cine'].index(origen.stem.split('_')[-1])
    q=np.linalg.inv(dat(g,b,g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4))[:,3,:3]
    binario=bytearray(b)
    def bloque(datos):
        i=len(g['bufferViews'])
        binario.extend(bytes(-len(binario)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(binario),byteLength=len(datos)))
        binario.extend(datos)
        return i
    def dato(a,cotas=False):
        i=len(g['accessors'])
        tipo={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[a.shape[1]]
        formato={'f':5126,'B':5121,'H':5123,'I':5125}[a.dtype.char]
        ac=dict(bufferView=bloque(a.tobytes()),componentType=formato,count=len(a),type=tipo)
        if cotas:ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(ac)
        return i
    nuevas=[]
    recorte=0
    for pr in g['meshes'][0]['primitives']:
        if pr['extras']['nombre']=='rodilleras' and g['materials'][pr['material']]['name'] not in ('cincha','guante'):
            t=dat(g,b,pr['indices']).reshape(-1,3)
            j=dat(g,b,pr['attributes']['JOINTS_0'])[:,0]
            m=np.isin(j[t],[6,7,29,30])
            assert np.all(m==m[:,:1])
            recorte+=int(m[:,0].sum())
            if m.all():continue
            if m.any():pr['indices']=dato(t[~m[:,0]].reshape(-1,1))
        nuevas.append(pr)
    assert recorte
    color=len(g['textures'])
    for imagen in atlas([512,256,128,768][nivel]):
        g['textures'].append(dict(source=len(g['images'])))
        g['images'].append(dict(bufferView=bloque(imagen),mimeType='image/png'))
    mat=len(g['materials'])
    g['materials'].append(dict(name='carbon_uip',doubleSided=True,normalTexture=dict(index=color+1,scale=.65),
        pbrMetallicRoughness=dict(baseColorTexture=dict(index=color),metallicFactor=.035,roughnessFactor=.63)))
    v,n,u,j,t=blindaje(q,nivel)
    w=np.zeros(j.shape,'f');w[:,0]=1
    cero=dato(np.zeros_like(v),True)
    at=dict(POSITION=dato(v,True),NORMAL=dato(n),TEXCOORD_0=dato(u),JOINTS_0=dato(j),WEIGHTS_0=dato(w))
    nuevas.append(dict(attributes=at,indices=dato(t.reshape(-1,1)),material=mat,extras=dict(nombre='rodilleras'),
                       targets=[dict(POSITION=cero) for _ in g['meshes'][0]['extras']['targetNames']]))
    g['meshes'][0]['primitives']=nuevas
    binario.extend(bytes(-len(binario)%4))
    g['buffers'][0]['byteLength']=len(binario)
    texto=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
    texto+=b' '*(-len(texto)%4)
    provisional=salida.with_suffix('.provisional')
    with provisional.open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(texto)+len(binario),len(texto),b'JSON'))
        f.write(texto)
        f.write(struct.pack('<I4s',len(binario),b'BIN\0'))
        f.write(binario)
    nuevo,c=lee(provisional)
    assert nuevo==g and c.startswith(b)
    for k in base.keys()-{'buffers','meshes','accessors','bufferViews','materials','images','textures'}:
        assert base[k]==nuevo[k],k
    for k in ('accessors','bufferViews','materials','images','textures'):
        assert nuevo[k][:len(base[k])]==base[k]
    assert nuevo['meshes'][1:]==base['meshes'][1:]
    def intactas(m):
        return [pr for pr in m['meshes'][0]['primitives'] if pr['extras']['nombre']!='rodilleras']
    assert intactas(base)==intactas(nuevo)
    total=sum(g['accessors'][pr['indices']]['count']//3 for m in g['meshes'] for pr in m['primitives'])
    print(origen.name,recorte,'sustituidos por',len(t),'total',total,'resto idéntico',flush=True)
    assert total<=[90000,40000,15000,1000000][nivel]
    provisional.replace(salida)

if __name__=='__main__':
    rutas=sys.argv[1:]
    sys.argv=sys.argv[:1]
    for ruta in rutas:
        p=Path(ruta)
        destino=Path('Personajes',p.stem.split('_')[1],'modelo',p.name)
        if p.stem.endswith('_cuerpo'):
            assert p.read_bytes()==destino.read_bytes()
        else:cambia(p,destino)
