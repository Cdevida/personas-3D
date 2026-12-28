"""Geometría en XZ. Para las cajas se deja margen también en las esquinas."""
import json,math,struct
from pathlib import Path
def libre(a,b,o,m=.45):
    x,z=a['x']-o['x'],a['z']-o['z']
    u,v=b['x']-a['x'],b['z']-a['z']
    if o['tipo']=='circulo':
        t=min(1,max(0,-(x*u+z*v)/(u*u+v*v or 1)))
        return math.hypot(x+t*u,z+t*v)>=o['radio']+m
    c,s=math.cos(o['yaw']),math.sin(o['yaw'])
    inicio,fin=0,1
    for p,d,h in [(x*c-z*s,u*c-v*s,o['ancho']/2+m),(x*s+z*c,u*s+v*c,o['fondo']/2+m)]:
        if abs(d)<1e-10:
            if abs(p)>h: return True
        else:
            t,r=(-h-p)/d,(h-p)/d
            inicio,fin=max(inicio,min(t,r)),min(fin,max(t,r))
            if inicio>fin: return True
    return False
def limpio(a,b,obs,m=.45): return all(libre(a,b,o,m) for o in obs)
def trazar(datos):
    obs=datos['obstaculos']
    puntos=datos['puntos']=[]
    def nuevo(x,z):
        a=dict(id='p'+str(len(puntos)+1),x=x,z=z,vecinos=[])
        if limpio(a,a,obs,.48): puntos.append(a)
    for z in [-9,-7.4,-5.1,-3,-1,1.3,3.55,5.55]:
        for x in range(-15,20,2): nuevo(x,z)
    nuevo(3,4.8)
    for x in [9.5,11.5,13.5,15,17]: nuevo(x,6.58)
    for z in [6.65,7.65,10,12.41,13.43]: nuevo(6,z)
    for x in range(-19,20,2): nuevo(x,13.43)
    for i,a in enumerate(puntos):
        for b in puntos[:i]:
            if max(a['z'],b['z'])>6.7 and a['z']!=b['z'] and (a['x']!=6 or b['x']!=6): continue
            if math.hypot(a['x']-b['x'],a['z']-b['z'])<3.51 and limpio(a,b,obs,.46):
                a['vecinos'].append(b['id'])
                b['vecinos'].append(a['id'])
    datos['patrulla']=[p['id'] for p in puntos if p['z']==3.55 and -6<p['x']<8]
    vuelta=[p for p in puntos if p['z'] in (4.8,5.55) and -6<p['x']<8]
    datos['patrulla']+=[p['id'] for p in sorted(vuelta,key=lambda a:-a['x'])]
def geometria():
    bruto=Path('Calle.glb').read_bytes()
    assert len(bruto)<25_000_000 and bruto[:4]==b'glTF'
    largo=struct.unpack_from('<I',bruto,12)[0]
    g=json.loads(bruto[20:20+largo])
    assert len(g['scenes'])==1 and len(g['meshes'])<60
    assert 'KHR_lights_punctual' not in g.get('extensionsUsed',[])
    assert all('bufferView' in i and 'uri' not in i for i in g['images'])
    assert all('uri' not in b for b in g['buffers'])
    assert all(not set(n).intersection(['matrix','rotation','scale','translation']) for n in g['nodes'])
    def leer(i):
        a=g['accessors'][i]
        b=g['bufferViews'][a['bufferView']]
        fmt='<'+{5126:'fff',5123:'H',5125:'I',5121:'B'}[a['componentType']]
        inicio=28+largo+b.get('byteOffset',0)+a.get('byteOffset',0)
        paso=b.get('byteStride',struct.calcsize(fmt))
        return [struct.unpack_from(fmt,bruto,inicio+j*paso) for j in range(a['count'])]
    total=0
    tapas=[]
    for m in g['meshes']:
        for p in m['primitives']:
            assert p.get('mode',4)==4
            total+=g['accessors'][p['indices']]['count']//3
            pos=g['accessors'][p['attributes']['POSITION']]
            for eje,limite in [(0,20),(2,14)]:
                assert -limite-.0001<=pos['min'][eje]<=pos['max'][eje]<=limite+.0001
            if m['name'] in ('Baldosa','Asfalto'):
                altura=0 if m['name']=='Baldosa' else -.12
                assert abs(pos['max'][1]-altura)<1e-6
            if m['name']!='Madera': continue
            v=leer(p['attributes']['POSITION'])
            indices=leer(p['indices'])
            for i in range(0,len(indices),3):
                a,b,c=(v[j] for j, in indices[i:i+3])
                if abs(a[1]-b[1])+abs(a[1]-c[1])<1e-6: tapas.append((a,b,c))
    assert total<250000
    print(len(bruto),'bytes,',len(g['meshes']),'mallas,',total,'triángulos')
    return tapas
def asiento(s,tapas):
    def lado(p,q):
        return (q[0]-p[0])*(s['z']-p[2])-(q[2]-p[2])*(s['x']-p[0])
    alturas=[]
    for a,b,c in tapas:
        if (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2])<=0: continue
        if max(lado(a,b),lado(b,c),lado(c,a))<=1e-7: alturas.append(a[1])
    assert alturas and abs(max(alturas)-s['altura'])<1e-5,(s,alturas)
def comprobar():
    tapas=geometria()
    d=json.loads(Path('Calle.json').read_text())
    obs=d['obstaculos']
    puntos={a['id']:a for a in d['puntos']}
    assert len(puntos)==len(d['puntos'])>=25
    vistos=set()
    pila=[next(iter(puntos))]
    while pila:
        i=pila.pop()
        if i in vistos: continue
        vistos.add(i)
        a=puntos[i]
        for j in a['vecinos']:
            b=puntos[j]
            assert i!=j and i in b['vecinos'] and limpio(a,b,obs),(i,j)
            pila.append(j)
    assert len(vistos)==len(puntos),puntos.keys()-vistos
    ruta=d['patrulla']
    for i,j in zip(ruta,ruta[1:]+ruta[:1]): assert j in puntos[i]['vecinos'],(i,j)
    print(len(obs),'obstáculos,',len(vistos),'puntos conectados,',sum(len(p['vecinos']) for p in puntos.values())//2,'tramos simétricos con margen de 45 cm')
    bancos=0
    for o in d['objetos']:
        sitios=o['sitios']
        assert sitios
        if o['tipo']=='banco':
            bancos+=1
            assert len(sitios)==3
            for i,s in enumerate(sitios):
                asiento(s,tapas)
                frente=dict(x=s['x']+math.sin(s['yaw'])*.87,z=s['z']+math.cos(s['yaw'])*.87)
                assert any(math.hypot(frente['x']-a['x'],frente['z']-a['z'])<3 and limpio(frente,a,obs) for a in puntos.values()),s
                assert sum(not libre(s,s,b,0) for b in obs)==1
                for t in sitios[:i]: assert math.hypot(s['x']-t['x'],s['z']-t['z'])>=.55
        else:
            for s in sitios:
                assert limpio(s,s,obs,.45),(o['id'],s,[b for b in obs if not libre(s,s,b)])
                assert any(math.hypot(s['x']-a['x'],s['z']-a['z'])<3 and limpio(s,a,obs) for a in puntos.values()),o['id']
    assert bancos==3
    for e in d['entradas']: assert limpio(e,e,obs)
    print(len(d['objetos']),'objetos,',sum(len(o['sitios']) for o in d['objetos']),'sitios válidos, 9 alturas contrastadas con la madera del GLB')
if __name__=='__main__': comprobar()
