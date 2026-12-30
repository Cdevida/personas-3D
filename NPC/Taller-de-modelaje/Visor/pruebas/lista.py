"""Informe reproducible del repaso. Las observaciones de imagen están en Registro."""
from informe import raiz,lee,avisos,peor,limites
antes=sorted(lee('antes'),key=peor,reverse=True)
despues={x['n']:x for x in lee('despues')}
assert len(antes)==len(despues)==698
observado=lee('observaciones')
rotulos=dict(cuello='cuello',espalda='espalda',hombroFuera='exceso de giro externo',hombroDentro='exceso de giro interno',
             extension='brazo atrás',codo='codo',muñeca='muñeca',rodilla='rodilla',rodillaReves='rodilla invertida',
             tobillo='tobillo',metida='muñeca o antebrazo en tronco',pecho='antebrazo en pecho',cara='antebrazo en cara',
             brazos='cruce de brazos',hundimiento='suela bajo suelo',aire='altura mínima del cuerpo',tiron='tirón')
causas=dict(cuello='giro acumulado sobre el tórax',espalda='giro de la columna respecto a la pelvis',
    hombroFuera='rotación exterior con el codo bajo',hombroDentro='rotación interior del húmero',
    extension='extensión del húmero respecto al tórax',codo='flexión del codo',muñeca='giro local de la mano respecto al antebrazo',
    rodilla='flexión de la pierna',rodillaReves='tibia por delante del eje del muslo',tobillo='orientación del pie respecto a la tibia',
    metida='trayectoria por el volumen del torso',pecho='proximidad al pecho',cara='proximidad a la cabeza',
    brazos='distancia entre los brazos',tiron='cambio brusco entre muestras consecutivas')
def avisos_cuerpo(x):
    return [v for v in avisos(x) if v[1] not in ('aire','hundimiento')]
def suelo(x):
    return [(g,k,t,v) for g,k,t,v in avisos(x) if k in ('aire','hundimiento') and g>0]
def dato(a):
    g,k,t,v=a
    tipo=k.rstrip('ID')
    lado={'I':' izq.','D':' der.','':''}[k[len(tipo):]]
    unidad='°'
    if tipo in ('metida','pecho'):
        unidad='%'
        if tipo=='metida':v*=100
    elif tipo in ('cara','brazos','aire','hundimiento'):unidad=' mm'
    return f'{rotulos[tipo]}{lado} {v:.{3 if unidad==" mm" else 2}f}{unidad} a {t:.2f} s'
def cuenta(datos):
    return sum(bool(avisos_cuerpo(x)) for x in datos)
def numero(datos,k):
    return sum(any(v[1].rstrip('ID')==k for v in avisos_cuerpo(x)) for x in datos)
def resumen(datos):
    return ', '.join(f'{rotulos[k]} {numero(datos,k)}' for k in limites if k not in ('aire','hundimiento'))
filas=[]
for i,x in enumerate(antes):
    n=x['n']
    y=despues[n]
    a,b=avisos_cuerpo(x),avisos_cuerpo(y)
    tipo=a[0][1].rstrip('ID') if a else None
    motivo=causas.get(tipo,'')
    if tipo=='tiron' and ('calle' in n or 'militar' in n):
        motivo='cambio del plano del codo o del giro de la mano'
    estado='pendiente' if b else ('arreglado' if a else 'sin aviso corporal')
    if n in observado:
        marca,texto=observado[n]
        motivo=texto
        if marca=='pendiente':estado='pendiente'
        if marca=='arreglado' and not b:estado='arreglado'
    def muestra(v):return dato(v[0])+(' y '+str(len(v)-1)+' más' if len(v)>1 else '') if v else '—'
    apoyo=muestra(suelo(y))
    if apoyo!='—' and estado!='pendiente':estado+=' · revisar suelo'
    filas.append(f'|{i+1}|\x60{n}\x60|{muestra(a)}|{motivo or "—"}|{muestra(b)}|{apoyo}|{estado}|')
b=list(despues.values())
cabecera=f"""# Repaso de los 698 gestos de Claudia

Se revisaron 59 láminas de partida y sus comparativas en el visor con three.js y la RTX. No se generó un GLB animado para Blender ni se consultaron referencias externas. Cada grupo de tres imágenes muestra el inicio, el máximo de gravedad inicial (tres cuartos de la pista si faltan avisos) y la mitad de la pista. Los pares de comparación usan los mismos tiempos. El número de lámina general es el número de fila dividido entre 12 y redondeado hacia arriba. Las primeras veinte filas tienen además ampliaciones en cinco pares de cuatro gestos.

## Resultados a 60 Hz

- Con algún exceso articular, tirón o posible intersección, {cuenta(antes)} antes y {cuenta(b)} después. Se cuentan gestos únicos. Las pruebas geométricas de proximidad requieren contraste visual.
- De los iniciales, {sum(bool(avisos_cuerpo(x)) and not avisos_cuerpo(despues[x['n']]) for x in antes)} quedan sin esos avisos. Aparecen {sum(not avisos_cuerpo(x) and bool(avisos_cuerpo(despues[x['n']])) for x in antes)} nuevos.
- Los nuevos avisos afectan a `manos_atras`, `alisar_con_llana`, `arrastrar_la_manguera` y `echar_gasolina`. La revisión visual añade casos pendientes aunque no rebasen un límite.
- En `saltar_corriendo` la extensión izquierda pasa de 66,19° a 47,00°. Se probaron también 12 gestos con Bruno (bruno.json y laminas/bruno.jpg). En el vaso se repiten los máximos anteriores y en la llamada el pico de codo difiere en 0,001°. El contacto continuo sigue sin estar acreditado.
- Antes se registraron {resumen(antes)}.
- Después se registraron {resumen(b)}.
- Suelas por debajo del plano, incluso por fracciones de milímetro, {sum(x['peor']['hundimiento'][0]>0 for x in antes)} antes y {sum(x['peor']['hundimiento'][0]>0 for x in b)} después. La altura en el aire se conserva en ambos JSON. Se separan las fases aéreas, el agua, los asientos, las caídas y los apoyos externos de la clasificación de suelo.
- El segundo es el del pico, redondeado a centésimas. Los ángulos son relativos a HM08. Para el giro del hombro se da el exceso sobre el tope. Tirón indica más de 30° por fotograma. La ordenación pondera cada exceso con las escalas de `Visor/pruebas/informe.py`. Los topes son iguales en ambas pasadas.
- Las medidas de pecho y tronco indican penetración relativa en volúmenes aproximados. Para cara y brazos se estima el solapamiento en mm. Las cifras de suelo usan muestras de suela y la altura de los huesos. El contacto con el suelo de una espalda tumbada y las colisiones exactas de la tela no se deducen de estas pruebas.
- La tabla da el aviso corporal de mayor gravedad de cada pasada y el peor aviso de apoyo final. `antes.json` y `despues.json` contienen los máximos por lado. «Arreglado» se refiere a los problemas indicados, sin validar cada fotograma ni los dedos por separado. Algunos gestos con objetos que tapan la vista se revisaron también desde otros ángulos.

|N.º|Gesto|Antes|Causa probable u observación visual|Después|Suelo después|Estado|
|---:|---|---|---|---|---|---|
"""
(raiz/'LISTA.md').write_text(cabecera+'\n'.join(filas)+'\n')
print(cabecera.split('##')[1][:1150])
