"""Contrato de las prendas de barrio, además de la validación del esqueleto común."""
def revisa(g,nodos,piezas,anim,ficha):
    prendas=({"blusa","falda","zapatillas"} if ficha.sexo=="M" else {"polo","pantalón","náuticos"}) if getattr(ficha,"patio",False) else {"camiseta","vaquero","zapatillas"}
    if getattr(ficha,'plaza',False):
        prendas={"blusa","falda","sandalias"} if ficha.sexo=="M" else {"camisa","pantalón","botines"}
    assert prendas|{"pelo"}<=piezas
    assert 'sacar_la_pistola' not in anim
    assert g['scenes'][0]['extras']['id'].startswith(ficha.oficio+'_')
    if ficha.rinonera:
        nodo=nodos['riñonera']
        assert nodo['skin']==0 and nodo['mesh']!=0
        for i,m in enumerate(g['meshes']):
            assert all((p['extras']['nombre']=='riñonera')==(i==nodo['mesh']) for p in m['primitives'])
        for a in anim.values():
            pesos={c['target']['node'] for c in a['channels'] if c['target']['path']=='weights'}
            if 1 in pesos:assert g['nodes'].index(nodo) in pesos
    elif getattr(ficha,'plaza',False):
        accesorio='madera' if ficha.sexo=='M' else 'correa'
        assert 'joyas' in piezas and accesorio in {m['name'] for m in g['materials']}
    else:
        assert 'joyas' in piezas and 'oro' in {m['name'] for m in g['materials']}
