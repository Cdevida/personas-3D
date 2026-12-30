"""Servidor de prueba de un solo modelo. No cambia la lista del visor abierto."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import servidor as s

if __name__=='__main__':
    modelo=s.NPC/'Reparto/Policia_Bruno/Policia_Bruno_LOD0.glb'
    s.ABIERTAS.append(modelo)
    version=dict(url=s.url(modelo),fecha=modelo.stat().st_mtime,mb=modelo.stat().st_size/1e6)
    s.lista=lambda:[dict(nombre='Bruno',oficio='Policia',fotos=[],cara=None,versiones=dict(LOD0=version))]
    s.ThreadingHTTPServer(('127.0.0.1',s.PUERTO),s.H).serve_forever()
