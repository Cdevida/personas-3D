"""Ficha de la sesión de Blender. Sin argumento se conserva la muestra original."""
import os,sys,runpy
from types import SimpleNamespace
base=os.path.dirname(os.path.abspath(__file__))
carpeta=base
ficha=None
if '--persona' in sys.argv:
    carpeta=os.path.join(os.path.dirname(base),'Personajes',sys.argv[sys.argv.index('--persona')+1])
    ficha=SimpleNamespace(**runpy.run_path(os.path.join(carpeta,'ficha.py')))
SAL=carpeta+'/datos/'
