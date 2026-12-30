"""Contrato de prendas y nodos de ciudadanos sin equipo policial."""
def revisa(g,nodos,piezas,anim,sexo):
    abrigo,camisa,pantalon=('cazadora','camiseta','vaquero') if sexo=='M' else ('chaqueta','camisa','pantalón')
    assert {abrigo,camisa,pantalon,'pelo'}<=piezas
    assert 'sacar_la_pistola' not in anim
    assert 0<g['scenes'][0]['extras']['salientePecho']<.15
    nodo=nodos[abrigo]
    assert nodo['skin']==0 and nodo['mesh']!=0
    assert all(p['extras']['nombre']==abrigo for p in g['meshes'][nodo['mesh']]['primitives'])
    assert all(p['extras']['nombre']!=abrigo for p in g['meshes'][0]['primitives'])

def perfil(ruta):
    """Cinco secciones del paño exterior en la pose real, sin corbata ni botones."""
    from comprueba import lee,dat,mat
    from contorno_torso import mide,ALTURAS
    import numpy as np
    g,b=lee(ruta)
    m=next(m for m in g['meshes'] if m['name']=='chaqueta')
    # Adaptador de lectura para el medidor de polos. Nunca escribe en el GLB.
    g['meshes'][0]=m
    for p in m['primitives']:
        p['extras']['nombre']='polo'
    for material in g['materials']:
        if material['name']=='lana':material['name']='pique'
    a=mide(g,b,dat,mat)
    print('Americana, anchura, fondo y avance en milímetros',a.round(1).tolist())
    y=a[:,2]
    print('Desviación de la recta en mm',np.round(y-np.interp(ALTURAS,[ALTURAS[0],ALTURAS[-1]],[y[0],y[-1]]),1))
if __name__=='__main__':
    import sys
    ruta=sys.argv.pop()
    perfil(ruta)
