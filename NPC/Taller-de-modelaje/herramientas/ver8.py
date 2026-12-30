import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import time;t0=time.time()
from viste import *;from escena import *
bpy.ops.wm.read_factory_settings(use_empty=True);P,E=todo(False);print('montado',round(time.time()-t0,1),len(P),'triangulos',sum(len(a)-2 for z in P for a in z['f']));pickle.dump((P,E),open(SAL+'agente.pkl','wb'))

from collections import Counter
c=Counter();[c.update({z['n'].split('_')[0]:sum(len(a)-2 for a in z['f'])}) for z in P];print('familias',c.most_common(14))
from gesto import agarra
agarra(P,E)
