"""Plan de revisión desde la lista que se guardó antes de tocar los gestos."""
from pathlib import Path
import ast,json,sys,re
from informe import avisos
p=Path('Registro/gestos/resto')
def lee(ruta):return json.loads((p/ruta).read_text())
def guarda(ruta,x):(p/ruta).write_text(json.dumps(x,ensure_ascii=False,indent=1)+'\n')
def datos(ruta):return {x['n']:x for x in lee(ruta)}
def cuerpo(x):return [a for a in avisos(x) if a[1] not in ('aire','hundimiento')]
orden=['cotidiano','gestos','oficios','acción','generales','vehículos','especiales','armas','calle']
seleccion=ast.literal_eval(re.search(r'const SELECCION=(\[.*?\]);',(p/'antes/visor.js').read_text())[1])
assert len(seleccion)==27
base=(p/'antes/LISTA.md').read_text().splitlines()
tabla={l.split('|')[2].strip('`'):l.split('|') for l in base if re.match(r'^\|\d+\|',l)}
def plan():
 a=datos('antes/claudia.json')
 assert a.keys()==tabla.keys() and all('peor' in x for x in a.values())
 grupos={c:[] for c in orden}
 for n,x in a.items():
  if n in seleccion:continue
  if 'pendiente' in tabla[n][7] or cuerpo(x):grupos[x['c']].append(n)
 guarda('grupos.json',grupos)
 for c,nombres in grupos.items():
  (p/c).mkdir(exist_ok=True)
  (p/c/'nombres.txt').write_text(' '.join(nombres)+'\n')
 (p/'seleccion.txt').write_text(' '.join(seleccion)+'\n')
 print([(c,len(a))for c,a in grupos.items()])
# Los dos cuerpos usan pistas de distinta duración. Conservar los tiempos de partida en las comparativas.
def ficha(x,actor):
 n=x['n'];dur=x['s']
 _,k,t,_=next(iter(cuerpo(x)),(0,'',dur*.5,0))
 ts=[dur*.16,t,dur*.78]
 giro=[.23,1.04,-.73,.65,-.48,-1.34]
 zona=['R_Hand','L_Hand']
 if k.startswith(('tobillo','rodilla')):zona=['R_Foot','L_Foot']
 if k.startswith('hombro'):zona=[('R' if k[-1]=='D' else 'L')+'_'+b for b in ('Hand','Forearm','UpperArm')]
 if n in ['esperar','hablar_relajado','comentar','mano_en_el_bolsillo','manos_atras']:
  giro=[.4,2.4,-1.4,.95,2.65,-2.14]
  zona=['R_Hand' if not k.endswith('I') else 'L_Hand']
 if n=='hablar_relajado' and actor=='claudia':ts=[6.45,12.53,14.95]
 if n in ['emergencias','hacer_una_foto','tirar_arma','saltear_en_sarten','alisar_con_llana','usar_el_extintor','tomar_nota','vaciar_un_cubo','lanzar_una_bolsa_al_camion','trabajar_bajo_el_coche','cortar_en_tabla','llevar_una_bolsa','coger_del_suelo']:
  zona=['R_Hand'];giro=[.3,1.06,-.6,1.24,-.35,2.35]
 if n=='emergencias':ts=[.1,1.65,2.55]
 if n=='hacer_una_foto':ts=[dur*.18,dur*.48,min(dur*.92,t)]
 if n=='tirar_arma':ts=[0,.58,1.32]
 if n in ['sentado_respaldo','sentarse_de_mayor']:zona=['Pelvis','R_Thigh'];giro=[.4,1.57,-1.2,1.6,-1.5,2.45]
 if n in ['nuca','estirar','estirar_los_brazos']:giro=[.23,1.04,-2.5,1.13,-.86,2.78]
 if n in ['abrir_puerta_con_hacha','cortar_en_tabla']:giro=[2.5,1.45,-1.68,1.27,2.28,-1.65]
 if n=='repartir_pienso':zona=['L_Hand']
 if n=='palmas_de_pie':ts=[.55,t,2.1]
 if n in ['trepar_un_muro','descolgarse','asomarse_y_cubrirse']:giro=[2.6,-2.14,1.51,-2.66,2.1,1.59]
 if 'escaleras' in n:zona=['R_Foot','L_Foot']
 if n in ['subir_escaleras','correr_escaleras_arriba']:giro=[2.5,1.56,-2.14,1.89,-1.62,1.51]
 if n=='coger_del_suelo':ts=[.28*dur,.435*dur,.65*dur];giro=[-.61,1.3,-1.03,.62,1.41,-.21]
 return dict(n=n,modelo=actor.capitalize(),t=[round(min(max(u,0),dur-.016),3) for u in ts],zona=zona,vistas=giro)
def tanda(etapa,c,solo):
 l=[]
 for actor in ['claudia','bruno']:
  a=datos('antes/claudia.json' if actor=='claudia' else c+'/bruno-antes.json')
  for n in lee('grupos.json')[c]:
   if solo and n not in solo:continue
   f=ficha(a[n],actor)
   l.append(dict(archivo=str(p/c/f'{actor}-{n}-{etapa}.jpg'),lista=[f],tam=574))
 guarda(c+'/tanda-'+etapa+'.json',l)
if __name__=='__main__':
 if sys.argv[1]=='plan':plan()
 else:tanda(sys.argv[1],sys.argv[2],sys.argv[3:])
