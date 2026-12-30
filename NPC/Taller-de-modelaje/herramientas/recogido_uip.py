"""Caída continua sobre la nuca y compresión del recogido solo con casco."""
import numpy as np

def recogido(f):
    return f.oficio=='UIP' and getattr(f,'recogido_casco',False)

def cubrenuca(e,t,oz):
    # La unión sigue el casquete y el faldón se abre ligeramente sobre el cuello.
    return np.stack([(.106+.006*t)*np.sin(e),
                     -.029+.013*t-(.128+.011*t)*np.cos(e),
                     oz-.028-.112*t+.020*t*np.cos(e)+.002*t*np.sin(7*e)],2)

def aplasta(v,delta,oz,paso):
    # Anclar las raíces del occipital y aplanar las vueltas de la goma.
    p=v+delta
    x,y,z=p.T
    peso=paso(.020,.052,y)*paso(.008,-.041,z-oz)
    d=np.stack([-.16*x,-.60*np.maximum(0,y-.038),
                -.028-.18*(z-oz+.058)],1)
    return delta+peso[:,None]*d

def solapas(g,F,h):
    # Dos hojas del polo sobre los tirantes, con el pico justo bajo la abertura.
    interior=np.array([[g*.005,F+.055,h+.040],[g*.047,-.102,h+.084],
                       [g*.062,-.045,h+.103],[g*.054,.019,h+.106],[0,.049,h+.103]])
    exterior=np.array([[g*.061,F+.008,h+.010],[g*.086,-.132,h+.058],
                       [g*.098,-.055,h+.073],[g*.080,.052,h+.070],[0,.081,h+.060]])
    return interior,exterior

def pie_cuello(g,h):
    # Pie de cuello y canesú. Continúa por debajo de los tirantes.
    return np.array([[[g*.004,-.120,h+.051],[g*.008,-.175,h-.015]],
        [[g*.052,-.101,h+.077],[g*.099,-.145,h+.014]],
        [[g*.062,-.026,h+.092],[g*.167,-.031,h+.063]],
        [[g*.055,.025,h+.086],[g*.169,.018,h+.060]],
        [[g*.042,.051,h+.082],[g*.166,.014,h-.032]],
        [[0,.057,h+.080],[0,.087,h+.003]]])
