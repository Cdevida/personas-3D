"""Láminas del visor sin retocar las capturas. Ejecutar tras revisa_boca.sh."""
from pathlib import Path
from lamina_uip import tabla,abre
import shutil
raiz=Path(__file__).resolve().parents[1]/'Personajes'
temporal=Path('/tmp/npc-risa5')
for nombre,titulo in [('Asier','Asier'),('Alvaro','Álvaro')]:
    destino=raiz/nombre/'laminas'
    fuentes=[nombre+'-base',nombre+'-final','Bruno-base','Emilio-base']
    pares=[]
    for f in fuentes:
        ruta=temporal/(f+'.jpg')
        if ruta.exists():shutil.copyfile(ruta,destino/('risa-'+f+'.jpg'))
        pares.append(abre(destino/('risa-'+f+'.jpg')))
    def fila(i,rotulo):
        y,x=divmod(i,4)
        l,t=x*602,y*616
        return rotulo,598,[p.crop((l,t,l+598,t+598)) for p in pares]
    for nombre_gesto,primero in [('GLB',0),('Biblioteca',6),('Conversación',12)]:
        tiempos=['0,5 s','1 s','1,5 s'] if primero<12 else ['Hablar','Bostezar']
        filas=[fila(primero+2*i+j,t+'   /   '+vista) for i,t in enumerate(tiempos) for j,vista in enumerate(['Frente','Tres cuartos'])]
        tabla(titulo+'    /    '+('Reír · ' if primero<12 else '')+nombre_gesto+'    /    Estudio · LOD0',['Antes','Después','Bruno','Emilio'],filas,598,destino/('risa-'+nombre_gesto.lower()+'.jpg'))

# Comparativa conjunta para juzgar las cuatro caras en el mismo instante.
carpeta=raiz/'Alvaro'/'laminas'
origenes=[(n,e) for n in ('Alvaro','Asier') for e in ('base','final')]+[('Bruno','base'),('Emilio','base')]
pares=[abre(raiz/('Asier' if n=='Asier' else 'Alvaro')/'laminas'/f'risa-{n}-{etapa}.jpg') for n,etapa in origenes]
columnas=['Álvaro · antes','Álvaro · después','Asier · antes','Asier · después','Bruno','Emilio']
for ruta,primero in [('Biblioteca',6),('GLB',0)]:
    filas=[fila(primero+2*i+j,t+'   /   '+vista) for i,t in enumerate(['0,5 s','1 s','1,5 s']) for j,vista in enumerate(['Frente','Tres cuartos'])]
    tabla('Reír    /    '+ruta+'    /    Estudio · LOD0',columnas,filas,598,carpeta/('risa-pareja-'+ruta.lower()+'.jpg'))
