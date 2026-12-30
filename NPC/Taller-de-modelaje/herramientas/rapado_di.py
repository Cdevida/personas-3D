"""Elegir el rapado de estudio por peinado, independiente de la barba."""
import sys,runpy
from pathlib import Path
raiz=Path(__file__).resolve().parent
sys.path.insert(0,str(raiz))
import pelo_fila

def corte(r,f,centro,raiz,superficie,capa,hebras):
    pelo_fila.rapado(r,raiz,superficie,capa,hebras)

pelo_fila.peina_fila=corte
ruta=sys.argv.pop(sys.argv.index('--')+1)
runpy.run_path(ruta,run_name='__main__')
