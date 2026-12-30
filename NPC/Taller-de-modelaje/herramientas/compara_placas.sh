#!/bin/bash
set -eu
for n in Asier Alvaro;do
for version in antes despues;do
bash herramientas/gpu.sh nice -n 10 blender -b -t 3 --factory-startup --python-exit-code 1 -P herramientas/compara_placas.py -- --persona "$n" "$version"
done
nice -n 10 python3 - "$n" <<'PY'
import os,sys
from PIL import Image,ImageDraw
from pathlib import Path
n=sys.argv[1]
a=Image.new('RGB',(3840,1320),'#242529')
for i,v in enumerate(['pecho','espalda']):
 for j,k in enumerate(['antes','despues']):
    x=960*(i*2+j)
    a.paste(Image.open(Path(os.environ['TMPDIR'])/(n+'-'+k+'-'+v+'.png')),(x,40))
    ImageDraw.Draw(a).text((x+15,7),v.capitalize()+' a 2 m · '+['Antes de aligerar','Actual'][j],font_size=21)
a.save('Registro/placas-'+n+'.jpg',quality=97,subsampling=0)
PY
done
