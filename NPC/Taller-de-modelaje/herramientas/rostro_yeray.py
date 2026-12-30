"""Reconstrucción independiente del cuerpo y de las láminas aprobadas."""
import sys,os
sys.path.insert(0,'herramientas')
from encaja_yeray import *
from azahar_juego import ex,piezas,prepara as expresiones
from cuerpo import alisa
from cabello_barrio import cejas
from malla_almez import cara as anterior
def puntos(v,n):
    import encaja_yeray as ajuste
    ajuste.marcas=[a[:5] for a in json.load(open(raiz/'base.json'))]
    informe(v,n)
def reconstruye():
    v=modelo()
    # Relajar el surco y los cambios bruscos de pendiente sin perder el borde de la boca.
    x,y,z=v.T
    a=abs(x)
    w=paso(19,34,a)*paso(66,48,a)*paso(-18,-45,z)*paso(-108,-79,z)*paso(-77,-120,y)
    v[:,1]+=(alisa(v,vecinos(FC,len(v)),5,.48)[:,1]-y)*w*.78
    puntos(v,'despues')
    E['v']+=(v-ant)*.001
    E['x']+=(v-ant)*.001
    piezas.clear()
    cejas(E['x'],E['oz'],np.random.default_rng(312),ficha)
    cejas(E['x'],E['oz'],np.random.default_rng(116),ficha)
    lista=iter(zip(piezas[:2],piezas[2:]))
    rutas=dict(ojos='eyes/high-poly/high-poly',pestanas='eyelashes/eyelashes02/eyelashes02',dientes='teeth/teeth_base/teeth_base',lengua='tongue/tongue01/tongue01')
    for p in P:
        n=p['n']
        if n in ('piel','boca'):p['v']=E['x'][p['idx']].copy()
        if n in rutas:p['v']=complemento(U+rutas[n]+'.mhclo',E['x'])[0]
        if n=='ojos':p['v'][:,2]-=.00055
        if n=='cejas':
            v=np.concatenate([q['v'] for q in next(lista)]).reshape(-1,4,2,3)
            # Dos capas de pelo fino, de trayectorias independientes y grosor decreciente.
            p['w']=np.tile(p['w'],(2,1))
            p['f']=np.concatenate([p['f'],np.asarray(p['f'])+2880]).tolist()
            c=v.mean(2,keepdims=True)
            p['v']=(c+(v-c)*1.48).reshape(-1,3)
def gris(n):
    from escena import escena,luces,foto
    sys.path.append('herramientas')
    import gpu_blender,math
    s=escena(m=12)
    print(gpu_blender.activa())
    luces(s,ambiente=.46)
    ex.piel_junta(P)
    for p in P:
        if p['n'] not in ('piel','boca','ojos','dientes','lengua'):continue
        mat=bpy.data.materials.new(p['n'])
        valor={'ojos':.2,'dientes':.08,'lengua':.08}.get(p['n'],.45)
        mat.diffuse_color=(valor,valor,valor,1)
        obj=malla(p['n'],p['v'],p['f'],mat=mat)
        if p['n'] in ('piel','boca'):obj.data.normals_split_custom_set_from_vertices(p['NV'])
    for a in [0,36,90]:
        t=math.radians(a)
        foto(s,str((raiz/f'{n}-{a}.png').resolve()),(0,-.077,E['oz']-.017),(math.sin(t),-math.cos(t),0),.32,160,850,1024)
modo=sys.argv[sys.argv.index('--')+1]
if modo=='antes':
    anterior(P,E['oz'],False)
    v=ant.copy()
    for p in P:
        if p['n']=='piel':v[p['idx']]=(p['v']-[0,0,E['oz']])*1000
    puntos(v,'antes')
    gris(modo)
else:
    reconstruye()
    if modo=='despues':gris(modo)
    if modo=='prepara':
        # Recalcular solo los gestos del rostro y mantener los demás correctivos.
        import copy
        copia=expresiones(copy.deepcopy(P),E,A)
        for i,p in enumerate(P):
            if p['n'] in ('piel','boca','ojos','cejas','pestanas','dientes','lengua'):P[i]=copia[i]
        pickle.dump((P,E,A),open(SAL+'preparado.pkl','wb'))
