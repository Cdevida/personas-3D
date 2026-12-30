"""Corte de manga limitado al brazo. La barriga puede sobrepasar el hombro."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
import ropa as R
import numpy as np
from azahar_patron import patron
corte=R.corta_manga
def manga(v,f,punto,normal,x0):
    return corte(v,f,punto+normal*R.ficha.alarga_manga,normal,np.sign(x0)*R.ficha.corte_manga)
R.corta_manga=manga
if R.ficha.barba:
    if 'solo' in sys.argv:R.confecciona('polo')
    else:patron()
else:R.confecciona('polo')
