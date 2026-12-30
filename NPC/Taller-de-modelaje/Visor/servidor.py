"""Visor del Taller de modelaje: sirve la página y la lista de personajes, solo en este equipo.
Los personajes salen solos: basta con que haya un GLB en Personajes/<Nombre>/modelo."""
import json,os,re,sys
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote,unquote,urlsplit
V=Path(__file__).resolve().parent;NPC=V.parent.parent;PER=V.parent/'Personajes';MUE=NPC/'Reparto/Muestra-25'
BIB=NPC/'Biblioteca'
OBJETOS=[NPC/x for x in('Oficios/Objetos','Reparto/Accesorios','Armas-realistas/Modelos','Armas/Modelos')]
ABIERTAS=[V,PER,MUE,BIB/'Juego',BIB/'indice.json',BIB/'mallas6.mjs',*OBJETOS];PUERTO=int(next((a for a in sys.argv[1:] if a.isdigit()),8920))
FOTOS={'01':'Cuerpo entero','02':'Tres cuartos','03':'Cara','04':'Perfil','05':'Pelo','06':'Manos','07':'Uniforme','08':'En la calle'}
def url(p):return '/'+quote(str(p.relative_to(NPC)))
def lista():
    d={}
    def ficha(n):return d.setdefault(n,dict(nombre=n,oficio='',versiones={},fotos=[],cara=None))
    if PER.is_dir():
        for c in sorted(PER.iterdir()):
            fs=sorted((c/'fotos').glob('0*.png'))
            if fs:
                f=ficha(c.name);f['fotos']=[dict(url=url(p),titulo=FOTOS.get(p.name[:2],p.stem)) for p in fs];f['cara']=next((x['url'] for x in f['fotos'] if x['titulo']=='Cara'),None)
    for p in [*PER.glob('*/modelo/*.glb'),*MUE.glob('*/*.glb')]:
        m=re.fullmatch(r'(?:([^_]+)_)?([^_]+)_(cine|LOD\d|cuerpo)',p.stem)
        if not m:continue
        f=ficha(m[2]);f['oficio']=m[1] or f['oficio'];s=p.stat();a=f['versiones'].get(m[3])
        if not a or a['fecha']<s.st_mtime:f['versiones'][m[3]]=dict(url=url(p),mb=round(s.st_size/1e6,1),fecha=s.st_mtime)
    for n,f in d.items():
        c=V/'caras'/(n+'.jpg')
        if c.exists():f['cara']=url(c)
    return sorted(d.values(),key=lambda f:(not f['versiones'],f['nombre']))
def gestos():
    """Movimientos de la Biblioteca que hace una persona sola y cuyos objetos tienen modelo."""
    if not (BIB/'indice.json').exists():return []
    mallas=set(re.findall(r'"([^"]+)":\["',(BIB/'mallas6.mjs').read_text()))
    def modelo(n):return next((url(p) for d in OBJETOS for s in('','_LOD1','_LOD2','_LOD0') if (p:=d/(n+s+'.glb')).exists()),'malla:'+n if n in mallas else None)
    l=[]
    for x in json.loads((BIB/'indice.json').read_text()):
        o={y['nombre']:modelo(y['nombre']) for y in x.get('objetos') or []}
        if x['categoria']=='uip':
            # Escudo y visera integrados en el GLB. La correa se genera en el visor.
            for nombre in ('escudo','visera','correa','porra'):
                if nombre in o:o[nombre]='equipo:'+nombre
        if (x['categoria']=='uip' or not x.get('pareja') or x.get('grupo')=='Golpear') and all(o.values()):l.append(dict(n=x['nombre'],t=x.get('titulo') or x['nombre'].replace('_',' ').capitalize(),c=x['categoria'],o=o))
    base=next(x for x in l if x['n']=='radio')
    l.insert(l.index(base)+1,dict(n='sacar_la_radio',t='Sacar la radio y hablar',c=base['c'],o={'emisora':'malla:emisora'}))
    return l
class H(SimpleHTTPRequestHandler):
    def __init__(s,*a):super().__init__(*a,directory=str(NPC))
    def do_GET(s):
        r=urlsplit(s.path).path
        if r=='/':s.send_response(302);s.send_header('Location',url(V/'index.html'));s.end_headers();return
        if r in('/lista.json','/gestos.json'):
            b=json.dumps(lista() if r=='/lista.json' else gestos(),ensure_ascii=False).encode();s.send_response(200);s.send_header('Content-Type','application/json; charset=utf-8');s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b);return
        super().do_GET()
    def send_head(s):
        p=Path(s.translate_path(s.path)).resolve()
        if not p.is_file() or not any(p.is_relative_to(a) for a in ABIERTAS):s.send_error(404);return None
        return super().send_head()
    def end_headers(s):s.send_header('Cache-Control','no-cache');super().end_headers()
    def log_message(s,*a):pass
H.extensions_map={**H.extensions_map,'.js':'text/javascript','.mjs':'text/javascript','.glb':'model/gltf-binary'}
if __name__=='__main__':
    if '--lista' in sys.argv:print(json.dumps(lista(),ensure_ascii=False,indent=1))
    else:print(f'http://127.0.0.1:{PUERTO}',flush=True);ThreadingHTTPServer(('127.0.0.1',PUERTO),H).serve_forever()
