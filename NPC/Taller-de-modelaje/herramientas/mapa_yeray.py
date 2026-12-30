import sys,pickle
sys.path.insert(0,'herramientas')
from piel import posiciones,FT,G,np
from fichero import SAL
_,E,_=pickle.load(open(SAL+'preparado.pkl','rb'))
np.save(SAL+'cara-nueva.npy',posiciones(E['x']-[0,0,E['oz']],[FT[i] for i in np.where(G=='body')[0]]))
