def mide(d,hombre):
    # Límites manuales en la 03. El cuello se funde con la mandíbula en las últimas filas.
    bordes=([(313,818),(321,804),(332,794),(330,794),(324,793),(322,793)] if hombre
            else [(359,799),(371,783),(381,766),(387,756),(393,751),(396,750)])
    filas=(d/'anchos-gris.txt').read_text().splitlines()[-6:]
    with (d/'anchos-gris.txt').open('w') as f:
        print('Fila | Foto sin aros ni pelo | Modelo | Diferencia en px. Las filas bajas incluyen cuello o barba.',file=f)
        for (a,b),fila in zip(bordes,filas):
            y,_,w,_=map(int,fila.split('|'))
            print(y,b-a,w,w-b+a,sep=' | ',file=f)
