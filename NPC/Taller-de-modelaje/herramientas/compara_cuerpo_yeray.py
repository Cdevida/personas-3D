"""Compara el cuerpo fuera de la unión entre la cabeza y el cuello."""
import sys
from pathlib import Path
provisional='prueba' in sys.argv
sys.argv=sys.argv[:1]
from comprueba import lee,dat,np
p=Path('Personajes/Yeray')
def zona(r):
    g,b=lee(r)
    q=next(q for q in g['meshes'][0]['primitives'] if g['materials'][q['material']]['name']=='cuerpo')
    pos=dat(g,b,q['attributes']['POSITION'])
    k=(np.abs(pos[:,0])>.099)|(pos[:,1]<1.44)
    return pos[k]
for r in sorted(Path('Registro/antes-cara-yeray/modelo').glob('*.glb')):
    n=r.stem.split('_')[-1]
    d=p/'datos'/('prueba-'+n+'.glb') if provisional else p/'modelo'/r.name
    if not d.exists():continue
    a,c=zona(r),zona(d)
    print(n,len(a),len(c),'posiciones idénticas',np.array_equal(a,c))
    if not np.array_equal(a,c):
        for v,w in [(a,c),(c,a)]:
            d=np.asarray(list(set(map(tuple,v))-set(map(tuple,w))))
            if len(d):print('Diferencias en el borde del cuello',len(d),d.min(0),d.max(0))
    assert np.array_equal(a[abs(a[:,0])>.16],c[abs(c[:,0])>.16])
    if len(a)==len(c):print('Diferencia máxima en mm',1000*np.max(abs(a-c)))
