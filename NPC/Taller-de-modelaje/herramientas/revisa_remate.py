"""Verificación independiente en disco. Solo se permiten los atributos del encargo."""
from acabado_fila import *
carpeta=raiz.parent
nombres=['Almudena','Fabian','Asier','Maialen','Genaro','Alvaro']
def verifica(f):
    n,l=f.stem.split('_')[1:]
    ruta=Path('Personajes',n,'modelo',f.name)
    g,b=lee(f);h,c=lee(ruta)
    permitidos=set();vistas=set()
    persona=n in nombres[:2]
    if not persona and l=='cuerpo':assert f.read_bytes()==ruta.read_bytes()
    for k in g.keys()-{'accessors','buffers','bufferViews','materials'}:assert g[k]==h[k],k
    mat0=copy.deepcopy(g['materials'])
    if n=='Fabian':next(m for m in mat0 if m['name']=='cuerpo')['pbrMetallicRoughness']['baseColorFactor'][0]=1.
    assert mat0==h['materials']
    tri=0;dist=0
    for m in g['meshes']:
        for p in m['primitives']:
            k=material(g,p);nom=p['extras']['nombre']
            a=p['attributes']
            tri+=h['accessors'][p['indices']]['count']//3
            if k=='casquete':
                permitidos.add(a['NORMAL'])
                x=dat(h,c,a['POSITION']);nor=dat(h,c,a['NORMAL'])
                _,grupo,cuenta=np.unique(x.round(5),axis=0,return_inverse=True,return_counts=True)
                for i in np.flatnonzero(cuenta>1):
                    ns=nor[grupo.ravel()==i]
                    dist=max(dist,np.linalg.norm(ns[0]-ns,axis=1).max())
                assert dist<1e-5,dist
            if n in ('Asier','Genaro','Alvaro') and (nom=='polo' and k in ('cincha','boscoso') or nom=='casco' and k in ('nylon','borde')) or n=='Almudena' and m['name']=='cabello' and k=='ceja':
                permitidos.update(a.values());permitidos.add(p['indices'])
                permitidos.update(i for t in p.get('targets',[]) for i in t.values())
            if persona and k in ('cabeza','cuerpo'):
                i=g['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
                vistas.add(g['images'][g['textures'][i]['source']]['bufferView'])
            if persona and k in ('cabeza','pestanas','ojos','ceja_uip'):
                permitidos.add(a['POSITION'])
                if k in ('cabeza','pestanas'):
                    permitidos.update(t['POSITION'] for t in p['targets'][:3])
                    def cierre(dic,buf):return dat(dic,buf,a['POSITION'])+dat(dic,buf,p['targets'][0]['POSITION'])
                    zona=np.linalg.norm(dat(g,b,p['targets'][2]['POSITION']),axis=1)>.0007
                    if zona.any():assert np.max(abs(cierre(g,b)[zona]-cierre(h,c)[zona]))<.0009
    for i,ac in enumerate(g['accessors']):
        if i in permitidos:vistas.add(ac['bufferView'])
        else:assert ac==h['accessors'][i]
    for i in range(len(h['bufferViews'])):
        if i not in vistas:assert bruto(g,b,i)==bruto(h,c,i),i
    assert len(h['skins'][0]['joints'])==54 and h['scenes'][0]['extras']['percha']==1
    assert tri<=dict(LOD0=90000,LOD1=40000,LOD2=15000).get(l,1000000)
    return f'{f.name} · {tri} triángulos · '+(f'diferencia máxima de normales en costura {dist:.6f} · ' if l!='cuerpo' else '')+'resto idéntico'
if __name__=='__main__':
    filas=[]
    for n in nombres:
        for f in sorted(raiz.glob('UIP_'+n+'_*.glb')):
            filas.append(verifica(f));print(filas[-1],flush=True)
    assert len(filas)==30
    (carpeta/'informe.txt').write_text('\n'.join(filas)+'\n')
