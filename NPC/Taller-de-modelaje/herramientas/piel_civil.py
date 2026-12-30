"""Separación de sombras de la foto y cambios de relieve de la malla."""
import numpy as np

def limpiar(col,base,tono,x,z,paso,barba):
    # La oclusión de la aleta y el encuentro de los labios los calcula el render.
    a=abs(x)
    ala=np.exp(-((a-.010)/.010)**4-((z+(.046 if barba else .046))/.007)**4)
    boca=np.exp(-((a-.027)/.007)**2-((z+.068)/.006)**2)
    perdida=paso(203,112,tono[...,0])
    fuerza=np.maximum(ala,boca*.78)*perdida
    col+=(base-col)*fuerza[...,None]
    if not barba:
        # Conservar las pecas en el puente, sin pintarlas sobre el párpado.
        labio=np.exp(-((z+.076)/.0075)**2-(a/.022)**4)
        col*=1-labio[...,None]*[.025,.104,.035]
        rubor=np.exp(-((a-.041)/.022)**2-((z+.034)/.022)**2)
        puente=np.exp(-(a/.019)**2-((z+.035)/.023)**2)
        col*=1+np.maximum(rubor,puente)[...,None]*[-.038,.036,.034]
    return col

def foliculos(x,y,z,paso):
    a=abs(x)
    borde=np.interp(a,[0,.012,.02,.031,.048,.062,.07],[-.093,-.098,-.099,-.076,-.069,-.051,-.017])
    inferior=np.interp(y,[-.16,-.134,-.103,-.080,-.060],[-.131,-.129,-.108,-.089,-.072])
    mejilla=paso(borde+.014,borde-.020,z)*paso(inferior-.004,inferior+.007,z)*paso(-.059,-.074,y)
    patilla=paso(.059,.068,a)*paso(-.060,-.070,y)*paso(-.099,-.086,y)*paso(.018,-.005,z)*paso(-.062,-.047,z)
    mejilla=np.maximum(mejilla,patilla*.49)
    bigote=paso(-.051,-.058,z)*paso(-.069,-.063,z)*paso(.035,.019,a)*paso(-.111,-.141,y)
    mosca=paso(-.082,-.087,z)*paso(.012,.004,a)*paso(-.108,-.127,y)
    boca=paso(1.,1.24,np.hypot(a/.029,(z+.073)/.009))
    menton=paso(-.082,-.095,z)*paso(-.136,-.12,z)*paso(-.097,-.119,y)*paso(.048,.028,a)
    return np.maximum.reduce([mejilla*1.32,bigote*1.24,mosca,menton*1.62])*boca

def fundido(az,el,borde,z,y,paso,r):
    # Dejar piel visible en el arranque del degradado.
    lateral=paso(48,77,az)
    longitud=el-borde
    nuca=paso(103,143,az)*paso(-.068,-.022,z)*paso(-.014,.003,y)
    densidad=paso(-10,6+15*lateral,longitud)*paso(-.08,-.045,z)
    return np.maximum(densidad,nuca)*(.98+.02*r.random(z.shape))

def sombra_barba(z,oz,paso):
    """Sombra de la barba entre las raíces, también bajo el mentón."""
    x,y,h=z['v'].T
    h=h-oz
    a=np.abs(x)
    menton=paso(-.086,-.101,h)*paso(-.144,-.132,h)*paso(-.097,-.124,y)*paso(.052,.031,a)
    lado=paso(.050,.069,a)*paso(.012,-.018,h)*paso(-.073,-.044,h)*paso(-.032,-.061,y)
    sombra=np.minimum(1,foliculos(x,y,h,paso)*.76)
    z['col']=1-np.maximum.reduce([menton,lado*.42,sombra])[:,None]*[.944,.933,.919]
