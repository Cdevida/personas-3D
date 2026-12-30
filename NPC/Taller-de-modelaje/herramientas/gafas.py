"""Media montura, plaquetas, bisagras, terminales y lentes en una sola malla."""
from mats import TAB,material,malla,Sup,FC,np
from uniforme import tubo

def monta(x,oz):
    piel=Sup(x,FC)
    TAB['montura']=((.105,.096,.09),.29,.79,None,None,1)
    TAB['lente']=((.40,.43,.45),.64,0,None,None,1)
    cristal=material('lente')
    b=cristal.node_tree.nodes['Principled BSDF']
    b.inputs['Alpha'].default_value=.045
    b.inputs['Specular IOR Level'].default_value=0
    cristal.surface_render_method='DITHERED'
    v=[];caras=[];materiales=[]
    def suma(p,f,m=0):
        k=len(v)
        caras.extend(tuple(i+k for i in c) for c in f)
        materiales.extend([m]*len(f))
        v.extend(p)
    def hilo(p,r,m=0):
        suma(*tubo(p,r,8),m)
    def mm(a):return np.array(a)*.001+[0,0,oz]
    # La nariz determina el fondo del puente. La cara posterior de cada plaqueta toca la piel.
    fondo=min(piel.rayo(mm([0,-260,h]),[0,1,0])[0][1] for h in [3,5,7])*1000-9
    hilo(mm([[-10,fondo,4],[-7,fondo-1,4.6],[0,fondo-1.6,5],[7,fondo-1,4.6],[10,fondo,4]]),.00104)
    for l in [-1,1]:
        t=np.linspace(0,2*np.pi,73)
        def curva(u):return np.sign(u)*abs(u)**.46
        a=35.8+26.6*curva(np.cos(t))
        z=-7.6+18.1*curva(np.sin(t))+.026*(a-35)
        y=fondo+6*(a/63)**2+.001*(z+6)**2
        borde=mm(np.stack([a*l,y,z],1))
        hilo(borde[:37],.00081)
        hilo(borde[36:],.00022,1)
        suma(borde[:-1],[tuple(range(72))[::l]],2)
        apoyo=piel.rayo(mm([9*l,-250,-5]),[0,1,0])[0]
        hilo([borde[36],apoyo+[0,-.004,.003],apoyo+[0,-.0012,0]],.00055)
        hilo([apoyo+[0,-.0013,h] for h in [-.003,0,.003]],[.00082,.00145,.00082],1)
        # Descanso sobre el hélix, dejando sitio para el pelo de la sien.
        oreja=piel.rayo(mm([81*l,-43,60]),[0,0,-1])[0]
        if oreja is None:raise ValueError('Falta apoyo del hélix')
        h=(oreja[2]-oz)*1000+1
        bisagra=mm([62.3*l,fondo+6,3])
        hilo([bisagra,mm([67*l,fondo+7,3]),mm([68*l,fondo+11,3])],[.0013,.0017,.00135])
        hilo(mm([[68*l,fondo+10,3],[69*l,-143,3.3],[74*l,-101,4],[79*l,-63,h+1],[81*l,-43,h],[81*l,-33,h-1]]),[.0014,.00115,.001,.001,.0011,.0011])
        hilo(mm([[81*l,-36,h],[81*l,-27,h-3],[81*l,-20,h-11],[80*l,-16,h-23]]),[.00135,.0016,.00175,.0013],1)
        print('Apoyos gafas',apoyo,oreja)
    o=malla('gafas',v,caras,mat=material('montura'))
    o.data.materials.append(material('goma'))
    o.data.materials.append(cristal)
    o.data.polygons.foreach_set('material_index',np.array(materiales,'i'))
    return o
