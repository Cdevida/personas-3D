"""Junta cada persona en un solo GLB: texturas dentro (JPEG y PNG), giros en 16 bits y
los datos de los movimientos (velocidad, pisadas, avance) en los extras de la escena.

    python3 empaqueta.py <salida de la fábrica> <carpeta de personajes>
"""
import io, json, struct, sys
from pathlib import Path
import numpy as np
import conserva
from lectura import lee
from PIL import Image




def junta(origen, destino, lod):
    g, datos = lee(origen / f"lod{lod}.glb")
    vistas, trozos, largo = [], [], 0

    def pon(b, **mas):
        nonlocal largo
        relleno = -largo % 4
        trozos.append(b"\0" * relleno); largo += relleno
        vistas.append({"buffer": 0, "byteOffset": largo, "byteLength": len(b), **mas})
        trozos.append(b); largo += len(b)
        return len(vistas) - 1

    anterior=conserva.original(origen.name,lod)
    antiguo,binario=anterior
    ojos=conserva.brillo(g,datos)
    pares=conserva.movimientos(g,anterior)
    datos=bytearray(datos)
    if lod:
        conserva.reduce(g,datos,origen,lod)
    else:
        conserva.suaviza(g,datos)
        conserva.expresion(g,datos,origen,lod)
    if origen.name.endswith("Mateo"):conserva.gorra(g,datos)
    indices,mascara=conserva.recorte(g,datos)
    separar=g['meshes'][0]['primitives'][1]['indices']
    nueva = {}
    def vista(i):
        if i not in nueva:
            v = g["bufferViews"][i]; o = v.get("byteOffset", 0)
            nueva[i] = pon(datos[o:o + v["byteLength"]], **({"target": v["target"]} if "target" in v else {}))
        return nueva[i]
    for i, a in enumerate(g["accessors"]):
        if i in pares:
            ref=antiguo['accessors'][pares[i]].copy()
            v=antiguo['bufferViews'][ref['bufferView']]
            o=v.get('byteOffset',0)
            ref['bufferView']=pon(binario[o:o+v['byteLength']])
            g['accessors'][i]=ref
        elif i==separar:
            a.update(count=indices.size,bufferView=pon(indices.tobytes(),target=34963))
        elif "bufferView" in a:
            a["bufferView"] = vista(a["bufferView"])
        if "sparse" in a:
            for k in ("indices", "values"):
                a["sparse"][k]["bufferView"] = vista(a["sparse"][k]["bufferView"])
    for im in g["images"]:
        foto = Image.open(origen / im.pop("uri")); b = io.BytesIO()
        if im['name'].endswith('_head_normal'):
            from vello import relieve
            foto=relieve(foto,origen)
        if im['name'].endswith('_head_surface'):
            from vello import mate
            foto=mate(foto)
        if im['name'].endswith('_head_color'):
            from vello import pinta
            foto=pinta(conserva.iluminacion(foto,origen),origen)
        if '_head_' not in im['name'] and 'opacity' not in im['name']:
            if im['name'].endswith('_surface'):
                pix=np.array(foto)
                iris=np.asarray(ojos.resize(foto.size))>0
                pix[:,:,1][iris]=np.maximum(122,pix[:,:,1][iris])
                foto=Image.fromarray(pix)
            foto=Image.composite(foto,Image.new(foto.mode,foto.size),mascara.resize(foto.size,Image.Resampling.NEAREST))
        if "opacity" in im["name"]:
            foto.save(b, "PNG", optimize=True); im["mimeType"] = "image/png"
        else:
            fino = im["name"].endswith("color") or im["name"].endswith("normal")
            foto.convert("RGB").save(b, "JPEG", quality=93 if fino else 88, subsampling=0); im["mimeType"] = "image/jpeg"
        im["bufferView"] = pon(b.getvalue())
    g['scenes'][0]['extras']=antiguo['scenes'][0]['extras']
    clips=g['animations']
    assert len(clips)==len(antiguo['animations'])
    conserva.ropa(g,anterior,pon,lod)
    from cabello import peina
    peina(g,pon,origen,lod)
    g["bufferViews"], g["buffers"] = vistas, [{"byteLength": largo}]
    g["asset"] = {"version": "2.0", "generator": "npc-generator + open-city tools/npcs, adaptado",
                  "copyright": "Ver CREDITOS.md: Google GNM (Apache-2.0), Microsoft Rocketbox (MIT), Lee Perry-Smith (CC BY 3.0) y otros"}
    bin_ = b"".join(trozos); bin_ += b"\0" * (-len(bin_) % 4)
    txt = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode(); txt += b" " * (-len(txt) % 4)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(txt) + len(bin_)) + struct.pack("<I4s", len(txt), b"JSON") + txt + struct.pack("<I4s", len(bin_), b"BIN\0") + bin_)
    print(destino.name, round(destino.stat().st_size / 1e6, 1), "MB", len(clips), "movimientos")


salida, personajes = map(Path, sys.argv[1:3])
for p in sorted(salida.iterdir()):
    if (p / "ficha.json").exists() and (len(sys.argv)<5 or p.name in sys.argv[4:]):
        for lod in ((0,) if "--prueba" in sys.argv else (1,2) if "--lejos" in sys.argv else (0,1,2)):
            junta(p, personajes / p.name / f"{p.name}_LOD{lod}.glb", lod)
