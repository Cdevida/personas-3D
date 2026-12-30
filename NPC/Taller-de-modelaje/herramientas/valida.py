"""Relee el binario, comprueba los canales de reposo y las piezas separables."""
from pathlib import Path
from fichero import ficha,carpeta
import sys
sys.argv=sys.argv[:1]
from comprueba import lee,dat,mat,np,json
base=json.load(open(Path(carpeta).parents[1]/'Visor/reposo-hm08.json'))[ficha.sexo.lower()]['huesos']
def valida(archivo):
    g,b=lee(archivo);nd=g['nodes'];nodos={o['name']:o for o in nd}
    for i in g['skins'][0]['joints']:
        assert np.allclose(nd[i]['rotation'],base[nd[i]['name']],atol=1.e-6)
    assert g['scenes'][0]['extras']['percha']==1
    assert g['scenes'][0]['extras']['edad']==ficha.edad
    assert len(g['skins'][0]['joints'])==54
    assert g['meshes'][0]['extras']['targetNames']=='parpadeo entornar ojos_abiertos mira_izq mira_der mira_arriba mira_abajo abrir sonrisa labios_o labios_anchos labio_alto labio_bajo cejas_altas cejas_bajas disgusto corr_espalda'.split()
    anim={a['name']:a for a in g['animations']}
    assert {'reposo','manos_a_la_espalda','reposo_vivo','reir','sonreir'}<=set(anim)
    for s in anim['reposo_vivo']['samplers']:
        t=dat(g,b,s['input']).ravel();y=dat(g,b,s['output']).reshape(len(t),-1)
        assert len(t)==721 and np.allclose(t,np.arange(721)/60)
        assert np.allclose(y[0],y[-1],atol=1e-6) and np.isfinite(y).all()
    tri=sum(g['accessors'][p['indices']]['count']//3 for m in g['meshes'] for p in m['primitives'])
    nivel=archivo.stem.split('_')[-1]
    piezas={p['extras']['nombre'] for m in g['meshes'] for p in m['primitives']}
    assert tri<=dict(LOD0=90000,LOD1=40000,LOD2=15000).get(nivel,1000000),(archivo,tri)
    if nivel=='cuerpo':
        assert {'tirantes','corto'}<=piezas and not {'gorra','polo','radio'}&piezas
    elif ficha.oficio=='GEO':
        from control_geo import valida_equipo
        valida_equipo(g,nodos,piezas,anim,dat,b)
    elif ficha.oficio=='UIP':
        assert g['scenes'][0]['extras']['servicio']=='UIP'
        assert {'pelo','camisola','pantalón cargo','cinturón','rodilleras','chaleco','parche','guantes','casco','visera','porra','funda','pistola_en_funda'}<=piezas
        equipo={'guantes','casco','visera','defensa','funda','pistola_en_funda','tahalí','cabello'}
        if ficha.escudo:equipo.add('escudo')
        if ficha.capitan:equipo.add('radio')
        assert len({nodos[k]['mesh'] for k in equipo})==len(equipo)
        assert ('escudo' in nodos)==ficha.escudo and ('radio' in piezas)==ficha.capitan
        assert nodos['visera']['extras']['anguloAbierta']==-96
        assert {'unidad','policia'}<={m['name'] for m in g['materials']}
    elif getattr(ficha,'barrio',False):
        from azahar_control import revisa
        revisa(g,nodos,piezas,anim,ficha)
    elif getattr(ficha,'civil',False):
        from civil_control import revisa
        revisa(g,nodos,piezas,anim,ficha.sexo)
    elif getattr(ficha,'suap',False) or getattr(ficha,'militar',False):
        assert {'pelo','camisola' if getattr(ficha,'militar',False) else 'polo','pantalón cargo','cinturón','radio'}<=piezas
        assert not {'funda','porra','pistola_en_funda','gorra'}&(piezas|nodos.keys())
        assert 'sacar_la_pistola' not in anim
        r=g['meshes'][nodos['radio']['mesh']]
        v=np.concatenate([dat(g,b,p['attributes']['POSITION']) for p in r['primitives']])
        assert r['name']=='radio' and abs(v.min(0)+v.max(0)).max()<1.e-5
    else:
        pista=anim['sacar_la_pistola']
        moviles=set()
        for canal in pista['channels']:
            objeto=nd[canal['target']['node']]
            s=pista['samplers'][canal['sampler']]
            t=dat(g,b,s['input']).ravel()
            y=dat(g,b,s['output']).reshape(len(t),-1)
            assert len(t)==253 and np.allclose(t,np.arange(253)/60)
            assert np.isfinite(y).all() and np.allclose(y[0],y[-1],atol=1.e-5)
            if objeto['name']=='pistola_en_funda':
                tipo=canal['target']['path']
                moviles.add(tipo)
                assert np.allclose(y[0],objeto[tipo],atol=1.e-5)
                assert np.max(np.linalg.norm(y-y[0],axis=1))>.15
        assert moviles=={'rotation','translation'}
        assert {'gorra','pelo','polo','pantalón cargo','cinturón'}<=piezas
        assert {'radio','funda','pistola_en_funda','mano_al_desenfundar','porra','mano_a_la_porra'}<=nodos.keys()
        r=g['meshes'][nodos['radio']['mesh']]
        v=np.concatenate([dat(g,b,p['attributes']['POSITION']) for p in r['primitives']])
        assert r['name']=='radio' and abs(v.min(0)+v.max(0)).max()<1.e-5
    print(archivo.name,tri,'base, piezas y bucle correctos')

# Un nivel incorrecto no debe ocultar el resultado de los demás.
if __name__=='__main__':
    errores=0
    for archivo in sorted((Path(carpeta)/'modelo').glob('*.glb')):
        try:
            valida(archivo)
        except AssertionError as fallo:
            import traceback
            errores+=1
            print(archivo.name,'FALLO',traceback.extract_tb(fallo.__traceback__)[-1].line,str(fallo))
    if errores:sys.exit(1)
