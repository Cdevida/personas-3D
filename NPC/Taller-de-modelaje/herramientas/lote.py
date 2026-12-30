"""Cierra Blender sin esperar al servidor de audio de la sesión de escritorio."""
import os,sys,runpy,traceback
try:
    ruta=sys.argv.pop(sys.argv.index('--')+1)
    runpy.run_path(ruta,run_name='__main__')
except BaseException:
    traceback.print_exc()
    sys.stderr.flush();os._exit(1)
sys.stdout.flush();sys.stderr.flush();os._exit(0)
