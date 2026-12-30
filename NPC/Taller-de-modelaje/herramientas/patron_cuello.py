"""Exportación intermedia para extraer solo las piezas revisadas."""
import sys,os,pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import exporta as e
e.bpy.ops.wm.read_factory_settings(use_empty=True)
e.SALE=os.environ['TMPDIR']
assert e.ficha.cubrenuca_uip and e.ficha.solapas_uip
n=sys.argv[sys.argv.index('--persona')-1]
with open(e.SAL+'preparado.pkl','rb') as f:P,E,A=pickle.load(f)
e.escribe(e.nivela(P,E,n,A),E,A,n)
