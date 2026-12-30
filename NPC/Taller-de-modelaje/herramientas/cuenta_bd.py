"""Verificación de las versiones entregadas y comparación del contrato GEO."""
from pathlib import Path
import json,struct
def cabecera(r):
    with r.open('rb') as f:
        tipo,version,largo,t,b=struct.unpack('<4sIIII',f.read(20))
        assert tipo==b'glTF' and version==2 and largo==r.stat().st_size
        return json.loads(f.read(t))
for n,ref in [('Beltran','Cosme'),('Dafne','Mireya')]:
    p=Path('Personajes',n)
    lineas=[]
    for v,tope in zip(['LOD0','LOD1','LOD2','cine','cuerpo'],[90000,40000,15000,1000000,1000000]):
        g,h=[cabecera(Path('Personajes',k,'modelo',f'GEO_{k}_{v}.glb')) for k in (n,ref)]
        for a,b in [(g['scenes'][0],h['scenes'][0]),*zip(g['nodes'],h['nodes'])]:
            assert set(a.get('extras',{}))==set(b.get('extras',{})),(n,v,a.get('name'))
        assert len(g['nodes'])==len(h['nodes'])
        assert len(g['skins'][0]['joints'])==54
        def tri(p):return g['accessors'][p['indices']]['count']//3
        total=sum(tri(p) for m in g['meshes'] for p in m['primitives'])
        pelo=sum(tri(p) for m in g['meshes'] for p in m['primitives'] if m.get('name')=='cabello' or p.get('extras',{}).get('nombre')=='pelo')
        assert total<=tope and (v!='LOD0' or pelo<=18000)
        lineas.append(f'{n} {v} {total} {pelo}')
    print(*lineas,sep='\n')
    (p/'datos/triangulos.txt').write_text('\n'.join(lineas)+'\n')
