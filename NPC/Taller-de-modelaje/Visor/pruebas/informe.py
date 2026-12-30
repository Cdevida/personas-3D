"""Ordena los avisos del visor y prepara las tandas para la gráfica."""
import json,re
from pathlib import Path
raiz=Path('Registro/gestos')
def lee(n):
    return json.loads((raiz/(n+'.json')).read_text())
# Umbral de aviso y escala para ordenar excesos de unidades distintas.
limites=dict(cuello=(80,25),espalda=(60,25),hombroFuera=(0,30),hombroDentro=(0,30),
             extension=(50,12),codo=(150,15),muñeca=(80,35),rodilla=(150,15),
             rodillaReves=(0,12),tobillo=(50,20),metida=(0,.35),pecho=(0,30),
             cara=(0,40),brazos=(0,40),hundimiento=(0,25),aire=(0,60),tiron=(30,35))
def avisos(x):
    filas=[]
    for clave,(valor,t) in x['peor'].items():
        tipo=clave.rstrip('ID')
        if tipo not in limites:continue
        tope,escala=limites[tipo]
        gravedad=(valor-tope)/escala
        if tipo=='aire' and (x.get('g') in ['Vehículos','Agua'] or re.search('saltar|salto|caer|caida|correr|trotar|nadar|colgar|trepar|escalera|subir|bajar|vehiculo|camion|coche|patada_voladora|rapel|voltereta|zambull|escalar|direccion|sentado|estribo|conducir|pasajero|moto|ventanilla|rodar|tumbado|levantarse|tirarse|explosion|bucear',x['n'])):gravedad=0
        if valor>tope:filas.append((gravedad,clave,t,valor))
    return sorted(filas,reverse=True)
def peor(x):
    return max(avisos(x),default=(0,'',round(x['s']*.75,2),0))
def tandas(datos,etapa):
    lotes=[]
    for grupo,tam,paso,filas in [('general',340,12,datos),('detalle',760,4,datos[:20])]:
        for i in range(0,len(filas),paso):
            lista=[dict(n=x['n'],t=[0,peor(x)[2],round(x['s']/2,2)]) for x in filas[i:i+paso]]
            lotes.append(dict(archivo=str(raiz/f'laminas/{grupo}-{etapa}-{i//paso+1:02}.jpg'),lista=lista,tam=tam))
    (raiz/f'tandas-{etapa}.json').write_text(json.dumps(lotes,ensure_ascii=False))
if __name__=='__main__':
    datos=sorted(lee('antes'),key=peor,reverse=True)
    print(len(datos))
    for x in datos[:20]:print(x['n'],peor(x))
    tandas(datos,'antes')
    tandas(datos,'despues')
