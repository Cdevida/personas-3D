import {readFileSync,writeFileSync} from 'node:fs'
import {lista} from './acciones.mjs'
import {variantes,fuentes} from './fuentes.mjs'
import {manual,detalle,toma} from './origen.mjs'
import {carga,clips} from '../accion.mjs'
import {reparto} from '../../Cuerpo/datos.mjs'
const leer=r=>readFileSync(r,'utf8')
const pruebas=['Mateo','Lucia','Ramon','Carmen'].map(id=>leer('Comprobacion/'+id+'.txt'))
const medidas=pruebas.map(p=>Object.fromEntries(p.split('\n').filter(l=>l.startsWith('MEDIDA ')).map(l=>{
 const [,,n,r,s,pies,dif]=l.split(' ')
 return [n,{r:+r,s:+s,pies:+pies,dif:+dif}]
})))
const catalogo=JSON.parse(leer('Movimientos-accion.json'))
const inicio=leer('LEEME.md').split('|Movimiento|')[0]
let tabla='|Movimiento|Mateo|Lucía|r|Trabajo manual|\n|---|---|---|---|---|\n'
for(const {nombre:n,titulo} of catalogo){
 const [,,h,m]=lista.find(a=>a[0]==n)
 const dato=(a,m,id)=>/caer|tirarse/.test(n)?"Claves":detalle(n,a,m)+(variantes[id]?.[n]?' · '+(m?'C':'R')+' '+toma(variantes[id][n]):'')
 const valor=k=>Math.min(...medidas.map(v=>v[n][k])).toFixed(3).replace('.',',')
 const extra=fuentes[n]&&/brazos|brazo activo|manos/.test(manual(n))?' ('+valor('s')+')':''
 tabla+='|['+titulo+'](Tiras/'+n+'.jpg)|'+dato(h,false,'Policia_Ramon')+'|'+dato(m,true,'Ciudadana_Carmen')+'|'+valor('r')+extra+'|'+manual(n)+'|\n'
}
carga(readFileSync('Movimientos-accion.bin'))
const maximo=k=>Math.max(...pruebas.map(p=>+p.split(' '+k+'=')[1].split('/')[0])).toFixed(2).replace('.',',')
function rango(patron){
 const v=reparto.flatMap(id=>Object.entries(clips(id)).filter(([n])=>patron.test(n)).flatMap(([,c])=>c.impactos.map(g=>g.velocidad)))
 return [Math.min(...v),Math.max(...v)].map(x=>x.toFixed(2).replace('.',',')).join('–')
}
if(!pruebas.every(p=>p.includes('28 parejas')&&p.includes('\n0 combinaciones')))throw Error('Revisar las pruebas')
const resumen=`
## Comprobaciones y límites

- [Mano izquierda](Comprobacion/identidad-mano.txt). Tras generar la ronda 3, conservar su binario en Referencia. Para reproducir solo este retoque, ejecutar \`nice -n 10 node taller/retoque.mjs /tmp/accion-retoque.bin\`. Con \`BINARIO=/tmp/accion-retoque.bin\` se pueden ejecutar tanto las pruebas como \`nice -n 10 node taller/identidad-mano.mjs\`. La comparación admite cambios del antebrazo izquierdo a las falanges únicamente durante el agarre y sus transiciones.
- En Detalle, los archivos [de apuntado](Detalle/agarre_apuntar.jpg) y [de disparo](Detalle/agarre_disparar.jpg) y los demás con prefijo «agarre_» muestran tres momentos desde la derecha del personaje, de frente y desde la izquierda. Se generan con \`bash taller/tiras-mano.sh\`. En cada fotograma de agarre se mide la distancia mínima de la palma y de la zona distal de cada dedo a la malla derecha o al mango. La profundidad se contrasta con los triángulos de la derecha y una aproximación de los sólidos del arma. Al unir y separar se comprueba la profundidad, sin exigir contacto. El pulgar derecho conserva su postura original.

- [Comparación clip a clip](Comprobacion/identidad.txt) con \`nice -n 10 node taller/ronda.mjs\`. Se comparan los bloques binarios y los metadatos de las 152 pistas protegidas, salvo los índices de almacenamiento y la colocación de la pareja de empujón. Usar \`pareja.instante\` para el contacto, que depende de la talla del receptor.
- Las caídas se resuelven por apoyos. Se mide el hueco bajo la suela más baja hasta que la cadera llega a 12 mm del suelo de espaldas, o hasta el primer apoyo de cadera, rodilla o mano en las otras dos. El límite es 9 mm. [Contraste con la ronda anterior](Comprobacion/caidas.txt) mediante \`nice -n 10 node taller/contraste.mjs\`. Se registra la proximidad del tronco a 27 mm y la de la cabeza a 12 mm. Se comprueba la gravedad en las fases de vuelo de los saltos.
- En el bate se mide cada falange distal una vez cerrado el agarre. La desviación máxima de muñeca es de ${maximo('muñeca_bate')}°. El desvío entre el cañón y la dirección de la cabeza al apuntar o disparar llega a ${maximo('desvío')}°. Los ojos se aproximan a partir de la cabeza. La mayor separación medida en las falanges distales del bate es de ${maximo("yemas_mm")} mm. No se simula la presión entre las dos manos. Según el ángulo aún se ve hueco entre los puños y el pulgar puede quedar poco cruzado.

- Desde Accion, ejecutar \`nice -n 10 node pruebas.mjs Mateo\` y repetir con Lucia, Ramon y Carmen. Con \`DATOS=1\` se imprimen también las columnas de [Comprobacion](Comprobacion/) en orden de correlación completa, sin manos, recorrido máximo de un pie en cm y grados medios frente al referente del otro sexo. [Medidor externo](Comprobacion/vida.txt). Para reconstruir la ronda 3 previa a este retoque, usar \`nice -n 10 node taller/fabrica.mjs\` y \`bash taller/tiras.sh\`.
- En LOD0, máximos de ${maximo('muñeca')}° entre antebrazo y metacarpo medio, ${maximo('pulgar_separado_mm')} mm de separación del pulgar en puños, ${maximo('arrastre_mm')} mm de arrastre durante los apoyos detectados y ${maximo('hundimiento_mm')} mm de hundimiento. Impactos en m/s de ${rango(/directo|gancho|combinacion/)} en puños, ${rango(/patada/)} en patadas y ${rango(/batazo/)} en la punta del bate.
- 112 encajes, con distancia máxima de ${maximo('encaje_mm')} mm. El empujón se comprueba por las dos manos contra el torso y las clavículas. Con mucha diferencia de talla el contacto queda alto, sobre todo con Mateo y Carmen. Se comprueban las zonas del choque de dos fotogramas antes a seis después, los bates de uno antes a uno después y las pelvis durante toda la escena. Puede haber cruces de ropa o de otras extremidades. Los apoyos se detectan por altura y velocidad. El giro de talón y la transición de carga pueden deslizar fuera de esos intervalos.
- El agarre se mide sobre vértices contra los sólidos principales. Los arcos de las esposas cierran por separado. Se mide el centro respecto al antebrazo. Puede haber cruces con las mangas. El forcejeo puede perder contacto al final. El arrastre alterna apoyos por fase de avance, sin fijar cada codo al suelo. El retroceso y la recarga son gestos manuales. No he probado la reproducción en tiempo real dentro del visor.
`
writeFileSync('LEEME.md',inicio+tabla+resumen)
