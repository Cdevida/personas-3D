"""Insertar las piezas revisadas conservando cada bloque ajeno y cada animación."""
import os,sys,struct,json
from pathlib import Path
import numpy as np
n=sys.argv.pop(1)
niveles=sys.argv[1:]
sys.argv[1:]=[]
from comprueba import lee,dat
def partes(g):
    for m in g['meshes']:
        for p in m['primitives']:
            yield (m['name'],p['extras']['nombre'],g['materials'][p['material']]['name']),p

def indices(p):
    return [p['indices'],*p['attributes'].values(),*[i for t in p.get('targets',[]) for i in t.values()]]

def cambia(nivel):
    nombre=f'UIP_{n}_{nivel}.glb'
    ruta=Path('Personajes',n,'modelo',nombre)
    original=Path('Registro/antes-remate',nombre)
    g,b=lee(original)
    if n=='Maialen' and nivel=='cuerpo':
        assert original.read_bytes()==ruta.read_bytes()
        print(nombre,'íntegro')
        return
    cambios={}
    editados=set()
    def pon(i,x):
        ac=g['accessors'][i]
        j=ac['bufferView']
        assert not ac.get('byteOffset') and not g['bufferViews'][j].get('byteStride')
        v=np.ascontiguousarray(x,dtype=dat(g,b,i).dtype)
        assert np.isfinite(v).all()
        if 'min' in ac:ac.update(min=v.min(0).tolist(),max=v.max(0).tolist())
        ac['count']=len(v)
        cambios[j]=v.tobytes()
    if n=='Maialen':
        h,c=lee(Path(os.environ['TMPDIR'],nombre))
        piezas=dict(partes(h))
        for clave,p in partes(g):
            m,k,t=clave
            if m=='cabello':
                u=piezas[clave]
                from recogido_uip import aplasta
                def paso(a,b,x):
                    t=np.clip((x-a)/(b-a),0,1)
                    return t*t*(3-2*t)
                G=np.array([[1,0,0],[0,0,1],[0,-1,0.]])
                base=np.load("Personajes/Maialen/datos/anatomia.npz")
                v=dat(g,b,p['attributes']['POSITION'])
                i=p['targets'][0]['POSITION']
                d=aplasta(v@G+base['q'][5],dat(g,b,i)@G,base['oz'],paso)@G.T
                if np.array_equal(v,dat(h,c,u['attributes']['POSITION'])):
                    esperado=dat(h,c,u['targets'][0]['POSITION'])
                    assert np.max(abs(d-esperado))<.00001,np.max(abs(d-esperado))
                    d=esperado
                pon(i,d)
            elif k=='polo' or (m=='casco' and t in ('nylon','borde')):
                u=piezas[clave]
                for a,i in p['attributes'].items():pon(i,dat(h,c,u['attributes'][a]))
                pon(p['indices'],dat(h,c,u['indices']))
                for t in p.get('targets',[]):
                    i=t['POSITION']
                    largo=g['accessors'][p['attributes']['POSITION']]['count']
                    if g['accessors'][i]['count']!=largo:
                        assert not np.any(dat(g,b,i))
                        assert not any(i in indices(otra) for _,otra in partes(g) if otra is not p)
                        pon(i,np.zeros((largo,3)))
            else:continue
            editados.add(clave)
    else:
        from remate_vello import peina
        for clave,p in partes(g):
            if peina(clave,lambda k:dat(g,b,p['attributes'][k]),lambda k,v:pon(p['attributes'][k],v),nivel):editados.add(clave)
    nuevo=bytearray()
    for i,v in enumerate(g['bufferViews']):
        ini=v.get('byteOffset',0)
        datos=cambios.get(i,b[ini:ini+v['byteLength']])
        v.update(byteOffset=len(nuevo),byteLength=len(datos))
        nuevo+=datos
        nuevo+=bytes(-len(nuevo)%4)
    g['buffers'][0]['byteLength']=len(nuevo)
    cab=json.dumps(g,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    cab+=b' '*(-len(cab)%4)
    tmp=ruta.with_suffix('.provisional')
    with tmp.open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(cab)+len(nuevo),len(cab),b'JSON'))
        f.write(cab);f.write(struct.pack('<I4s',len(nuevo),b'BIN\0'));f.write(nuevo)
    h,c=lee(tmp)
    viejo,_=lee(original)
    for k in viejo.keys()-{'accessors','bufferViews','buffers'}:assert viejo[k]==h[k],k
    for clave,p in partes(h):
        if clave in editados:continue
        for i in indices(p):assert h['accessors'][i]['bufferView'] not in cambios
    for i,v in enumerate(viejo['bufferViews']):
        if i not in cambios:
            j=v.get('byteOffset',0);k=h['bufferViews'][i].get('byteOffset',0)
            assert b[j:j+v['byteLength']]==c[k:k+v['byteLength']]
    cantidad=lambda g:sum(g['accessors'][p['indices']]['count']//3 for _,p in partes(g))
    assert cantidad(h)<=dict(LOD0=90000,LOD1=40000,LOD2=15000).get(nivel,1000000)
    if n=="Genaro":assert cantidad(h)==cantidad(viejo)
    print(nombre,cantidad(h),'cambios',sorted(editados),'resto idéntico')
    tmp.replace(ruta)
for nivel in niveles:cambia(nivel)
