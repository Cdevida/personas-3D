"""Grabar la Línea UIP en su propio lienzo y encapsular VP8 a 60 Hz en WebM."""
import os,subprocess,json,struct
from pathlib import Path
d=Path('Registro/escudo')
tmp=Path(os.environ['TMPDIR'])
guion=Path('Visor/pruebas/captura.mjs').read_text().replace("new URL('../',import.meta.url)","new URL('file://'+process.cwd()+'/Visor/')")
i=guion.index("  writeFileSync(sale,Buffer.from((await pide('Page.captureScreenshot'")
guion=guion[:i]+"""
  writeFileSync('Registro/escudo/serie.json',JSON.stringify(await ev('return serieEscudo')))
  const cantidad=await ev('return trozosEscudo.length')
  for(let i=0;i<cantidad;i+=50){
    const lote=await ev('return trozosEscudo.slice('+i+','+(i+50)+').map(([k,t,d])=>{let s="";for(let j=0;j<d.length;j+=16000)s+=String.fromCharCode(...d.subarray(j,j+16000));return [k,t,btoa(s)]})')
    writeFileSync(tmpdir()+'/grupo'+i+'.json',JSON.stringify(lote))
  }
"""+guion[i:]
captura=tmp/'recoge.mjs'
captura.write_text(guion)
orden='const pelicula=true;'+Path('herramientas/linea_escudo.js').read_text()
subprocess.run(['bash','herramientas/gpu.sh','nice','-n','10','node',str(captura),str(d/'linea.jpg'),orden,'1922','1920'],check=True)
import base64
def entero(x,n=1):
    return int(x).to_bytes(max(n,(int(x).bit_length()+7)//8),'big')
def bloque(clave,*elementos):
    s=b''.join(elementos)
    n=1
    while len(s)>=(1<<(7*n))-1:n+=1
    return bytes.fromhex(clave)+entero(len(s)+(1<<(7*n)))+s
def numero(k,x):return bloque(k,entero(x))
cab=bloque('1A45DFA3',numero('4286',1),numero('42F7',1),numero('42F2',4),numero('42F3',8),bloque('4282',b'webm'),numero('4287',2),numero('4285',2))
fotos=[]
for i in range(0,1307,50):
    fotos.extend(json.loads((tmp/f'grupo{i}.json').read_text()))
assert len(fotos)==1307
info=bloque('1549A966',numero('2AD7B1',1000000),bloque('4D80',b'Taller'),bloque('5741',b'Taller'),bloque('4489',struct.pack('>d',len(fotos)*1000/60)))
pista=bloque('1654AE6B',bloque('AE',numero('D7',1),numero('73C5',1),numero('83',1),bloque('86',b'V_VP8'),numero('23E383',16666667),bloque('E0',numero('B0',1280),numero('BA',720))))
grupos=[]
for i in range(0,len(fotos),60):
    assert fotos[i][0]=='key'
    lista=[]
    for j,(k,t,v) in enumerate(fotos[i:i+60]):
        assert abs(t-(i+j)*1e6/60)<1
        lista.append(bloque('A3',struct.pack('>BhB',129,round(t/1000)-i//60*1000,128 if k=='key' else 0),base64.b64decode(v)))
    grupos.append(bloque('1F43B675',numero('E7',i//60*1000),*lista))
(d/'linea-60.webm').write_bytes(cab+bloque('18538067',info,pista,*grupos))
