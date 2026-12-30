"""Verificar el contrato de equipo leyendo los cinco archivos y cotejar Estudio con las fotos."""
from pathlib import Path
import json,struct,sys
import numpy as np
from PIL import Image,ImageOps

def comprueba(p,nombre):
    niveles=['LOD0','LOD1','LOD2','cine','cuerpo']
    salientes=set()
    for nivel in niveles:
        ruta=p/'modelo'/f'GEO_{nombre}_{nivel}.glb'
        with ruta.open('rb') as f:
            f.seek(12)
            longitud=struct.unpack('<I',f.read(4))[0]
            f.seek(20)
            g=json.loads(f.read(longitud))
        e=g['scenes'][0]['extras']
        assert e['percha']==1 and e['id']=='GEO_'+nombre and 0<e['salientePecho']<=.15
        salientes.add(e['salientePecho'])
        assert len(g['skins'][0]['joints'])==54
        if nivel=='cuerpo':continue
        nodos=g['nodes']
        ids={}
        for k in ['casco','cabello','guantes','pasamontañas','gafas','radio','funda']:
            i,=[j for j,o in enumerate(nodos) if o['name']==k]
            ids[k]=i
            assert 'mesh' in nodos[i]
        assert nodos[ids['casco']]['extras']['recoger']=='cabello.corr_casco'
        assert all(ids[k] in nodos[7]['children'] for k in ['casco','cabello','gafas'])
        assert ids['radio'] in nodos[5]['children']
        radio=nodos[ids['radio']]['extras']
        assert radio['hueso']==3 and np.shape(radio['reposo'])==(4,4)
        def desplazamiento(k,canal):
            m=g['meshes'][nodos[ids[k]]['mesh']]
            i=m['extras']['targetNames'].index(canal)
            a=[g['accessors'][t['targets'][i]['POSITION']] for t in m['primitives']]
            return max(np.linalg.norm(d[l]) for d in a for l in ['min','max'])
        boca=desplazamiento('pasamontañas','abrir')
        pelo=desplazamiento('cabello','corr_casco')
        print(nivel,'apertura y recogido, máximos por componente en mm',round(boca*1000,2),round(pelo*1000,2))
        assert boca>.001 and pelo>.001
    assert len(salientes)==1

def pares(p):
    d=p/'laminas'
    cara=Image.open(d/'visor-geo-cara.jpg')
    uniforme=Image.open(d/'visor-geo-uniforme.jpg')
    def guarda(n,im,caja):
        foto=Image.open(next((p/'fotos').glob(n+'-*.png'))).convert('RGB')
        vista=im.crop(caja)
        if n=='09':foto=foto.crop((0,0,foto.width//3,foto.height))
        if n=='07':foto=foto.crop((0,0,foto.width//2,foto.height))
        if n=='01':foto=foto.crop((0,0,foto.width//3,foto.height))
        w,h=vista.size
        lamina=Image.new('RGB',(2*w+4,h),'#858585')
        foto=ImageOps.contain(foto,(w,h))
        lamina.paste(foto,((w-foto.width)//2,(h-foto.height)//2))
        lamina.paste(vista,(w+4,0))
        lamina.save(d/('visor-foto-'+n+'.jpg'),quality=96)
    guarda('01',uniforme,(0,0,598,1094))
    guarda('07',uniforme,(0,1117,598,1715))
    guarda('03',cara,(1201,618,1799,1216))
    guarda('09',cara,(0,0,598,598))

if __name__=='__main__':
    nombre=sys.argv[1]
    p=Path('Personajes')/nombre
    comprueba(p,nombre)
    pares(p)

def valida_equipo(g,nodos,piezas,anim,dat,b):
    assert g['scenes'][0]['extras']['servicio']=='GEO'
    assert {'pelo','camisola','pantalón cargo','cinturón','rodilleras','chaleco','parche','guantes','casco','gafas','pasamontañas','funda','pistola_en_funda','radio'}<=piezas
    assert not {'porra','gorra','escudo','visera'}&piezas
    equipo=['guantes','casco','gafas','pasamontañas','cabello','funda','pistola_en_funda','radio']
    assert len({nodos[k]['mesh'] for k in equipo})==len(equipo)
    assert 'sacar_la_pistola' not in anim
    assert {'unidad','policia'}<={m['name'] for m in g['materials']}
    r=g['meshes'][nodos['radio']['mesh']]
    v=np.concatenate([dat(g,b,p['attributes']['POSITION']) for p in r['primitives']])
    assert r['name']=='radio' and abs(v.min(0)+v.max(0)).max()<1.e-5
