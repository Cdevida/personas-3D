"""Peinados UIP en el espacio local de Bip01 Head. Se parte siempre del respaldo."""
from exporta_laminas import argumentos,lee,dat,G
from exporta_lisa import guarda
from pelo_laminas import unidad,paso,esfera,superficie
import melena_lisa as lisa
from pathlib import Path
from PIL import Image
import runpy,numpy as np,io

registro=Path('Registro/pelo-uip')
estilos={
 'Asier':('degradado','181719 2a292b 484342 695d54',(.01,.04,.08),14),
 'Alvaro':('degradado','211d1a 3e3430 624d41 9e9794',(.045,.13,.32),9),
 'Fabian':('bucle','100e0e 211c1a 3d3330 726458',(.005,.04,.11),21),
 'Almudena':('raya','201615 39251f 684734 ac8159',(.015,.07,.15),19),
 'Sebastian':('corto','211b19 372b26 58433a a29c96',(.025,.105,.36),6),
 'Begona':('cresta','161416 28262a 453f40 979395',(.035,.095,.25),23),
 'Araceli':('trenza','2e241f 584638 826a52 b6a37f',(.02,.08,.19),6),
}

def mapa(nombre):
    tipo,colores,canas,_=estilos[nombre]
    directorio=registro/nombre
    directorio.mkdir(exist_ok=True)
    anterior=lisa.registro
    try:
        lisa.registro=directorio
        lisa.atlas(colores.split(),canas)
    finally:lisa.registro=anterior
    im=np.array(Image.open(directorio/'liso.png'))
    # Raíces escalonadas y bordes porosos, sin escalón rectangular al aplicar MASK.
    y,x=np.indices((2048,2048),dtype='f')
    u=x*6/2048%1;v=y*3/2048%1
    r=np.random.default_rng(413)
    op=paso(0,.15,v)*paso(0,.22,np.minimum(u,1-u))
    im[:,:,3]=np.where(r.random(op.shape)<op**.74,im[:,:,3],0)
    im[:,:,:3]=np.clip(im[:,:,:3]*1.12,0,255)
    if tipo!='trenza':
        alfa=im[:683,:341,3]
        alfa[:]=np.maximum(alfa,np.where(r.random(alfa.shape)<paso(.03,.24,v[:683,:341]),255,0))
        if tipo=='degradado':
            alfa[r.random(alfa.shape)>paso(.02,.23,v[:683,:341])]=0
        if tipo=='degradado' and nombre!='Alvaro':
            # Degradado por grupos de hebras de la base, sin modificar la piel.
            tramo=v[:683,:341]
            corte=r.uniform(.01,.19,(1,341))
            alfa[tramo<corte]=0
            tono=np.array([21,17,14])
            im[:683,:341,:3]=np.clip(im[:683,:341,:3]*.82+(1-paso(.05,.46,tramo))[...,None]*tono,0,255)
        im[:683,:341,:3]=np.maximum(im[:683,:341,:3],np.array(list(bytes.fromhex(colores.split()[0]))))
    Image.fromarray(im).save(directorio/'liso.png')
    return Image.fromarray(im)

def cuero(datos,centro,nombre):
    a,e=np.meshgrid(np.arange(-180,180,3),np.arange(-60,91,3))
    if nombre in ("Araceli","Begona"):e=np.maximum(e,np.interp(abs(a),[0,50,80,110,140,180],[18,10,-10,-20,-42,-51]))
    else:e=np.maximum(e,np.interp(abs(a),[0,50,61,80,110,140,180],[18,10,-38,-38,-30,-42,-51]))
    pesos=datos["W"].copy()
    pesos[:,5]+=pesos[:,4]
    datos=dict(x=datos["x"],caras=datos["caras"],W=pesos)
    d=esfera(a,e).reshape(-1,3)
    radios=np.linalg.norm(superficie(datos,centro,d)-centro,axis=1).reshape(a.shape)
    radios=(4*radios+sum(np.roll(radios,k,1) for k in (-1,1))+radios[np.maximum(0,np.arange(len(radios))-1)]+radios[np.minimum(len(radios)-1,np.arange(len(radios))+1)])/8
    # La oreja queda fuera del cuero cabelludo.
    for i in range(len(radios)):
        zona=(abs(a[i])>=72)&(abs(a[i])<=115)&(e[i]<18)
        radios[i,zona]=np.minimum(radios[i,zona],np.interp(abs(a[i,zona]),[72,88,115],[.083,.078,.09]))
    radios=np.pad(radios,((0,0),(2,2)),mode='wrap')
    def punto(d):
        x,y,z=d.T
        k=np.degrees(np.arctan2(x,-y))/3+62
        h=np.degrees(np.arcsin(np.clip(z,-1,1)))/3+20
        h=np.clip(h,0,len(radios)-1.001)
        i,j=h.astype(int),k.astype(int)
        mezcla=lambda z:radios[z,j]*(1-k+j)+radios[z,j+1]*(k-j)
        return centro+d*(mezcla(i)*(1-h+i)+mezcla(i+1)*(h-i))[:,None]
    return punto

def corto(nombre,r,d,a,e,b,t,capa,alto):
    n=len(a)
    frente=paso(94,35,abs(a))*paso(19,38,e)
    sien=paso(18,53,abs(a))*paso(127,80,abs(a))*paso(51,15,e)
    arriba=np.maximum(frente,paso(22,59,e))
    if estilos[nombre][0]=='degradado':
        polo=unidad(np.array([.15,.42,1.]))
        direccion=unidad(d*(d@polo)[:,None]-polo+.32*np.cross(polo,d))
        largo=r.uniform(.12,.25,n)*(.68+arriba)
        arco=np.minimum(largo,np.radians(np.maximum(4,e-b+4)))
        giro=r.normal(0,.026 if nombre=="Alvaro" else .010,(n,1,1))
        guia=unidad(d[:,None]+direccion[:,None]*arco[:,None,None]*t+np.cross(d,direccion)[:,None]*giro*np.sin(t*4.4))
        if nombre=='Asier':
            guia=unidad(guia+np.cross(d,direccion)[:,None]*np.sin(t*5.2)*.079*arriba[:,None,None])
        altura=(2.3+(alto-2.3)*arriba)*r.uniform(.58,1.19,n)*(1.27 if capa else 1)
        relieve=altura[:,None,None]*(np.sin(t*2.7)*.78+.23*t)
        gris=np.minimum(2,np.floor(.19+1.27*sien+r.random(n))).astype(int)
        return guia,relieve,gris
    if nombre=='Fabian':
        superior=np.maximum(paso(9,49,e),paso(110,154,abs(a))*.63)
        tamanio=(.19+.81*superior)*(.48+.52*paso(-3,19,e-b))
        alto_rizo=r.uniform(12,21,n)*tamanio*(1.15 if capa else .91)
        lateral=unidad(np.cross(d,[0,0,1]))
        normal=np.cross(d,lateral)
        fase=r.uniform(0,6.28,(n,1,1))+t*r.uniform(5.1,8.2,(n,1,1))
        radio=tamanio[:,None,None]*paso(0,.35,t)*r.uniform(.049,.086,(n,1,1))
        giro=radio*(np.cos(fase)*lateral[:,None]+np.sin(fase)*normal[:,None])
        # La vuelta discurre en el plano del mechón. La cara exterior sigue el volumen.
        guia=unidad(d[:,None]+giro*.67-t*[0,0,.213]+t*lateral[:,None]*.11)
        relieve=alto_rizo[:,None,None]*(t*.63+.52*np.sin(2.4*t))
        relieve+=2.7*np.sin(fase)*t
        return guia,relieve,r.choice(3,n,p=[.69,.25,.06])
    if nombre=='Almudena':
        u=t[...,0]
        fleco=r.random((n,1))<.24
        fase=r.uniform(0,1,(n,1))
        origen=np.where(fleco,21+r.normal(0,4,(n,1)),a[:,None])
        raiz=np.where(fleco,37+fase*43,b[:,None]+(86-b[:,None])*fase)
        giro=np.sign(origen)*paso(180,111,abs(origen))*r.uniform(25,51,(n,1))
        az=origen+np.where(fleco,-72-43*fase,giro)*u
        az+=np.where(fleco,7,13)*np.sin(6*u+origen*.085)*u
        lateral=(~fleco)&(abs(origen)>42)&(abs(origen)<78)&(fase<.45)
        az=np.where(lateral,origen*(1-u)+np.sign(origen)*76*u,az)
        final=np.interp(abs(a),[0,25,55,80,105,130,180],[24,17,5,0,-22,-39,-48])[:,None]
        final=np.where(fleco,15*fase-9,final)+r.normal(0,4,(n,1))
        final=np.where(lateral,r.uniform(-17,2,(n,1)),final)
        raiz=np.where((fase>.78)&(~fleco),87,raiz)
        el=raiz*(1-u)+final*u+6*np.sin(u*3.4)
        guia=esfera(az,el)
        aire=r.uniform(10,21,(n,1))*(1.28 if capa else 1)
        relieve=(aire*np.sin(u*2.7)+13*u**5+3*np.sin(7*u+origen*.12)*u)[...,None]
        relieve+=paso(80,87,raiz)[...,None]*np.sin(t*5)*5
        return guia,relieve,r.choice(3,n,p=[.58,.34,.08])
    if estilos[nombre][0]=='corto':
        gris=np.clip(np.floor(.09+1.65*sien+.28*paso(180,110,abs(a))*paso(30,60,abs(a))+r.random(n)),0,2).astype(int)
        largo=r.uniform(.16,.33,n)
        giro=r.normal(0,.29,n)
        vector=np.stack([giro,-.83*arriba+giro*.5,-1+.65*arriba],1)
        guia=unidad(d[:,None,:]+vector[:,None,:]*t*largo[:,None,None])
        altura=(2.7+(alto-2.7)*arriba)*r.uniform(.52,1.1,n)*(1.36 if capa else 1)
        relieve=altura[:,None,None]*(np.sin(t*2.35)*.68+.46*t)
        return guia,relieve,gris
    plata=1.7*sien+.66*frente*paso(62,36,e)
    gris=np.clip(np.floor(plata+r.random(n)),0,2).astype(int)
    giro=r.normal(0,.35,n)
    vector=np.stack([giro-.8*arriba,.14+giro*.6,2*arriba-1],1)
    largo=r.uniform(.26,.43,n)*(.46+1.1*arriba)
    fin=unidad(d+vector*largo[:,None])
    guia=unidad(d[:,None,:]+(fin-d)[:,None,:]*t)
    guia=unidad(guia+np.sin(t*4.8)*np.stack([giro,giro*.45,giro*.4],1)[:,None,:]*.031)
    altura=(5+arriba*(alto-6)+6*frente)*r.uniform(.58,1.18,n)*(1.3 if capa else 1)
    relieve=altura[:,None,None]*(np.sin(t*2.35)*.75+.27*t)
    return guia,relieve,gris

def fondo(nivel,punto,linea,fraccion):
    # Bandas contiguas sobre el cuero con transición perforada en el nacimiento.
    n,m=[(88,16),(56,10),(32,6)][nivel]
    n=min(n,max(8,int(fraccion/(2*m))))
    a=np.linspace(-180,180,n+1)
    b=np.interp(abs(a),[0,20,36,49,60,67,76,88,102,115,130,155,180],linea)
    b+=1.2*np.sin(np.radians(a*15))+.6*np.cos(np.radians(a*37))
    s=np.linspace(0,1,m+1)
    e=b[:,None]+(89.98-b[:,None])*s
    d=esfera(np.broadcast_to(a[:,None],e.shape),e).reshape(-1,3)
    v=punto(d)+d*(.0028+.001*nivel)
    k=np.arange(len(v)).reshape(n+1,m+1)
    indices=np.stack([k[:-1],k[1:]],2).ravel()
    i=np.arange(n*(m+1)*2).reshape(n,m+1,2)[:,:-1,0].ravel()
    f=(i[:,None]+[0,1,2,1,3,2]).ravel()
    u=np.tile([.14,.86],n*(m+1))/6
    w=np.tile(np.repeat(.02+.79*s,2),n)/3
    return v[indices],unidad(d[indices]/[.82,1.08,1.04]),np.c_[u,w],f

def peina(nombre,nivel,tope,centro,punto,linea):
    tipo,_,_,alto=estilos[nombre]
    r=np.random.default_rng(737)
    trenza=tipo=='trenza'
    base=None
    if tipo in ('cresta','raya','bucle','degradado'):
        inicio=np.array(linea)
        if tipo=='degradado' and nombre!='Alvaro':inicio=inicio+[-3,-4,-4,-1,1,-1,-4,4,5,4,2,1,1]
        if tipo=='bucle':inicio=inicio+[0,0,0,0,6,14,19,18,16,15,12,10,9]
        base=fondo(nivel,punto,inicio,tope*.32)
        tope-=len(base[3])//3
    for capa,porcion in enumerate((.66,.34)):
        m=[5,4,3][nivel] if not capa else [4,3,2][nivel]
        if tipo=='degradado':m=([5,3,2] if nombre=='Asier' else [3,2,2])[nivel]
        if tipo=='bucle':m=[6,4,3][nivel]
        if tipo=='corto':m=2
        if tipo=='raya':m=[8,6,4][nivel]
        ancho=1
        n=int(tope*porcion/(2*m*ancho))
        a=(np.arange(n)*137.508+r.uniform(-4,4,n))%360-180
        b=np.interp(abs(a),[0,20,36,49,60,67,76,88,102,115,130,155,180],linea)
        b+=np.sin(a*.27)+.6*np.cos(a*.75)
        if tipo=='corto':
            b+=np.interp(abs(a),[0,45,63,75,89,108,140,180],[7,4,2,-2,15,12,10,9])

        if nombre=='Alvaro':b+=2+paso(45,76,abs(a))*9
        elif tipo=='degradado':
            b+=-1+paso(40,76,abs(a))*r.uniform(2,12,n)
            b-=13*paso(56,73,abs(a))*paso(91,74,abs(a))
        if tipo=='bucle':b+=paso(45,76,abs(a))*12
        if tipo=='cresta':b+=paso(32,0,b)*6
        borde=r.random(n)<(.28 if not capa else .57)
        e=np.where(borde,b+r.uniform(-5 if capa else -2,5,n),np.degrees(np.arcsin(1-r.random(n)*(1-np.sin(np.radians(b))))))
        if nombre=='Sebastian' and capa:
            k=n//5
            a[:k]=r.choice([-1,1],k)*r.uniform(63,80,k)
            e[:k]=r.uniform(-23,12,k)
        d=esfera(a,e)
        t=np.linspace(0,1,m+1)[None,:,None]
        grado=paso(12,55,e)
        if trenza:
            # Integrar hacia atrás y arriba en la sien, hacia el eje en la nuca.
            curva=[d]
            longitud=r.uniform(.53,.93,n)*np.where(capa,.8,1)
            for k in range(m):
                x,y,z=curva[-1].T
                nuca=paso(.15,.83,y)
                sentido=np.stack([-.88*x*nuca,.95-.7*nuca,.8-1.08*nuca],1)
                avance=sentido-curva[-1]*np.sum(sentido*curva[-1],1)[:,None]
                curva.append(unidad(curva[-1]+avance*longitud[:,None]/m))
            guia=np.stack(curva,1)
            altura=(alto+r.uniform(-1.6,1.6,n))*(1+.45*capa)
            relieve=altura[:,None,None]*np.sin(t*2.7)+.4
            gris=r.choice(3,n,p=[.65,.29,.06])
        else:
            guia,relieve,gris=corto(nombre,r,d,a,e,b,t,capa,alto)
        tang=unidad(np.gradient(guia,axis=1))
        lado=unidad(np.cross(tang,guia))
        anchura=(r.uniform(14,21,n) if trenza else r.uniform(8,15,n))*[1,1.22,1.52][nivel]
        if tipo=='raya':anchura*=1.83
        if tipo=='corto':anchura*=.74
        if tipo=='bucle':
            anchura*=.55+.45*paso(5,39,e)
            lado=unidad(np.cross(guia,[0,0,1]))
        if tipo=='degradado':
            anchura*=.38+.45*paso(2,27,e-b) if nombre=='Alvaro' else .25+.63*paso(-3,34,e-b)
        anchura*=np.where(borde,.68,1)*(.32 if capa else 1)
        anchura*=np.where(capa & (r.random(n)<.28),.25,1)
        s=np.linspace(-.5,.5,ancho+1)[None,None,:,None]
        if not trenza:anchura*=np.where(capa,.85,1)
        radio=anchura[:,None,None,None]*s*(.36+.64*np.sin(t[:,:,None,:]*2.95))
        if not trenza:radio*=1-.88*t[:,:,None,:]**3
        eje=unidad(guia[:,:,None,:]+lado[:,:,None,:]*radio*.0105)
        v=punto(eje.reshape(-1,3)).reshape(eje.shape)
        h=relieve[:,:,None,:]+1.25-1.6*s*s
        v+=eje*h*.001
        if tipo=='raya':
            v[...,2]-=t[:,:,None,0]**3*r.uniform(.007,.018,(n,1,1))
        nor=unidad(eje/[.82,1.08,1.04])
        u=(r.integers(0 if trenza else 1,6,size=(n,1,1,1))+.5+.97*s)/6
        w=(gris[:,None,None,None]+.015+.98*t[:,:,None,:])/3
        uv=np.concatenate(np.broadcast_arrays(u,w),axis=-1)
        i=np.arange(n*(m+1)*(ancho+1)).reshape(n,m+1,ancho+1)[:,:-1,:-1].ravel()
        f=i[:,None]+np.array([0,1,ancho+1,1,ancho+2,ancho+1])
        tarjeta=v.reshape(-1,3),nor.reshape(-1,3),uv.reshape(-1,2),f.ravel()
        if base and not capa:
            base=(*base[:3],base[3]+len(tarjeta[0]))
            tarjeta=tuple(np.concatenate(x) for x in zip(tarjeta,base))
        yield tarjeta

def exporta(nombre,solo=False):
    base=Path('Registro/antes-pelo-uip')/nombre
    datos=np.load(base/'anatomia.npz')
    ficha=runpy.run_path(str(base/'ficha.py'))
    oz=float(datos['oz'])
    centro=np.array([0,ficha['craneo'],oz+.012])
    punto=cuero(datos,centro,nombre)
    imagen=mapa(nombre)
    for archivo in sorted((base/'modelo').glob('*.glb')):
        version=archivo.stem.split('_')[-1]
        if solo and version!='LOD0':continue
        nivel={'LOD1':1,'LOD2':2}.get(version,0)
        g,b=lee(archivo)
        cambios={}
        def cambia(i,x):
            ac=g['accessors'][i];j=ac['bufferView']
            assert not ac.get('byteOffset') and not g['bufferViews'][j].get('byteStride')
            v=np.asarray(x,dtype=dat(g,b,i).dtype)
            ac['count']=len(v)
            if 'min' in ac:ac.update(min=v.min(0).tolist(),max=v.max(0).tolist())
            cambios[j]=v.tobytes()
        def tri(p):return g['accessors'][p['indices']]['count']//3
        pelo=next(m for m in g['meshes'] if m['name']=='cabello')['primitives']
        def material(p):return g['materials'][p['material']]['name']
        if nombre in ('Begona','Sebastian','Alvaro','Asier'):
            pelo[:]=[p for p in pelo if material(p) not in (('cana','ceja') if nombre=='Sebastian' else ('cana',))]
        piezas=[next(p for p in pelo if material(p)==k) for k in ('mechon','brillo')]
        def total():return sum(tri(p) for m in g['meshes'] for p in m['primitives'])
        resto=sum(tri(p) for p in pelo if p not in piezas and material(p) not in ('ceja','cana','barba'))
        if nombre=='Almudena':
            # Solo el añadido final de patillas de acabado_fila.py. Conservar las cejas.
            ceja=next(p for p in pelo if material(p)=='ceja')
            cantidad=dict(LOD0=152,cuerpo=152,LOD1=68,LOD2=30,cine=300)[version]
            i=ceja['indices']
            cambia(i,dat(g,b,i)[:-36*cantidad])
        if nombre=='Asier':resto+=sum(tri(p) for p in pelo if material(p)=='ceja')
        tope=min([18000,7000,2500][nivel]-resto,[90000,40000,15000][nivel]-total()+sum(map(tri,piezas)) if version.startswith('LOD') else 18000)
        assert tope>200,tope
        salida=io.BytesIO()
        (imagen.resize((1024,1024),Image.Resampling.LANCZOS) if nivel else imagen).save(salida,'PNG',compress_level=2)
        cambios[len(g['bufferViews'])]=salida.getvalue()
        g['images'].append(dict(bufferView=len(g['bufferViews']),mimeType='image/png'))
        g['bufferViews'].append(dict(buffer=0))
        g['textures'].append(dict(source=len(g['images'])-1))
        for p,(v,n,uv,f) in zip(piezas,peina(nombre,nivel,tope,centro,punto,ficha['linea'])):
            at=p['attributes']
            cambia(at['POSITION'],(v-datos['q'][5])@G.T)
            cambia(at['NORMAL'],n@G.T)
            cambia(at['TEXCOORD_0'],uv)
            cambia(at['COLOR_0'],np.ones_like(v))
            if nombre in ('Fabian','Alvaro','Asier'):
                caras=f.reshape(-1,3)
                A,B,C=v[caras].transpose(1,0,2)
                invertir=(np.cross(B-A,C-A)*n[caras[:,0]]).sum(1)<0
                caras[invertir]=caras[invertir,::-1]
            cambia(p['indices'],f)
            # Mismo eje de recogida que campamento. Margen dentro del cráneo para los pelillos.
            a=v-[0,-.055,oz]
            radio=np.linalg.norm(a/[.09,.113,.117],axis=1)
            peso=paso(-.022,.008,v[:,2]-oz-.25*np.maximum(-v[:,1]-.061,0))
            delta=-a*(peso*np.maximum(0,1-1/np.maximum(.01,radio)))[:,None]
            if nombre=='Almudena':
                from recogido_uip import aplasta
                delta=aplasta(v,delta,oz,paso)
            cambia(p['targets'][0]['POSITION'],delta@G.T)
            m=dict(name=material(p),doubleSided=True,alphaMode='MASK',alphaCutoff=.39,
                   pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(g['textures'])-1),metallicFactor=0,roughnessFactor=.69))
            if nombre in ('Fabian','Alvaro','Asier'):
                m['pbrMetallicRoughness']['roughnessFactor']=.88
                m['extensions']={'KHR_materials_specular':dict(specularFactor=.16)}
                if 'KHR_materials_specular' not in g.setdefault('extensionsUsed',[]):g['extensionsUsed'].append('KHR_materials_specular')
            g['materials'][p['material']]=m
        # Las cejas reales están en ceja_uip del cuerpo. Retirar hebras del peinado previo.
        if nombre in ('Araceli','Begona','Almudena','Fabian'):
            assert any(material(p)=='ceja_uip' for p in g['meshes'][0]['primitives'])
            pelo[:]=[p for p in pelo if material(p)!='ceja']
        cuenta=sum(map(tri,pelo))
        assert cuenta<=[18000,7000,2500][nivel]
        if version.startswith('LOD'):assert total()<=[90000,40000,15000][nivel]
        print(nombre,version,total(),cuenta,flush=True)
        guarda(g,b,cambios,Path('Personajes',nombre,'modelo',archivo.name))

if __name__=='__main__':exporta(argumentos[0],'muestra' in argumentos)
