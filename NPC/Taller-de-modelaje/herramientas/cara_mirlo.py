"""Segundo pase sobre los controles de estudio. Unidades locales en mm desde los ojos."""
import sys,json,struct,io
import numpy as np
from pathlib import Path
from PIL import Image
nombre=sys.argv[1]
ella=nombre=='Rosalia'
assert ella or nombre=='Anselmo'
d=Path('Personajes')/nombre/'datos'
r=d/'retoque'
a=np.load(d/'anatomia.npz')
oz=float(a['oz'])
origen=np.array([0,oz,0])
def lee(gesto):
    global g,b
    datos=(r/('control-'+gesto+'.glb')).read_bytes()
    n=struct.unpack_from('<I',datos,12)[0]
    g=json.loads(datos[20:20+n])
    b=bytearray(datos[28+n:])
def tabla(i):
    ac=g['accessors'][i]
    v=g['bufferViews'][ac['bufferView']]
    return np.frombuffer(b,{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[ac['componentType']],ac['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[ac['type']],v.get('byteOffset',0)+ac.get('byteOffset',0)).reshape(ac['count'],-1)
def piezas():
    for m in g['meshes']:
        for p in m['primitives']:
            yield m['name'],g['materials'][p['material']],p
def paso(i,j,x):
    t=np.clip((x-i)/(j-i),0,1)
    return t*t*(3-2*t)
def gauss(x):
    return np.exp(-x*x)
def forma(v,risa):
    x,y,z=v.T
    u=abs(x)
    f=paso(67,119,z)*paso(48,29,y)
    cuello=paso(-80,-128,y)*paso(-218,-153,y)*paso(93,56,u)*paso(142,95,z)
    dx=-x*cuello*(.145 if ella else .104)
    dy=np.zeros_like(x)
    dz=-(z-40)*cuello*.065
    if ella:
        ovalo=paso(-25,-123,y)*paso(-160,-121,y)*paso(26,94,z)
        dx-=x*ovalo*(.085+.021*gauss((u-30)/21))
        dy+=ovalo*(5.3+6*paso(8,53,u))*paso(40,102,z)*paso(-48,-89,y)
        dz+=ovalo*gauss(x/23)*2.1
        mejilla=gauss((u-45)/19)*gauss((y+26)/20)*paso(53,109,z)
        dx+=np.sign(x)*1.65*mejilla
        dz+=2.8*mejilla
        dy+=1.9*mejilla
        boca=gauss((y+65)/16)*gauss((u-18)/23)*f
        dx+=x*.087*boca
        dy+=((y+65)*(.105 if not risa else .04)-1.9)*boca
        dz+=.94*boca
        dy+=1.2*gauss((y+32)/16)*gauss(x/14)*paso(136,162,z)
    else:
        sonrisa=gauss((u-30)/15)*gauss((y+73)/14)*f
        dy+=(3.15 if not risa else .4)*sonrisa
        dx+=np.sign(x)*-.5*sonrisa
        dz+=1.1*sonrisa
        dy+=gauss((u-45)/19)*gauss((y+35)/23)*f*2.1
    # El contorno de los ojos, sus globos y las pestañas comparten deformación.
    centro=29 if ella else 32
    t=y+(1 if ella else 2.8)
    ojo=gauss((u-centro)/19)*gauss(t/11)*paso(90,122,z)
    dy+=ojo*(1.1+t*(.137 if ella else .184))
    dx+=ojo*np.sign(x)*(u-centro)*(.152 if ella else .072)
    dy+=gauss((u-45)/9)*gauss(t/10)*1.1*f
    ceja=gauss((y-18)/10)*paso(80,115,z)*paso(47,32,y)
    if ella:
        dy+=ceja*(2.9*gauss((u-39)/12)-.8*gauss((u-13)/9)-3*gauss((u-58)/7)-.215*(y-18))
    else:
        dy+=ceja*(2.3*gauss((u-40)/14)-1.0*gauss((u-15)/9)+(1.65 if risa else 0))
        dx+=np.sign(x)*ceja*gauss((u-14)/9)*(.95 if risa else .2)
    return v+np.stack([dx,dy,dz],1)*paso(38,28,y)[:,None]
def imagen(clave,im):
    v=g['bufferViews'][next(i['bufferView'] for i in g['images'] if i['name']==clave)]
    buf=io.BytesIO()
    im.save(buf,'PNG',compress_level=2)
    datos=buf.getvalue()
    v.update(byteOffset=len(b),byteLength=len(datos))
    b.extend(datos+b'\0'*(-len(datos)%4))
def textura():
    mapa=np.load(d/'mapa.npy',mmap_mode='r')[::-1]
    tex=np.array(Image.open(d/'piel_cabeza.png').convert('RGB'))
    for i in range(0,len(tex),128):
        m=slice(i,i+128)
        x,z,y=np.nan_to_num(mapa[m]).transpose(2,0,1)*1000
        y-=oz*1000
        z=-z
        u=abs(x)
        frente=paso(98,130,z)
        c=tex[m].astype(float)
        if ella:
            labio=gauss((y+66)/7.7)*paso(31,20,u)*frente
            c+=labio[...,None]*[-2,1,6]
            borde=4.2-.022*(u-29)**2
            linea=gauss((y-borde)/1.22)*paso(14,22,u)*paso(47,40,u)*frente
            c*=1-.34*linea[...,None]
        else:
            bigote=paso(-43,-53,y)*paso(-71,-63,y)*paso(40,25,u)*frente
            centro=gauss(x/4)
            c+=bigote[...,None]*(np.maximum([155,113,86]-c,0)*(.5+.48*centro[...,None]))
            c+=(gauss((y+27)/20)*(gauss((u-44)/18)+gauss(x/16))*frente)[...,None]*[4,-3,-1]
        tex[m]=np.clip(c,0,255)
    imagen('piel_cabeza',Image.fromarray(tex))
    iris=Image.open(d/'iris.png').convert('RGBA')
    ojo=np.array(iris.convert('RGB')).astype(float)
    ojo*=1+.34*paso(110,40,ojo.mean(2))[...,None]
    color=Image.fromarray(np.clip(ojo,0,255).astype('uint8'))
    color.putalpha(iris.getchannel('A'))
    imagen('iris',color)
def guarda(gesto):
    g["buffers"][0]["byteLength"]=len(b)
    cab=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
    cab+=b' '*(-len(cab)%4)
    with open(r/('nuevo-'+gesto+'.glb'),'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(cab)+len(b),len(cab),b'JSON'))
        f.write(cab+struct.pack('<I4s',len(b),b'BIN\0'))
        f.write(b)
def bigote(risa):
    """Fibras inclinadas en la superficie del labio, con canas intercaladas."""
    global b
    p=next(p for m,t,p in piezas() if t['name']=='cabeza')
    v=(tabla(p['attributes']['POSITION'])-origen)*1e3
    tri=v[tabla(p['indices']).reshape(-1,3)]
    tri=tri[(abs(tri[:,:,0]).min(1)<42)&(tri[:,:,1].min(1)<-45)&(tri[:,:,1].max(1)>-81)&(tri[:,:,2].max(1)>130)]
    azar=np.random.default_rng(42)
    n=1750
    x=azar.uniform(1.25,33,n)*azar.choice([-1,1],n)
    u=abs(x)
    inicio=np.interp(u,[0,7,17,26,34],[59,57,52,54,60])
    fin=np.interp(u,[0,10,19,25,34],[65,65,64,65,75])-(4 if risa else 0)*paso(10,26,u)
    y=-inicio-azar.random(n)*(fin-inicio)
    dx=np.sign(x)*azar.uniform(.55,3.8,n)
    dy=-azar.uniform(2.2,5.1,n)
    def superficie(x,y):
        z=np.zeros_like(x)
        for a,b1,c in tri:
            d,e=b1-a,c-a
            det=d[0]*e[1]-e[0]*d[1]
            if abs(det)<.001:continue
            i=((x-a[0])*e[1]-(y-a[1])*e[0])/det
            j=((y-a[1])*d[0]-(x-a[0])*d[1])/det
            z=np.maximum(z,np.where((i>=0)&(j>=0)&(i+j<=1),a[2]+i*d[2]+j*e[2],0))
        return z
    z=superficie(x,y)
    z1=superficie(x+dx,y+dy)
    k=(z<163)&(z>130)&(abs(z1-z)<4.5)
    ancho=azar.uniform(.075,.145,n)
    pelo=np.stack([np.c_[x-ancho,y,z+.17],np.c_[x+ancho,y,z+.17],np.c_[x+dx,y+dy,z1+azar.uniform(.55,1.8,n)]],1)
    tipos=azar.choice(3,n,p=[.5,.34,.16])
    prim=[]
    for i,color in enumerate([[.043,.021,.015],[.114,.073,.047],[.38,.35,.32]]):
        pos=(pelo[k&(tipos==i)].reshape(-1,3)/1000+origen).astype('<f4')
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=pos.nbytes,target=34962))
        b=b+pos.tobytes()
        g['accessors'].append(dict(bufferView=len(g['bufferViews'])-1,componentType=5126,count=len(pos),type='VEC3',min=pos.min(0).tolist(),max=pos.max(0).tolist()))
        g['materials'].append(dict(name='bigote'+str(i),doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=color+[1],metallicFactor=0,roughnessFactor=.77)))
        prim.append(dict(attributes=dict(POSITION=len(g['accessors'])-1),material=len(g['materials'])-1))
    g['meshes'].append(dict(name='bigote',primitives=prim))
    g['nodes'].append(dict(name='bigote',mesh=len(g['meshes'])-1))
    g['scenes'][0]['nodes'].append(len(g['nodes'])-1)

def genera(gesto):
    lee(gesto)
    risa=gesto=='risa'
    for m,t,p in list(piezas()):
        mat=t['pbrMetallicRoughness']
        if t['name'] in ('cabeza','cuerpo'):
            mat['baseColorFactor']=[.929,.965,.91,1] if ella else [.845,.878,.763,1]
        if m=='ojos':
            mat['roughnessFactor']=.245 if ella else .28
            t['extensions']={'KHR_materials_specular':{'specularFactor':1.}}
        if m=='pestanas':mat['baseColorFactor'][3]=.64 if ella else .47
        if m.startswith(('caida','tirantes','uña','corto')):continue
        ac=p['attributes']
        pos=tabla(ac['POSITION'])
        v=(pos-origen)*1000
        w=forma(v,risa)
        if m=='cejas':
            # Cada fibra consta de nueve vértices.
            azar=np.random.default_rng(433)
            h=w.reshape(-1,9,3)
            h[:,:,1]+=azar.normal(0,.35 if ella else .76,(len(h),1))
            h[:,:,2]+=.19
            anillos=h.reshape(-1,3,3)
            eje=anillos.mean(1,keepdims=True)
            anillos[:]=eje+(anillos-eje)*(.82 if ella else .65)
            # Afinar un extremo de cada arco y romper la alineación de los pelos.
            h[:,:,1]+=azar.normal(0,.42 if ella else .75,(len(h),1))*np.repeat([-.55,0,.55],3)
            h[:,:,0]+=azar.normal(0,.34 if ella else .45,(len(h),1))
            if ella:
                h[:,:,1]-=.85*paso(41,57,abs(h[:,:,0]))
        if m.startswith('barba'):
            pelo=w.reshape(-1,3,3)
            x,y,z=v.reshape(-1,3,3).mean(1).T
            k=(abs(x)<36)&(y>-69)&(y<-43)&(z>121)
            raya=k&(abs(x)<2.35)
            pelo[raya,:,2]-=6
            pelo[k,2,0]+=np.sign(x[k])*1.15
            pelo[k,2,1]-=.4
            pelo[k,:,2]+=.4
        if 'NORMAL' in ac:
            normales=tabla(ac['NORMAL'])
            jac=np.stack([(forma(v+e,risa)-forma(v-e,risa))/.02 for e in .01*np.eye(3)],1)
            n=np.linalg.solve(jac,normales[...,None])[...,0]
            normales[:]=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-10)
            del normales
        pos[:]=w/1000+origen
        g['accessors'][ac['POSITION']].update(min=pos.min(0).tolist(),max=pos.max(0).tolist())
        del pos
    textura()
    if not ella:bigote(risa)
    guarda(gesto)
if __name__=='__main__':
    for gesto in ('cara','risa'):genera(gesto)
