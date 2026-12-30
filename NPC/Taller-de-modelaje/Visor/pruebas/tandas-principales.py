from pathlib import Path
import json,sys,os
p=Path('Registro/gestos/principales')
tiempos=dict(directo_derecho=([.1,.5,.68,.78,.82,.95],[.68,.78,.82]),beber=([.1,.8,1.3,1.55,1.8,2.7],[.8,1.3,1.8]),llamar_por_telefono=([.55,5,11,21.32,23.85,29],[5,21.32,23.85]),brazos_cruzados=([0,1.5,2.9,3.42,4,5.7],[1.5,3.42,5.7]),pedir_calma=([.5,2.7,3.92,8,17,26],[2.7,3.92,8]),pedir_la_documentacion=([0,.3,.62,.87,1.34,1.85],[.3,.87,1.34]),indicar_el_camino=([0,2.3,5,7.92,8.7,12],[2.3,7.92,8.7]),hablar=([2,4.2,9.45,25.22,25.87,26.2],[4.2,25.22,25.87]),hablar_alterado=([1,4.18,12,23.92,24.73,25.02],[4.18,24.73,25.02]),aplaudir=([.4,1.5,3.3,9.65,13.65,15.2],[3.3,9.65,13.65]),agacharse=([0,1.4,4,6,9,9.93],[1,6,9.93]),dirigir_el_trafico=([.2,1.4,3.13,4.6,5.5,6.6],[1.4,3.13,4.6]),patada_lateral=([0,.4,.7,.87,1.15,1.55],[.4,.87,1.15]),sacar_la_radio=([.4,1.3,2.7,5.65,7.5,9.15],[1.3,2.7,9.15]))
l=[]
for modelo in sys.argv[1].split(','):
 for g in json.loads((p/'antes'/(modelo+'.json')).read_text()):
  n=g['n']
  if sys.argv[2:] and n not in sys.argv[2:]:continue
  t=[round(g['s']*x,2)for x in [.05,.23,.39,.5,.68,.9]]
  if modelo=='bruno':
   tiempos.update(directo_derecho=([.1,.5,.68,.82,.92,1.22],[.68,.82,.92]),aplaudir=([.2,.78,1.05,2.1,4.15,6.6],[.78,1.05,4.15]),agacharse=([0,1,2,4,5.5,6.65],[1,4,6.65]),dirigir_el_trafico=([.1,.7,1.4,1.9,2.6,3.3],[.7,1.9,2.6]))
  for k in [0,1]:
   archivo=str(p/(modelo+'-'+n+('-manos' if k else '')+'.jpg'))
   l.append(dict(archivo=archivo,tam=520 if k else 610,lista=[dict(n=n,modelo=modelo.capitalize(),t=tiempos.get(n,[t,t[1:4]])[k],detalle=k)]))
(Path(os.environ['TMPDIR'])/'tandas.json').write_text(json.dumps(l,ensure_ascii=False))
