"""Copia un GLB con los hombros más bajos en los hombres, sin tocar el original: baja_hombros.py entrada.glb salida.glb
Gira las clavículas 4,9° hacia abajo en la postura y en sus animaciones y conserva hacia dónde apuntan los brazos.
La malla y la postura de enlace no cambian. En los gestos con el arma se deja como estaba, para no mover el agarre."""
import json,math,re,struct,sys
import numpy as np
K=.5*.17
def por(a,b):
    ax,ay,az,aw=np.moveaxis(np.asarray(a,float),-1,0);bx,by,bz,bw=np.moveaxis(np.asarray(b,float),-1,0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz],-1)
inv=lambda q:np.asarray(q)*[-1,-1,-1,1]
def baja(e,s):
    b=bytearray(open(e,'rb').read());n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);ini=28+n
    x=j['scenes'][0]['extras'];N=j['nodes'];ind={o.get('name'):i for i,o in enumerate(N)}
    if x.get('sexo')!='H':raise SystemExit('No es un hombre: '+e)
    if x.get('hombros'):raise SystemExit('Ya los lleva bajados: '+e)
    padre={c:i for i,o in enumerate(N) for c in o.get('children',[])}
    def ver(a):
        A=j['accessors'][a];V=j['bufferViews'][A['bufferView']];assert A['componentType']==5126 and 'byteStride' not in V
        c={'SCALAR':1,'VEC4':4}[A['type']];return np.frombuffer(b,'<f4',A['count']*c,ini+V.get('byteOffset',0)+A.get('byteOffset',0)).reshape(A['count'],c)
    def en(pistas,i,t):
        if i not in pistas:return np.tile(N[i].get('rotation',[0,0,0,1]),(len(t),1)).astype(float)
        T,Q=pistas[i];k=np.clip(np.searchsorted(T,t,'right')-1,0,max(len(T)-2,0));k2=np.minimum(k+1,len(T)-1);d=T[k2]-T[k]
        u=np.clip(np.where(d>0,(t-T[k])/np.where(d>0,d,1),0),0,1)[:,None];a,c=Q[k],Q[k2];c=np.where((a*c).sum(1,keepdims=True)<0,-c,c)
        r=a*(1-u)+c*u;return r/np.linalg.norm(r,axis=1,keepdims=True)
    def mundo(pistas,i,t):
        r=en(pistas,i,t)
        while i in padre:i=padre[i];r=por(en(pistas,i,t),r)
        return r
    lados=[(ind['Bip01 R Clavicle'],ind['Bip01 R UpperArm'],1),(ind['Bip01 L Clavicle'],ind['Bip01 L UpperArm'],-1)]
    cambios=[];nodos=[]
    for c,a,g in lados:
        assert padre[a]==c;R=np.array([0,0,math.sin(g*K/2),math.cos(g*K/2)])
        def nuevo(p,tc,ta):
            P=mundo(p,padre[c],tc);qc=por(por(por(inv(P),np.tile(R,(len(tc),1))),P),en(p,c,tc))
            W=mundo(p,c,ta);return qc,por(por(por(inv(W),np.tile(inv(R),(len(ta),1))),W),en(p,a,ta))
        z=np.zeros(1);q,r=nuevo({},z,z);nodos+=[(c,q[0]),(a,r[0])]
        for A in j.get('animations',[]):
            if re.search('pistola|arma|porra|escudo',A['name']):continue
            p={};sal={}
            for h in A['channels']:
                if h['target']['path']!='rotation':continue
                S=A['samplers'][h['sampler']];assert S.get('interpolation','LINEAR')=='LINEAR'
                p[h['target']['node']]=(ver(S['input'])[:,0].astype(float),ver(S['output']).astype(float));sal[h['target']['node']]=S['output']
            if c not in p or a not in p:raise SystemExit(f"{A['name']}: falta la pista del hombro")
            q,r=nuevo(p,p[c][0],p[a][0]);cambios+=[(sal[c],q),(sal[a],r)]
    assert len({o for o,_ in cambios})==len(cambios),'pistas compartidas'
    for o,q in cambios:
        A=j['accessors'][o];V=j['bufferViews'][A['bufferView']];q=q.astype('<f4');i=ini+V.get('byteOffset',0)+A.get('byteOffset',0);b[i:i+q.nbytes]=q.tobytes()
        if 'min' in A:A['min'],A['max']=q.min(0).tolist(),q.max(0).tolist()
    for i,q in nodos:N[i]['rotation']=[float(v) for v in q]
    x['percha']=.5;x['hombros']='bajados 4,9 grados'
    t=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode();t+=b' '*(-len(t)%4);r=bytes(b[ini-8:])
    open(s,'wb').write(struct.pack('<III',0x46546c67,2,20+len(t)+len(r))+struct.pack('<II',len(t),0x4e4f534a)+t+r)
if __name__=='__main__':baja(*sys.argv[1:3])
