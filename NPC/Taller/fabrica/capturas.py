"""Pasa las capturas de Microsoft Rocketbox (MIT) a un JSON por movimiento.

    blender -b --factory-startup --python-exit-code 1 -P capturas.py -- <parte> <partes>

Deriva de `tools/npcs/animaciones.py` de Open City (GPL-2.0, Nico Rueda), con tres
cambios: guarda aparte el avance de los movimientos que no son cíclicos, cierra los
bucles repartiendo la diferencia (sin tirón) y apunta cuándo pisa cada pie.
"""
import json, re, struct, sys, tempfile
from pathlib import Path
import bpy
import numpy as np

AQUI = Path(__file__).resolve().parent
ORIGEN, SALIDA = AQUI.parent / "capturas", AQUI / "movimientos"
BONE = re.compile(r"Bip01 (Pelvis|Spine\d?|Neck|Head|[RL] (Thigh|Calf|Foot|Toe0|Clavicle|UpperArm|Forearm|Hand|Finger\d[12]?))")
# Se reproducen una vez; los demás se repiten.
SUELTOS = {"arrancar_a_andar", "pararse", "arrancar_a_correr", "frenar", "de_andar_a_correr", "de_correr_a_andar"}


def convierte(fbx, carpeta):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(fbx))
    bpy.context.scene.render.fps = 30
    destino = carpeta / "c.glb"
    bpy.ops.export_scene.gltf(filepath=str(destino), export_format="GLB", export_optimize_animation_size=False)
    d = destino.read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    return json.loads(d[20:20 + n]), d[28 + n:]


def por(a, b):
    ax, ay, az, aw = a.T
    bx, by, bz, bw = b.T
    return np.stack([aw*bx + ax*bw + ay*bz - az*by, aw*by - ax*bz + ay*bw + az*bx,
                     aw*bz + ax*by - ay*bx + az*bw, aw*bw - ax*bx - ay*by - az*bz], axis=1)


def girado(q, v):
    lado = 2 * np.cross(q[:, :3], v)
    return v + q[:, 3:] * lado + np.cross(q[:, :3], lado)


def cierra(q, tramo):
    """Reparte la diferencia entre el final y el principio en los últimos momentos."""
    q = q.copy()
    for i in range(1, len(q)):
        if q[i] @ q[i-1] < 0:
            q[i] = -q[i]
    fin = q[0] if q[-1] @ q[0] >= 0 else -q[0]
    peso = np.clip((np.arange(len(q)) - (len(q) - 1 - tramo)) / tramo, 0, 1)
    peso = peso * peso * (3 - 2 * peso)
    q = q + np.outer(peso, fin - q[-1])
    return q / np.linalg.norm(q, axis=1, keepdims=True)


def lee(fbx, nombre, viaja, carpeta):
    g, datos = convierte(fbx, carpeta)

    def nums(i):
        a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]
        w = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(datos, "<f4", a["count"] * w, v.get("byteOffset", 0) + a.get("byteOffset", 0)).astype(float).reshape(-1, w)

    nodos = g["nodes"]
    padre = {h: k for k, n in enumerate(nodos) for h in n.get("children", [])}
    clip = max(g["animations"], key=lambda c: len(c["channels"]))
    t = max((nums(s["input"])[:, 0] for s in clip["samplers"]), key=len)
    mov = {}
    for c in clip["channels"]:
        s = clip["samplers"][c["sampler"]]
        val = nums(s["output"])
        if len(val) != len(t):
            val = np.stack([np.interp(t, nums(s["input"])[:, 0], col) for col in val.T], axis=1)
        mov[c["target"]["node"], c["target"]["path"]] = val
    base = {"rotation": [0, 0, 0, 1], "translation": [0, 0, 0], "scale": [1, 1, 1]}
    propio = lambda k, p: mov.get((k, p), np.tile(np.array(nodos[k].get(p, base[p]), float), (len(t), 1)))
    memo = {}

    def mundo(k):
        if k not in memo:
            q, x, e = (propio(k, p) for p in base)
            if k in padre:
                Q, X, E = mundo(padre[k])
                q, x, e = por(Q, q), X + girado(Q, E * x), e * E
            memo[k] = q, x, e
        return memo[k]

    num = {n.get("name"): k for k, n in enumerate(nodos)}
    pelvis = mundo(num["Bip01 Pelvis"])[1].copy()
    pies = {l: mundo(num[f"Bip01 {l} Foot"])[1] for l in "LR"}
    puntas = {l: mundo(num[f"Bip01 {l} Toe0"])[1] for l in "LR"}
    dura = t[-1] - t[0]
    ido = pelvis[-1] - pelvis[0]
    suelto = nombre in SUELTOS
    sal = {"viaja": viaja, "bucle": not suelto, "segundos": round(float(dura), 4), "rumbo": round(float(np.arctan2(ido[0], ido[2])), 4)}
    if viaja:
        sal["velocidad"] = round(float(np.hypot(ido[0], ido[2]) / dura), 4)
        # Pisada: el pie está más adelante respecto a la pelvis.
        for l, lado in (("L", "izq"), ("R", "der")):
            d = pies[l][:, 2] - pelvis[:, 2]
            sal["pisa_" + lado] = [round(float(t[i] - t[0]), 3) for i in range(1, len(d) - 1)
                                   if d[i] >= d[i-1] and d[i] > d[i+1] and d[i] > .5 * d.max()]
        if suelto:
            z = pelvis[:, 2] - pelvis[0, 2]
            k = np.hanning(17); k /= k.sum()
            lisa = np.convolve(np.pad(z, 8, mode="reflect", reflect_type="odd"), k, "valid")
            lisa -= lisa[0]
            sal["avance"] = lisa.round(4).tolist()
            pelvis[:, 2] -= lisa
            pelvis[:, 0] -= np.linspace(0, ido[0], len(t))
        else:
            pelvis -= np.outer((t - t[0]) / dura, ido * [1, 0, 1])
    paso = 1 if viaja else 2
    cuales = list(range(0, len(t) - 1, paso)) + [len(t) - 1]
    tramo = min(12, len(t) // 5)
    giros = {}
    for n, k in num.items():
        if n and BONE.fullmatch(n):
            q = mundo(k)[0] if n == "Bip01 Pelvis" else propio(k, "rotation")
            q = q / np.linalg.norm(q, axis=1, keepdims=True)
            if not suelto:
                q = cierra(q, tramo)
            giros[n] = q[cuales].round(5).tolist()
    if not suelto:
        w = np.clip((np.arange(len(t)) - (len(t) - 1 - tramo)) / tramo, 0, 1)
        salto = float(np.linalg.norm(pelvis[-1] - pelvis[0]))
        pelvis += np.outer(w * w * (3 - 2 * w), pelvis[0] - pelvis[-1])
        sal["salto_cm"] = round(salto * 100, 1)
    sal["speed"] = sal.get("velocidad", 0)
    sal["punta_max"] = round(float(max(puntas[l][:, 1].max() for l in "LR")), 3)
    sal["times"] = (t[cuales] - t[0]).round(4).tolist()
    sal["pelvis"] = pelvis[cuales].round(5).tolist()
    sal["turns"] = giros
    return sal


parte, partes = map(int, sys.argv[sys.argv.index("--") + 1:])
SALIDA.mkdir(exist_ok=True)
lista = [l.split() for l in (ORIGEN / "lista.txt").read_text().splitlines() if l.strip()]
tareas = [(s, n, tipo) for n, tipo, *_ in lista for s in "fm"][parte::partes]
with tempfile.TemporaryDirectory() as c:
    for s, n, tipo in tareas:
        r = lee(ORIGEN / f"{s}__{n}.fbx", n, tipo == "xy", Path(c))
        (SALIDA / f"{s}__{n}.json").write_text(json.dumps(r, separators=(",", ":")))
        print("OK", s, n, r["segundos"], "s", r.get("velocidad", ""), "m/s" if tipo == "xy" else "", "rumbo", r["rumbo"], "salto", r.get("salto_cm"), "pisa", r.get("pisa_izq"), r.get("pisa_der"), len(r["turns"]), flush=True)
