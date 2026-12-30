"""Remate reproducible sobre los binarios guardados. Los atributos sin cambios se conservan byte a byte."""
import sys,io,copy,struct,json
from pathlib import Path
from PIL import Image
argumentos=sys.argv[1:];sys.argv=sys.argv[:1]
from comprueba import lee,dat,mat,np
from costura_uip import une
raiz=Path('Registro/remate-fila/antes')
def bruto(g,b,i):
    v=g['bufferViews'][i];o=v.get('byteOffset',0)
    return memoryview(b)[o:o+v['byteLength']]
def normal(v):return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-10)
def partes(g,n=None):return (g['meshes'][0] if not n else next(m for m in g['meshes'] if m['name']==n))['primitives']
def material(g,p):return g['materials'][p['material']]['name']
class Modelo:
    def __init__(s,n,l):
        s.n=n;s.l=l;s.f='UIP_'+n+'_'+l+'.glb';s.g,s.b=lee(raiz/s.f);s.d=copy.deepcopy(s.g);s.c={}
    def dato(s,i):return dat(s.g,s.b,i)
    def pon(s,i,v):
        ac=s.d['accessors'][i];assert ac.get('byteOffset',0)==0
        v=v.astype(s.dato(i).dtype);assert np.isfinite(v).all()
        ac['count']=len(v)
        if 'min' in ac:ac.update(min=v.min(0).tolist(),max=v.max(0).tolist())
        s.c[ac['bufferView']]=v.tobytes()
    def guarda(s):
        g=s.d;b=bytearray()
        for i,v in enumerate(g['bufferViews']):
            x=s.c.get(i,bruto(s.g,s.b,i));v.update(byteOffset=len(b),byteLength=len(x));b+=x;b+=bytes(-len(b)%4)
        g['buffers'][0]['byteLength']=len(b)
        j=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4)
        dest=Path('Personajes',s.n,'modelo',s.f);tmp=dest.with_suffix('.provisional')
        tmp.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(b),len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)
        nuevo,c=lee(tmp);assert g==nuevo
        for k in s.g.keys()-{'buffers','bufferViews','accessors','materials'}:assert nuevo[k]==s.g[k]
        materiales=copy.deepcopy(s.g['materials'])
        if s.n=='Fabian':next(m for m in materiales if m['name']=='cuerpo')['pbrMetallicRoughness']['baseColorFactor'][0]=1.
        assert materiales==g['materials']
        for i in range(len(g['bufferViews'])):
            if i not in s.c:assert bruto(s.g,s.b,i)==bruto(nuevo,c,i)
        t=sum(g['accessors'][p['indices']]['count']//3 for m in g['meshes'] for p in m['primitives'])
        assert t<=dict(LOD0=90000,LOD1=40000,LOD2=15000).get(s.l,1000000),t
        print(s.f,t,'triángulos',len(s.c),'bloques cambiados. Resto idéntico.',flush=True)
        tmp.replace(dest)
    def casco(s):
        p=next(p for p in partes(s.g,'casco') if material(s.g,p)=='casquete')
        a=p['attributes'];v=s.dato(a['POSITION']);n=s.dato(a['NORMAL'])
        nn=une(v,n);print('Normales suavizadas',np.count_nonzero(np.linalg.norm(n-nn,axis=1)>1e-5))
        s.pon(a['NORMAL'],nn)
    def color(s):
        mujer=s.n=='Almudena'
        for p in partes(s.g):
            m=s.g['materials'][p['material']];k=m['name']
            if k not in ('cabeza','cuerpo'):continue
            i=s.g['images'][s.g['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['bufferView']
            im=Image.open(io.BytesIO(bruto(s.g,s.b,i))).convert('RGB');w,h=im.size
            x=np.arange(w,dtype='f')[None,:]/w;y=np.arange(h,dtype='f')[:,None]/h
            pix=np.array(im,dtype='f')
            if k=='cabeza':
                # Reducir el pigmento de fondo para que se lean las fibras.
                arco=.514+2.25*(np.abs(y-.503)-.042)**2
                peso=np.exp(-((x-arco)/.015)**4)*np.clip((np.abs(y-.503)-.011)*200,0,1)*np.clip((.093-np.abs(y-.503))*125,0,1)
                peso*=np.clip((142-pix[:,:,0])/60,0,1)
                for j,valor in enumerate([184,143,120] if mujer else [155,111,85]):
                    pix[:,:,j]+=(valor-pix[:,:,j])*peso*(.55 if mujer else .60)
                frente=np.exp(-((x-.46)/.089)**2-((y-.50)/.136)**4)
                base=[1.007,.929,.911] if mujer else [.972,.938,.923]
                extra=[.102,.104,.137] if mujer else [.001,-.034,-.078]
                for j in range(3):pix[:,:,j]*=base[j]+extra[j]*frente
            else:
                cuello=np.exp(-((x-.381)/.042)**4-((y-.109)/.078)**4)
                u=np.clip((y-.051)/.037,0,1)
                cuello*=u*u*(3-2*u)
                base=[1.007,.929,.911] if mujer else [.972,.938,.923]
                extra=[.246,.192,.066] if mujer else [.605,.58,.453]
                for j in range(3):pix[:,:,j]*=base[j]+extra[j]*cuello
                if not mujer:
                    # Reservar margen en el canal rojo del cuello sin subir el resto de la piel.
                    s.d['materials'][p['material']]['pbrMetallicRoughness']['baseColorFactor'][0]=1.
                    pix[:,:,0]*=.958+.042*cuello
            buf=io.BytesIO();Image.fromarray(np.uint8(np.clip(pix+.5,0,255))).save(buf,format='JPEG',quality=97,subsampling=0);s.c[i]=buf.getvalue()
    def rostro(s):
        mujer=s.n=='Almudena'
        for p in partes(s.g):
            k=material(s.g,p)
            if k not in ('cabeza','pestanas','ceja_uip','ojos'):continue
            a=p['attributes'];i=a['POSITION'];v=s.dato(i).copy()
            x,y,z=v.T
            if k=='ceja_uip':
                # Un solo desplazamiento por fibra evita abrir los bordes de la tira.
                t=np.abs(x)*1000
                curva=np.interp(t,[10,18,24,30,36,42,48,54,61],[1658,1660.5,1662.2,1664.1,1664.9,1665.5,1663.9,1661.7,1658] if mujer else [1714.9,1716.7,1717.1,1717.5,1717.7,1717.2,1715.9,1714.3,1711.6])
                nueva=np.interp(t,[10,18,30,42,49,56,63],[1661,1662.5,1664,1664.4,1663.7,1661.8,1659] if mujer else [1716.7,1717.5,1718,1718,1717,1715,1712])
                residuos=(y*1000-curva)
                y[:]=(nueva+residuos*(1.29 if mujer else 1.15))*.001
                z[:]+=.00038
                if len(v)%8==0:
                    tiras=v.reshape(-1,4,2,3);centro=tiras.mean(2,keepdims=True)
                    r=np.random.default_rng(59)
                    tiras[:]=centro+(tiras-centro)*(.88 if mujer else .65)
                    tiras[:,:,:,1]+=r.normal(0,.00060 if mujer else .00088,(len(tiras),1,1))
                    tiras[:,:,:,0]+=r.normal(0,.00085,(len(tiras),1,1))
            elif k=='ojos':
                if not mujer:
                    x[:]+=np.sign(x)*(np.abs(x)-.031)*.072;y[:]+=(y-1.702)*.07
            else:
                if k=='cabeza' and mujer:
                    mejilla=np.exp(-((abs(x)-.052)/.024)**2-((y-1.601)/.033)**2-((z-.112)/.073)**2)
                    x[:]+=.0034*np.sign(x)*mejilla;z[:]+=.0027*mejilla
                d=s.dato(p['targets'][2]['POSITION'])*(.40 if mujer else 1.06)
                v+=d
                for j in [0,1,2]:
                    ii=p['targets'][j]['POSITION']
                    if np.abs(s.dato(ii)).max()>1e-6:s.pon(ii,s.dato(ii)-d*(1 if j!=1 else .55))
            s.pon(i,v)
    def patillas(s):
        p=next(p for p in partes(s.g,'cabello') if material(s.g,p)=='ceja')
        a=p['attributes']
        r=np.random.default_rng(311)
        cantidad=dict(LOD0=152,cuerpo=152,LOD1=68,LOD2=30,cine=300)[s.l]
        cabeza=next(p for p in partes(s.g) if material(s.g,p)=='cabeza')
        piel=s.dato(cabeza['attributes']['POSITION'])-np.array([0,1.6075,.04823])
        t=s.dato(cabeza['indices']).reshape(-1,3)
        campos={k:[] for k in a};tri=[];inicio=len(s.dato(a['POSITION']))
        for lado in [-1,1]:
            caras=piel[t];caras=caras[(caras[:,:,0].mean(1)*lado>.055)&(caras[:,:,1].mean(1)>-.017)]
            A,B,C=caras.transpose(1,0,2);U=B-A;V=C-A
            def superficie(h,z):
                det=U[:,1]*V[:,2]-U[:,2]*V[:,1];det[abs(det)<1e-12]=1
                u=((h-A[:,1])*V[:,2]-(z-A[:,2])*V[:,1])/det
                v=((z-A[:,2])*U[:,1]-(h-A[:,1])*U[:,2])/det
                valido=(u>=0)&(v>=0)&(u+v<=1)
                return (lado*(A[:,0]+u*U[:,0]+v*V[:,0]))[valido].max(initial=.066)
            for j in range(cantidad):
                f=r.random();h=.048+.023*r.random();z=.025+f*.029
                alto=r.uniform(.024,.055)*(.70+.30*np.sin(np.pi*f))
                ancho=r.uniform(.00026,.00055) if j%4 else .00096
                if s.l in ('LOD1','LOD2'):ancho*=1.6
                tono=r.uniform(.37,.99)
                for k in range(4):
                    b=k/3;yy=h-alto*b;zz=z-.014*b-.004*np.sin(b*3.1)+f*.004*b*b
                    xx=superficie(yy,zz)+[-.0005,.0029,.0033,.0016][k]
                    for signo in [-1,1]:
                        campos['POSITION'].append([lado*xx,yy,zz+signo*ancho*(1-b**3*.96)])
                        campos['NORMAL'].append([lado*.96,.05,.27])
                        campos['TEXCOORD_0'].append([0,0]);campos['COLOR_0'].append([tono]*3)
                    ii=inicio+2*k
                    if k:tri.extend([ii-2,ii-1,ii+1,ii-2,ii+1,ii])
                inicio+=8
        for k,i in a.items():
            nuevo=np.array(campos[k]);s.pon(i,np.vstack([s.dato(i),normal(nuevo) if k=='NORMAL' else nuevo]))
        i=p['indices'];s.pon(i,np.vstack([s.dato(i),np.array(tri).reshape(-1,1)]))
        i=p['targets'][0]['POSITION'];s.pon(i,np.vstack([s.dato(i),np.zeros((cantidad*16,3))]))
    def cuello(s):
        import os
        g,b=lee(Path(os.environ['TMPDIR'],s.f))
        for nombre,materiales in [(None,('boscoso','cincha')),('casco',('nylon','borde'))]:
            for k in materiales:
                def ubica(doc):return next(p for p in partes(doc,nombre) if material(doc,p)==k and p['extras']['nombre']==(nombre or 'polo'))
                p=ubica(s.g);q=ubica(g)
                assert p['attributes'].keys()==q['attributes'].keys()
                if k=='borde':
                    # La calota, cierres y pivotes comparten material con el bajo del cubrenuca.
                    # Comprobar que todos sus triángulos mantienen las esquinas y normales originales.
                    def caras(doc,d,pr):
                        v=np.column_stack([dat(doc,d,pr['attributes'][a]) for a in ('POSITION','NORMAL','TEXCOORD_0')])
                        t=dat(doc,d,pr['indices']).reshape(-1,3)
                        return {c.tobytes():c for c in v[t]}
                    ant=caras(s.g,s.b,p);nue=caras(g,b,q)
                    for a in (ant.keys()-nue.keys()):
                        assert ant[a][:,1].max()<-.04 and ant[a][:,2].max()<.01
                for a,i in p['attributes'].items():
                    v=dat(g,b,q['attributes'][a])
                    if k=='boscoso' and a=='POSITION' and s.n in ('Asier','Alvaro'):
                        # El trapecio llega detrás del borde del canesú. Dar vuelta a la tela
                        # bajo el tirante en vez de hundir la piel del cuerpo aprobado.
                        v=v.copy()
                        x,y,z=v.T
                        vuelta=(abs(x)>.16)&(z<.023)
                        assert vuelta.any()
                        z[vuelta]-=.033 if s.n=='Asier' else .031
                        y[vuelta]+=.013 if s.n=='Asier' else .020
                        x[vuelta]*=.91
                        y[(abs(x)>.16)&(z>.023)]+=.008 if s.n=='Asier' else .016
                        z[(abs(x)>.039)&(abs(x)<.046)&(z<-.015)]-=.017
                    s.pon(i,v)
                s.pon(p['indices'],dat(g,b,q['indices']))
                for t,u in zip(p.get('targets',[]),q.get('targets',[])):
                    for a,i in t.items():
                        assert not s.dato(i).any() and not dat(g,b,u[a]).any()
                        s.pon(i,dat(g,b,u[a]))
    def aplica(s):
        if s.l!='cuerpo':s.casco()
        if s.n in ['Almudena','Fabian']:
            s.color();s.rostro()
            if s.n=='Almudena':s.patillas()
        elif s.l=='cuerpo':return
        elif s.n!='Maialen':s.cuello()
        s.guarda()
if __name__=='__main__':
    for n in argumentos[1:]:
        for l in argumentos[0].split(','):Modelo(n,l).aplica()
