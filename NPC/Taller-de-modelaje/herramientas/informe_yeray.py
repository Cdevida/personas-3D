"""Informe del ajuste sobre la malla anterior a la reducción de niveles."""
import json
from pathlib import Path
import numpy as np
r=Path('Registro/cara-yeray')
nombres=['antes','base','ajuste','despues']
tablas=[json.loads((r/(n+'.json')).read_text()) for n in nombres]
lineas=['Distancia euclídea proyectada en mm. Las correspondencias son manuales y la escala es aproximada.',
'En naranja, foto. En turquesa, proyección final. Las dos cejas se miden por el arco óseo, sin contar la fibra.',
'03 a 3,10 px/mm y 04 a 1,82 px/mm. Orígenes (551,496) y (1419,303). Las dos vistas tienen distinto encuadre.',
'El ajuste usa el ancho en las secciones. El informe incluye también la distancia vertical al vértice.',
'Foto | Marca | Vértice | Píxel | Antes | Base | Mínimos cuadrados | Final']
for datos in zip(*tablas):
    s,n,i,x,y,*_=datos[0]
    lineas.append(f'0{s+3} | {n} | {i} | {x},{y} | '+' | '.join(f'{a[-1]:.2f}' for a in datos))
for j,t in enumerate(['Frente','Perfil','Total']):
    lineas.append(t+' | '+' | '.join(f'{np.mean([a[-1] for a in d if j==2 or a[0]==j]):.3f}' for d in tablas))
(r/'error.txt').write_text('\n'.join(lineas)+'\n')
print(*lineas[-3:],sep='\n')
