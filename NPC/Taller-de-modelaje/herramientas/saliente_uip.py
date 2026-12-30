"""Medir el espesor de pecho en reposo y copiarlo a las cinco versiones.

Ejemplo: python3 herramientas/saliente_uip.py UIP_Alvaro UIP_Asier --guardar
Sin --guardar solo informa. Se mide el cine con el paño simulado antes de
comprimirlo bajo el chaleco, en los mismos ejes que la animación reposo.
"""
import argparse
import json
import os
from pathlib import Path
import struct
import tempfile
import numpy as np


def leer(ruta):
    with ruta.open('rb') as f:
        cab = f.read(20)
        marca, version, largo, n, tipo = struct.unpack('<4sIII4s', cab)
        if (marca, version, largo, tipo) != (b'glTF', 2, ruta.stat().st_size, b'JSON'):
            raise ValueError(ruta)
        return json.loads(f.read(n)), f.read()


def extras(g):
    return g['scenes'][g.get('scene', 0)]['extras']


def medir(ruta, paño):
    g, binario = leer(ruta)

    def datos(i):
        a = g['accessors'][i]
        b = g['bufferViews'][a['bufferView']]
        n = dict(VEC3=3, VEC4=4, MAT4=16)[a['type']]
        t = np.dtype({5126:'<f4', 5121:'u1', 5123:'<u2'}[a['componentType']])
        inicio = 8 + b.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.ndarray((a['count'], n), t, binario, inicio,
                          strides=(b.get('byteStride', t.itemsize*n), t.itemsize))

    nodos = g['nodes']
    anim = next(a for a in g['animations'] if a['name'] == 'reposo')
    for canal in anim['channels']:
        d = canal['target']
        if d['path'] in ('rotation', 'translation'):
            nodos[d['node']][d['path']] = datos(anim['samplers'][canal['sampler']]['output'])[0]
    padres = {j:i for i, o in enumerate(nodos) for j in o.get('children', [])}

    def mundo(i):
        o = nodos[i]
        x, y, z, w = np.asarray(o.get('rotation', [0,0,0,1]), dtype=float)
        k = np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
        m = np.eye(4)
        m[:3,:3] += 2*(w*k + k@k)
        m[:3,3] = o.get('translation', [0,0,0])
        return mundo(padres[i])@m if i in padres else m

    piel = g['skins'][0]
    inv = datos(piel['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    giros = np.array([mundo(i) for i in piel['joints']]) @ inv
    alto = extras(g)['coronilla']
    # Desde encima de la hebilla hasta el borde superior de la placa.
    def frente(v):
        x,y,z = v.T
        zona = (abs(x)<.096*alto) & (y>.626*alto) & (y<.804*alto)
        return float(z[zona].max()) if zona.any() else -np.inf

    with np.load(paño) as p:
        x, y, z = p['v'].T
        base = frente(np.column_stack([x,z,-y]))
    equipo = {}
    for i, o in enumerate(nodos):
        if 'mesh' not in o:
            continue
        for p in g['meshes'][o['mesh']]['primitives']:
            nombre = p.get('extras', {}).get('nombre', o['name'])
            if nombre not in ('chaleco','placas','placa','radio','micro','portacargadores','rotulo_pecho'):
                continue
            a = p['attributes']
            v = datos(a['POSITION'])
            if 'JOINTS_0' in a:
                j, w = datos(a['JOINTS_0']), datos(a['WEIGHTS_0'])
                matriz = np.einsum('nk,nkij->nij', w, giros[j,:3,:])
                puntos = np.einsum('nij,nj->ni', matriz, np.column_stack([v,np.ones(len(v))]))
            else:
                # En la radio el origen está junto a los mandos. Por encima está la antena.
                if nombre == 'radio':
                    v = v[v[:,1]<=0]
                m = mundo(i)
                puntos = v@m[:3,:3].T + m[:3,3]
            equipo[nombre] = max(equipo.get(nombre,-np.inf), frente(puntos))
    espesor = round(max(equipo.values()) - base, 5)
    print(ruta.name, 'paño', round(base,5), {k:round(v,5) for k,v in equipo.items()}, 'salientePecho', espesor)
    if not 0 < espesor <= .15 or not any(k in equipo for k in ('chaleco','placas','placa')):
        raise ValueError('Revisar la selección de piezas del equipo')
    return espesor


def actualizar(ruta, nombre, valor, guardar):
    g, binario = leer(ruta)
    e = extras(g)
    if e['id'] != nombre or e['percha'] != 1:
        raise ValueError(ruta)
    if not guardar or e.get('salientePecho') == valor:
        return
    e['salientePecho'] = valor
    contenido = json.dumps(g, ensure_ascii=False, separators=(',',':')).encode()
    contenido += b' '*(-len(contenido)%4)
    cab = struct.pack('<4sIII4s',b'glTF',2,20+len(contenido)+len(binario),len(contenido),b'JSON')
    with tempfile.NamedTemporaryFile(dir=ruta.parent, delete=False) as f:
        temporal = Path(f.name)
        f.write(cab)
        f.write(contenido)
        f.write(binario)
    try:
        g2, b2 = leer(temporal)
        if g != g2 or binario != b2:
            raise ValueError('Cambios adicionales en '+str(ruta))
        os.chmod(temporal, ruta.stat().st_mode & 0o777)
        temporal.replace(ruta)
    finally:
        temporal.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modelos', nargs='+')
    parser.add_argument('--guardar', action='store_true')
    args = parser.parse_args()
    for nombre in args.modelos:
        carpeta = Path(__file__).resolve().parents[1]/'Personajes'/nombre.split('_',1)[1]
        rutas = [carpeta/'modelo'/f'{nombre}_{nivel}.glb' for nivel in ('cine','LOD0','LOD1','LOD2','cuerpo')]
        valor = medir(rutas[0], carpeta/'datos/polo.npz')
        for ruta in rutas:
            actualizar(ruta, nombre, valor, False)
        if args.guardar:
            for ruta in rutas:
                actualizar(ruta, nombre, valor, True)


if __name__ == '__main__':
    main()
