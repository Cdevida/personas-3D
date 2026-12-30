"""Presupuesto de la fila. Se conservan los anclajes y los textos independientes."""
import numpy as np
from fichero import ficha

def secciones(nivel):
    return [(20,6),(14,5),(8,4)][int(nivel[-1])]

def exterior(v,f):
    # La pared posterior de una placa va cosida al respaldo.
    return [a for a in f if min(a)<len(v)//2]

def cubierto(z,q):
    # Margen respecto al canto del chaleco, las sisas y el bajo para flexión.
    v=z['v']
    dentro=(abs(v[:,0])<q[34,0]-.071)&(v[:,2]>q[0,2]+.133)&(v[:,2]<q[11,2]-.083)
    indices=[i for i,a in enumerate(z['f']) if not dentro[list(a)].all()]
    esquinas=np.cumsum([0]+[len(a) for a in z['f']])
    k=np.concatenate([np.arange(esquinas[i],esquinas[i+1]) for i in indices])
    salida=dict(z,f=[z['f'][i] for i in indices])
    for campo in ('uv','nor'):
        if z.get(campo) is not None:salida[campo]=z[campo][k]
    return salida

def aligera(P,E,nivel,simplifica):
    i=int(nivel[-1])
    piezas=[]
    for z in P:
        n,m=z['n'],z['mat']
        t=sum(len(a)-2 for a in z['f'])
        if n=='barba' or (n=='cejas' and not ficha.barba and not hasattr(ficha,'ceja_foto')):
            from relieve_uip import fibras
            z=fibras(z)
        if n=='polo':z=cubierto(z,E['q'])
        if n=='rodilleras' and m=='roce' and i:continue
        if n=='micro' and m=='borde' and i==2:continue
        if n=='cable' and i==2:continue
        factores={'polo':(.66,.72,.69),'pantalon':(.68,.75,.66),'bota_cuero':(.76,.71,.64),
                  'bota_suela':(.74,.58,.82),'bota_ojal':(.7,.5,.5),'cable':(.25,.13,.1),
                  'chaleco':(.70,.65,.36),'rodilleras':(.76,.62,.34),'cinturon':(.7,.6,.43),
                  'puno':(.65,.58,.45),'grilletes':(.65,.55,.44),'parche':(.74,.58,.46),
                  'radio':(.9,.65,.4),'micro':(.75,.55,.4),'casco':(.94,.88,.72),
                  'visera':(.84,.72,.56),'porra':(.9,.8,.55),'escudo':(.85,.66,.45)}
        if i==0 and ficha.barba:
            # Reservar el presupuesto de la barba íntegra. Solo reducir el vestuario.
            for k,valor in dict(polo=.46,pantalon=.49,bota_cuero=.55,bota_suela=.48,
                                rodilleras=.56,chaleco=.51,casco=.74).items():
                factores[k]=(valor,*factores[k][1:])
        if n in factores and m not in ('policia','unidad','estrellas','tablero','cristal') and not(n=='escudo' and m in ('guante','cincha')):
            z=simplifica(z,max(10,int(t*factores[n][i])))
        piezas.append(z)
    if getattr(ficha,'fila_uip',False):reserva_cabello(piezas,nivel)
    return piezas

def reserva_cabello(piezas,nivel):
    """Distribuir el margen entre grupos de guías completas, con su raíz y punta."""
    limite=(89400,39600,14700)[int(nivel[-1])]
    if nivel=='LOD0' and getattr(ficha,'barba_veterano',False):limite=88500
    grupos=[]
    total=0
    for z in piezas:
        total+=sum(len(a)-2 for a in z['f'])
        if not z['n'].startswith('pelo_'):continue
        caras=np.asarray(z['f'])
        if caras.ndim!=2 or caras.shape[1]!=4:continue
        n=len(z['v'])//2-len(caras)
        if n>0 and len(caras)%n==0:
            grupos.append((z,n,len(caras)//n))
    if total<=limite:return
    disponibles=sum(2*n*m for z,n,m in grupos)
    proporcion=1-(total-limite)/disponibles
    for z,n,m in grupos:
        k=max(1,int(n*proporcion))
        seleccion=np.linspace(0,n-1,k).round().astype(int)
        indices=(seleccion[:,None]*m+np.arange(m)).ravel()
        z['f']=np.asarray(z['f'])[indices]
        for atributo in ('uv','nor'):
            if z.get(atributo) is not None:
                z[atributo]=z[atributo].reshape(-1,4,z[atributo].shape[-1])[indices].reshape(-1,z[atributo].shape[-1])
