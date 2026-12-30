import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mats import *;from escena import *;from gesto import *
S_=sys.argv[-1];P,E=pickle.load(open(SAL+'agente.pkl','rb'));P=[z for z in P if 'pelo' not in z['n']];s=escena(900,900,32);luces(s,ambiente=.6);Q,q=manos_atras(E,1.,dict(np.load(SAL+'agarre.npz')));P=aplica(P,E,Q,q);objetos(P)
for i,(c,d,al) in enumerate([((-.20,.05,1.29),(-.2,1,-.15),.22),((.20,.05,1.29),(.2,1,-.15),.22),((.13,0,1.22),(1,-.1,.0),.26),((-.13,0,1.22),(-1,-.2,.0),.26)]):foto(s,f'{S_}sisa{i}.png',c,d,al,w=900,h=900)
