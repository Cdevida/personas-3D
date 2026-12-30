"""Conservar la trama en glTF sin el reflejo anisótropo de las caras traseras."""
from fichero import SAL,ficha
from pathlib import Path
import struct,json
for nombre in ('cara','risa'):
    p=Path(SAL)/('control-'+nombre+'.glb')
    datos=p.read_bytes()
    n=struct.unpack_from('<I',datos,12)[0]
    g=json.loads(datos[20:20+n])
    for m in g['materials']:
        if m["name"] in ("cabeza","cuerpo"):
            m["pbrMetallicRoughness"]["roughnessFactor"]=.76
            if ficha.barba:m["pbrMetallicRoughness"]["baseColorFactor"]=[.92,.91,.86,1.]
            m.setdefault("extensions",{})["KHR_materials_specular"]=dict(specularFactor=.32)
        if m['name']=='mechon':
            m.update(alphaMode='MASK',alphaCutoff=.23,extensions={'KHR_materials_specular':dict(specularFactor=.075)})
            m.pop('emissiveTexture',None)
            m.pop('emissiveFactor',None)
            m['pbrMetallicRoughness']['roughnessFactor']=.81
    if not any('KHR_materials_anisotropy' in m.get('extensions',{}) for m in g['materials']):
        g['extensionsUsed']=[k for k in g['extensionsUsed'] if k!='KHR_materials_anisotropy']
    cab=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
    cab+=b' '*(-len(cab)%4)
    p.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(datos)-n+len(cab),len(cab),b'JSON')+cab+datos[20+n:])
