"""Prueba no destructiva. Usa los pesos del GLB y transforma solo las copias temporales del estudio."""
from exporta_lisa import *
persona=args[0]
carpeta=Path('Personajes',persona,'datos')
oz=float(np.load(Path('Registro/rizo-ra',persona,'anatomia.npz'))['oz'])


def prueba(nombre,giro,flexion):
    g,b=lee(carpeta/'ra-cara.glb')
    piel=g['skins'][0]
    inv=dat(g,b,piel['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    mundo=np.linalg.inv(inv)
    cambios={}
    transformaciones=np.tile(np.eye(4),(54,1,1))
    for j,k in [(4,.32),(5,.68)]:
        a,h=np.radians([giro*k,flexion*k])*.5
        R=mat([0,np.sin(a),0,np.cos(a)],[0,0,0])@mat([np.sin(h),0,0,np.cos(h)],[0,0,0])
        R[:3,3]=mundo[j,:3,3]-R[:3,:3]@mundo[j,:3,3]
        transformaciones[j]=transformaciones[j-1]@R
        # Los nodos de cuello y cabeza sí se mueven en el visor.
        local=inv[j-1]@R@mundo[j]
        rot=local[:3,:3]
        w=np.sqrt(1+np.trace(rot))/2
        q=np.array([rot[2,1]-rot[1,2],rot[0,2]-rot[2,0],rot[1,0]-rot[0,1]])/(4*w)
        nodo=g['nodes'][piel['joints'][j]]
        nodo['rotation']=[*q.tolist(),float(w)]
    for m in g['meshes']:
        for p in m['primitives']:
            if m['name']=='caida':continue
            a=p['attributes']
            x=dat(g,b,a['POSITION'])
            if x[:,1].max()<oz-.205 or g['materials'][p['material']]['name']=='tirantes':continue
            mezcla=paso(oz-.132,oz-.034,x[:,1])*paso(.10,.064,abs(x[:,0]))
            cabeza=paso(oz-.099,oz-.045,x[:,1]+.085*paso(.068,.135,x[:,2]))
            giro_local=np.eye(4)+(transformaciones[4]-np.eye(4))*mezcla[:,None,None]
            giro_local+=(transformaciones[5]-giro_local)*cabeza[:,None,None]
            for atributo in ('POSITION','NORMAL'):
                v=dat(g,b,a[atributo])
                y=np.einsum('ijk,ik->ij',giro_local[:,:3,:3],v)
                y=y+giro_local[:,:3,3] if atributo=='POSITION' else unidad(y)
                ac=g['accessors'][a[atributo]]
                cambios[ac['bufferView']]=y.astype('<f4').tobytes()
                if 'min' in ac:ac.update(min=y.min(0).tolist(),max=y.max(0).tolist())
    guarda(g,b,cambios,carpeta/f'ra-{nombre}.glb')
    puntos=[]
    for p in next(m for m in g['meshes'] if m['name']=='caida')['primitives']:
        a=p['attributes']
        v=dat(g,b,a['POSITION'])
        matrices=transformaciones[dat(g,b,a['JOINTS_0'])]
        mezcla=np.einsum('ij,ijkl->ikl',dat(g,b,a['WEIGHTS_0']),matrices)
        puntos.append(np.einsum('ijk,ik->ij',mezcla[:,:3,:3],v)+mezcla[:,:3,3])
    x=np.vstack(puntos)
    print(nombre,'mínimo en mm',np.round(x[x[:,1].argmin()]*1000,1),'mínimo lateral',round(float(x[abs(x[:,0])>.065,1].min()*1000),1))

if __name__=='__main__':
    prueba('giro',46,0)
    prueba('baja',0,35)
