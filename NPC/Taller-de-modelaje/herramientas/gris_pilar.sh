#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
bash herramientas/taller.sh Pilar gris encaje silueta
nice -n 10 python3 herramientas/ajusta_estudio.py --persona Pilar previo
cd Personajes/Pilar
cp datos/cotas.txt datos/encaje.txt
for i in 03 04;do cp laminas/encima-$i.png datos/gris-$i.png;done
nice -n 10 python3 - <<'PY'
from PIL import Image
a=Image.new('L',(2434,1448),110)
for n,x,rec in [('frente',0,(93,0,993,1448)),('oblicua',900,None),('cuerpo',1903,None)]:
 b=Image.open('datos/'+n+'.png').convert('L')
 if rec:b=b.crop(rec)
 else:b=b.resize((1003 if x==900 else 531,1003 if x==900 else 1448))
 a.paste(b,(x,(1448-b.height)//2))
a.save('laminas/gris.png')
PY
