"""La prueba de expresión previa al peinado conserva el material aún sin usuarios."""
from pathlib import Path
import sys,runpy,bpy
raiz=Path(__file__).resolve().parent
sys.path.insert(0,str(raiz))
sys.path.append('herramientas')
import gpu_blender
from mats import material
if 'mechon' not in bpy.data.materials:material('mechon')
runpy.run_path(str(raiz/'risa_estudio.py'),run_name='__main__')
