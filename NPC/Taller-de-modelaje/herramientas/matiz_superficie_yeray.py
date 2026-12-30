"""Rehacer únicamente los dos mapas desde los originales sin tocar la geometría verificada."""
import remate_yeray as r
for n in r.argumentos:
    r.carga(n)
    r.piel()
    r.g,r.b=r.lee(r.P/'modelo'/r.ruta.name)
    r.guarda()
