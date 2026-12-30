"""Revisión de rodillas del GLB final sin escribir en la carpeta de la persona."""
import sys,os,runpy
from pathlib import Path
sys.path.insert(0,os.path.dirname(__file__))
import fichero
fichero.SAL=str(Path('Registro/antes-de-las-piernas',sys.argv[sys.argv.index('--persona')+1]).resolve())+'/'
runpy.run_path(os.path.join(os.path.dirname(__file__),'muestra.py'),run_name='__main__')
