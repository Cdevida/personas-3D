"""Contraste independiente de accesorios, brazos, animaciones y resto del binario después de la sustitución."""
from pathlib import Path
from comprueba import lee,dat,np

registro=Path('Registro/antes-de-las-piernas')
def cuenta(g):
    return sum(g['accessors'][p['indices']]['count']//3 for m in g['meshes'] for p in m['primitives'])

def comprueba(p):
    g,b=lee(p)
    n,nivel=p.stem.split('_')[1:]
    total=cuenta(g)
    assert total<=dict(LOD0=90000,LOD1=40000,LOD2=15000).get(nivel,1000000)
    assert len(g['skins'][0]['joints'])==54
    assert g['scenes'][0]['extras']['percha']==1
    assert g['scenes'][0]['extras']['servicio']=='UIP'
    assert 'salientePecho' in g['scenes'][0]['extras']
    detalle='Sin equipo'
    if nivel!='cuerpo':
        placas=[a for a in g['meshes'][0]['primitives'] if g['materials'][a['material']]['name']=='carbon_uip']
        assert len(placas)==1
        a=placas[0]
        j=dat(g,b,a['attributes']['JOINTS_0'])[:,0]
        assert set(j)=={6,7,29,30}
        v=dat(g,b,a['attributes']['POSITION'])
        t=dat(g,b,a['indices']).reshape(-1,3)
        assert np.isfinite(v).all() and np.all(j[t]==j[t[:,:1]])
        assert np.allclose(np.linalg.norm(dat(g,b,a['attributes']['NORMAL']),axis=1),1,atol=.0001)
        detalle='Protecciones en ambos muslos y pantorrillas'
        if n!='Alvaro':
            escudo=next(m for m in g['meshes'] if m['name']=='escudo')
            tablero=next(a for a in escudo['primitives'] if g['materials'][a['material']]['name']=='canto')
            altura=np.ptp(dat(g,b,tablero['attributes']['POSITION'])[:,1])
            assert abs(altura-1.070)<.002,altura
            detalle+=f', escudo {altura:.3f} m'
    if n not in ('Almudena','Fabian'):
        original=registro/p.name
        if nivel=='cuerpo':
            assert original.read_bytes()==p.read_bytes()
        else:
            antes,datos=lee(original)
            assert b.startswith(datos)
            for k,v in antes.items():
                if k in ('images','textures','materials','bufferViews','accessors'):assert v==g[k][:len(v)]
                elif k not in ('meshes','buffers'):assert v==g[k]
            assert antes['meshes'][1:]==g['meshes'][1:]
            actuales=g['meshes'][0]['primitives'][:-1]
            for a in antes['meshes'][0]['primitives']:
                if a['extras']['nombre']!='rodilleras' or antes['materials'][a['material']]['name'] in ('cincha','guante'):
                    assert a==actuales.pop(0)
                    continue
                j=dat(antes,datos,a['attributes']['JOINTS_0'])[:,0]
                t=dat(antes,datos,a['indices']).reshape(-1,3)
                brazos=t[~np.isin(j[t[:,0]],[6,7,29,30])]
                if len(brazos):
                    nuevo=actuales.pop(0)
                    assert dict(nuevo,indices=a['indices'])==a
                    assert np.array_equal(dat(g,b,nuevo['indices']).ravel(),brazos.ravel())
            assert not actuales
        detalle+=', resto idéntico'
    return f'{p.name} · {total} triángulos · {detalle}'

if __name__=='__main__':
    filas=[]
    for n in ('Almudena','Fabian','Alvaro','Asier','Maialen','Genaro'):
        archivos=sorted(Path('Personajes',n,'modelo').glob('UIP_*.glb'))
        assert len(archivos)==5
        for p in archivos:
            filas.append(comprueba(p))
            print(filas[-1],flush=True)
    (registro/'informe.txt').write_text('\n'.join(filas)+'\n')
