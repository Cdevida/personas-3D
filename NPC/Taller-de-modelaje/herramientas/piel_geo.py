"""Continuidad de los dos atlas en el visor, que prescinde del sombreador de Blender."""
import numpy as np

def union(res,original,mapa,oz,paso,barba):
    # La franja del cuello comparte los mismos texeles de partida que el torso.
    # El original ya lleva el balance del cuerpo. Mantenerlo hasta la mandíbula.
    for i in range(0,len(res),128):
        m=slice(i,i+128)
        x,y,z=np.nan_to_num(mapa[m]).transpose(2,0,1)
        z=z-oz
        nuca=paso(-.098,-.046,y)*paso(-.043,-.092,z)
        peso=np.maximum(nuca,paso(-.103,-.147,z))
        if barba:peso*=1-paso(-.131,-.098,z)*paso(-.078,-.127,y)
        res[m]+=(original[m]-res[m])*peso[...,None]

def entrada(az):
    # La raya empieza a la derecha. La raíz baja hacia la sien contraria.
    return np.interp(az,[-60,-42,-31,-19,-9,0,9,20,32,45,58],[0,0,-.5,3.8,4.5,-2.7,-5.7,-8.6,-12.1,-3.3,0])

def foliculos(x,y,z,paso):
    """Una misma distribución para sombra y hebras. Los labios quedan libres."""
    a=np.abs(x)
    borde=np.interp(a,[0,.012,.020,.029,.044,.058,.070],[-.079,-.083,-.085,-.073,-.064,-.048,-.015])
    bajo=np.interp(y,[-.17,-.135,-.105,-.077,-.055],[-.139,-.132,-.118,-.094,-.072])
    mejilla=paso(borde+.006,borde-.009,z)*paso(bajo-.005,bajo+.008,z)*paso(-.055,-.084,y)
    patilla=paso(.057,.067,a)*paso(-.063,-.077,y)*paso(-.107,-.090,y)*paso(.009,-.008,z)*paso(-.071,-.042,z)
    bigote=paso(-.052,-.057,z)*paso(-.069,-.065,z)*paso(.034,.024,a)*paso(-.119,-.147,y)
    bigote*=paso(-.169,-.165,y)
    mejilla*=1-paso(.035,.021,a)*paso(-.077,-.071,z)
    mejilla*=1-.58*paso(.029,.059,a)*paso(-.098,-.056,z)
    mosca=paso(-.074,-.081,z)*paso(.013,.005,a)*paso(-.123,-.144,y)
    boca=paso(.94,1.14,np.hypot(a/.027,(z+.070)/.006))
    return np.maximum.reduce([mejilla,patilla*.7,bigote*.83,mosca])*boca

def reserva_barba(x,z,paso):
    # La mezcla del cuello no debe borrar el sombreado de las raíces en el mentón.
    return 1-paso(-.142,-.114,z)*paso(-.065,-.112,x[:,1])

def mirada(col,x,z,paso):
    # Sombra difusa de los folículos y pliegue bajo la órbita.
    a=abs(x)
    arco=np.interp(a,[.010,.018,.028,.039,.049,.056],[.010,.012,.013,.013,.011,.005])
    ceja=np.exp(-((z-arco)/.0038)**2)*paso(.009,.017,a)*paso(.058,.046,a)
    bolsa=np.exp(-((z+.010-.002*((a-.03)/.016)**2)/.0035)**2)*paso(.010,.022,a)*paso(.055,.037,a)
    return col*(1-.23*ceja-.105*bolsa)[...,None]
