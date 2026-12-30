"""Actualiza solo las filas de esta revisión y conserva la instantánea del repaso general."""
from informe import raiz,lee,avisos
import json
p=raiz/'principales'
def datos(n):
    a=lee('principales/'+n)
    assert len(a)==29 and all('peor' in x for x in a)
    return {x['n']:x for x in a}
motivos={
'directo_derecho':'Se recupera la extensión de la pista corta y se modera el cierre del brazo en guardia.',
'sobresaltarse':'Se suaviza el cierre final de los codos al recoger las manos.',
'beber':'Se resuelve el codo antes de orientar la muñeca. Palma y cinco dedos alrededor del vaso. Borde anclado al labio durante el sorbo.',
'llamar_por_telefono':'Auricular sobre la referencia de la oreja y codo adelantado. El grosor de la palma aún da pequeños solapes.',
'brazos_cruzados':'Cruce más bajo, con dos alturas. La mano izquierda apoya más abajo, cerca del codo.',
'pedir_calma':'El brazo libre rodea el costado antes de ir atrás. La mano pasa cerca de la funda.',
'pedir_la_documentacion':'La mano atravesaba la cintura. Ahora sube por delante con la palma vuelta hacia arriba.',
'indicar_el_camino':'El brazo libre pasa por fuera y el índice señala el camino.',
'hablar':'El giro a los 25 s procede de la pista base. Se corrige el recorrido alrededor del cinturón.',
'hablar_alterado':'El giro a los 25 s no procede de la mezcla de manos a la espalda. Se corrige el hombro conservando la medida.',
'aplaudir':'Se escalonan las muñecas en el plano de las palmas y se conserva el ritmo original.',
'agacharse':'Se limita el tobillo en apoyo y se recupera la altura de la suela tras el giro.',
'dirigir_el_trafico':'Apertura breve del brazo durante la señal. Se mantiene la amplitud vista de frente y de perfil.',
'patada_lateral':'El brazo equilibra la extensión de la pierna. Se conserva el impulso y el aviso.',
'bostezar':'La mano se acercaba al ojo en Bruno. Se dirige a la boca durante la apertura.',
'llorar':'Las manos de Bruno quedaban fuera de la cabeza. Se acercan a los ojos bajo la visera.',
'usar_la_linterna':'Se ajusta el cierre de los dedos al mango de 32 mm de la malla de Biblioteca.'
}
def aviso(x,suelo=False):
    a=[v for v in avisos(x) if (v[1] in ('aire','hundimiento'))==suelo and v[0]>0]
    if not a:return '—'
    _,k,t,v=a[0]
    u=' mm' if k.rstrip('ID') in ['brazos','aire','hundimiento','cara'] else '°'
    if k.startswith('metida'):v*=100;u='%'
    if k.startswith('pecho'):u='%'
    return f'{k} {v:.3f}{u} a {t:.2f} s'+(f' y {len(a)-1} más' if len(a)>1 else '')
lineas=['# Gestos principales','', 'Se han revisado las dos vistas de cada pareja de láminas en el visor con la RTX. Cada pareja incluye seis poses y tres detalles desde dos ángulos. La prueba de risa añade primeros planos de Bruno y Vera. No se exportó un GLB animado ni se usaron Blender o referencias de Internet.','','Las medidas son máximos a 60 Hz. D e I indican el lado del personaje. Los giros de hombro indican el exceso, en grados. Las distancias de piel se muestrean cada medio segundo en el agarre. Las referencias de labio y oreja se estiman en reposo y siguen la cabeza, sin medir la deformación facial. El contacto con la ropa y el equipo se ha valorado en imagen, sin una prueba exhaustiva de colisión contra todos los triángulos.','','El registro de brazos usa cilindros aproximados. No confundir la separación de esos cilindros con la de las mangas. Los avisos de suelo se conservan en los JSON.']
lineas+=['','El cruce de brazos queda por debajo de los hombros y sin cruce de los cilindros. Falta subir los dedos izquierdos desde el codo hacia la manga. El borde de la manga de Claudia se ve irregular con el brazo levantado. En la charla, el peso de la pista de manos a la espalda era cero en el pico de los 25 s. Se corrigió el giro sin cambiar el criterio de medida.','','En el aplauso se detectaron muestras de las palmas a menos de 2 mm. Es una distancia entre vértices, no una prueba de contacto de toda la superficie en cada palmada. La muñeca de apoyo en la valla mantiene el aviso de 84,9°. Las cinco pruebas de conservación mantienen los máximos anteriores.']
for actor in ['bruno','claudia']:
    a,b=datos('antes/'+actor),datos(actor)
    assert a.keys()==b.keys()
    for n in a.keys()-motivos.keys():assert a[n]['peor']==b[n]['peor'],(actor,n)
    lineas+=['','## '+actor.capitalize(),'',
    'Avisos corporales en %d de 29 gestos antes y %d después.'%tuple(sum(aviso(x)!='—' for x in z.values())for z in [a,b]),'',
    '|Gesto|Antes|Después|Observación|','|---|---|---|---|']
    for n,x in b.items():
        nom=f'{actor}-{n}'
        lineas.append(f"|[{n}]({nom}.jpg) · [manos]({nom}-manos.jpg)|{aviso(a[n])}|{aviso(x)}|{motivos.get(n,'Medidas sin cambios.')}|")
    for n,k in [('beber','bordeLabioMm'),('llamar_por_telefono','orejaMm')]:
        v=b[n]['peor']
        lineas+=['',f"{n} alcanza {v['muñecaD'][0]}° de muñeca derecha. El error máximo respecto al anclaje es de {v[k][0]} mm y la penetración estimada en la superficie del objeto llega a {v['penetracion'][0]} mm."]
(p/'REVISION.md').write_text('\n'.join(lineas)+'\n')
texto=(p/'antes/LISTA.md').read_text().splitlines()
for j,l in enumerate(texto):
    if not l.startswith('|') or '`' not in l:continue
    n=l.split('`')[1]
    if n not in motivos:continue
    estado='pendiente' if aviso(b[n])!='—' else 'corregido'
    if n in ['dirigir_el_trafico','patada_lateral']:estado='conservado con aviso'
    if n=='brazos_cruzados':estado='pendiente de afinar el apoyo izquierdo'
    texto[j]='|'.join(l.split('|')[:3]+[aviso(a[n]),motivos[n],aviso(b[n]),aviso(b[n],True),estado,''])
texto[1:1]=['','## Revisión posterior de Selección','','[Resultados y láminas de Claudia y Bruno](principales/REVISION.md). Las filas revisadas comparan el final del primer repaso con el resultado actual. Los totales y el orden del repaso general son históricos. La radio nueva se comprueba aparte de los 698 gestos originales.','','## Repaso inicial']
(raiz/'LISTA.md').write_text('\n'.join(texto)+'\n')
