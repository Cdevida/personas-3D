#!/usr/bin/env python3
"""Saca todos los archivos de este documento: python3 extrae.py Como-se-hacen-las-personas.md NPC"""
import hashlib, re, sys
from pathlib import Path
texto = Path(sys.argv[1]).read_text(encoding='utf-8')
destino = Path(sys.argv[2] if len(sys.argv) > 2 else 'NPC').resolve()
patron = re.compile(r'^<!-- archivo: (\S+) (\w{64}) (\d) -->\n(~{6,})[^\n]*\n(.*?)\n\4$', re.S | re.M)
n = 0
for ruta, huella, salto, _, cuerpo in patron.findall(texto):
    datos = (cuerpo + '\n' * int(salto)).encode('utf-8')
    if hashlib.sha256(datos).hexdigest() != huella:
        sys.exit('No coincide ' + ruta)
    f = (destino / ruta).resolve()
    if destino not in f.parents:
        sys.exit('Ruta fuera de la carpeta ' + ruta)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(datos)
    if ruta.endswith('.sh'):
        f.chmod(0o755)
    n += 1
print(n, 'archivos en', destino)
