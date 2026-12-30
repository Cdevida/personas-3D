"""Prueba los tres avisos sin escribir en el modelo."""
from comprueba import lee,dat
from control_boca import avisos
from pathlib import Path
import numpy as np
def prueba(f):
    g,b=lee(f)
    m=g['meshes'][0]
    piezas={g['materials'][p['material']]['name']:p for p in m['primitives']}
    assert not avisos(g,b,dat),f
    for pieza,motivo in [('esmalte_dental','esmalte atraviesa'),('dientes','encía inferior'),('cabeza','separación')]:
        p=piezas[pieza]
        i=p['attributes']['POSITION']
        v=dat(g,b,i).copy()
        if pieza=='cabeza':
            i=p['targets'][8]['POSITION']
            v=dat(g,b,i).copy()
            v[m['extras']['labios'][3],0]+=.025
        elif pieza=='dientes':
            inferiores=dat(g,b,p['targets'][7]['POSITION'])[:,1]<-.012
            v[inferiores,1]+=.018
            v[inferiores,2]+=.004
        else:v[:,2]+=.017
        def alterado(g,b,j):return v if i==j else dat(g,b,j)
        resultado=avisos(g,b,alterado)
        assert any(motivo in aviso for aviso in resultado),(f,pieza,resultado)
        print(f.name,resultado)
if __name__=='__main__':
    for nombre in ('Alvaro','Asier'):
        prueba(next((Path(__file__).resolve().parents[1]/'Personajes'/nombre/'modelo').glob('*_LOD0.glb')))
