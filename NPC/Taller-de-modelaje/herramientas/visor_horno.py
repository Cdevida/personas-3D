"""Sirve solo los ficheros de prueba al visor local durante una captura."""
from http.server import HTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import threading,subprocess,sys
raiz=Path('Registro/pelo-horneado').resolve()
class Copia(SimpleHTTPRequestHandler):
    def __init__(self,*args):super().__init__(*args,directory=str(raiz))
    def send_head(self):
        p=Path(self.translate_path(self.path)).resolve()
        if not p.is_relative_to(raiz) or not p.is_file() or p.suffix not in ('.glb','.png','.jpg'):
            self.send_error(404)
            return
        return super().send_head()
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin','http://127.0.0.1:8931')
        super().end_headers()
with HTTPServer(('127.0.0.1',0),Copia) as servidor:
    threading.Thread(target=servidor.serve_forever,daemon=True).start()
    salida,codigo,an,al=sys.argv[1:]
    codigo="const base='http://127.0.0.1:%s/';"%servidor.server_port+codigo
    subprocess.run(['node','Visor/pruebas/captura.mjs',str(raiz/salida),codigo,an,al],check=True)
