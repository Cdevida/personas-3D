// Cada gesto usa la misma variante aleatoria que revisa.mjs.
import './gestos.js'
const procesa=self.onmessage
self.onmessage=e=>{
  let semilla=17
  Math.random=()=> (semilla=semilla*16807%2147483647)/2147483647
  procesa(e)
}
