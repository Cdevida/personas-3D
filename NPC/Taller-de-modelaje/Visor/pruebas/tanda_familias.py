from resto import *
import sys
F=lee('base186/familias.json')
G=lee('grupos.json')
etapa=sys.argv[1]
a=datos('antes/claudia.json')
lista=[]
for actor in ['claudia','bruno']:
 for f,ns in F.items():
  if sys.argv[2:] and f not in sys.argv[2:]:continue
  grupo='armas' if ns[0] in G['armas'] else 'calle'
  m=a if actor=='claudia' else datos(grupo+'/bruno-antes.json')
  nombre=max(ns,key=lambda n:max(cuerpo(m[n]),default=(0,))[0])
  if f in ['pistola','revolver','escopeta','ametralladora','pistola_grande']:nombre=next((x for x in ns if x.endswith('alzar')),nombre)
  if f in ['barra_hierro','bate']:nombre=next(x for x in ns if x.endswith('descendente_cargado'))
  ficha0=ficha(m[nombre],actor)
  ficha0['zona']=['R_Hand'];ficha0['vistas']=[.34,1.14,-.67,1.03,-.33,1.99]
  if 'detras' in nombre:ficha0['vistas']=[2.6,-2.36,.74,2.4,1.68,-2.69]
  if 'recargar' in nombre:ficha0['zona']=['L_Hand','R_Hand']
  if f=='precision':ficha0['vistas']=[.81,1.34,-1.02,1.12,-.87,1.64]
  lista.append(dict(archivo=str(p/grupo/f'{actor}-{f}-{etapa}.jpg'),lista=[ficha0],tam=575))
guarda('base186/tanda-'+etapa+'.json',lista)
