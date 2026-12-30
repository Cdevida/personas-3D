import numpy as np
def matiz(col,z,a,f):
    if f.corte_fila=='capas':
        col*=1-np.exp(-((z+.074)/.006)**2-(a/.025)**4)[...,None]*[.04,.22,.11]
    else:
        col*=1-np.exp(-((z+.076)/.007)**2-(a/.025)**4)[...,None]*[.02,.13,.06]
        for altura in (.037,.049,.061):
            arco=altura-.002*(a/.045)**2+.00065*np.sin(134*a)
            col*=1-.083*np.exp(-((z-arco)/.00052)**2-(a/.044)**4)[...,None]
        sombra=np.exp(-((z+.092)/.025)**2-(a/.048)**4)
        col*=1-sombra[...,None]*[.08,.054,.04]

def muestras_rizo(n,m,cantidad,nivel,nombre):
    """Mantener la vuelta del rizo aunque se reduzca el número de raíces."""
    if nombre=='pelo_hebras':
        return n,min(m,[8,5,3][nivel])
    return max(1,int(cantidad*[.57,.30,.15][nivel])),min(m,[10,6,3][nivel])
