//! Simplificar la piel una vez ajustados los párpados, con las costuras de la boca fijas.
use meshopt::{SimplifyOptions, SimplifyVertex, VertexDataAdapter};
use std::io::{self, Read, Write};

fn main() -> io::Result<()> {
    let mut entrada = io::stdin().lock();
    let mut cabecera = [0; 8];
    entrada.read_exact(&mut cabecera)?;
    let entero = |b: &[u8]| u32::from_le_bytes(b.try_into().unwrap());
    let puntos = entero(&cabecera[..4]) as usize;
    let objetivo = entero(&cabecera[4..]) as usize;
    let mut posiciones = vec![0; puntos * 12];
    entrada.read_exact(&mut posiciones)?;
    let vertices = VertexDataAdapter::new(&posiciones, 12, 0).unwrap();
    let mut bytes = vec![0; puntos * 20];
    entrada.read_exact(&mut bytes)?;
    let atributos: Vec<_> = bytes.chunks_exact(4).map(|p| f32::from_bits(entero(p))).collect();
    let mut fijos = vec![0; puntos];
    entrada.read_exact(&mut fijos)?;
    let restricciones: Vec<_> = fijos.into_iter().map(|f| match f {
        2 => SimplifyVertex::Lock,
        1 => SimplifyVertex::Priority,
        _ => SimplifyVertex::None,
    }).collect();
    let mut caras = Vec::new();
    entrada.read_to_end(&mut caras)?;
    let indices: Vec<_> = caras.chunks_exact(4).map(entero).collect();
    let reducida = meshopt::simplify_with_attributes_and_locks(
        &indices, &vertices, &atributos, &[0.20,0.20,0.20,0.35,0.35], 20,
        &restricciones, objetivo*3, 0.023, SimplifyOptions::None, None,
    );
    let salida: Vec<u8> = reducida.into_iter().flat_map(u32::to_le_bytes).collect();
    io::stdout().write_all(&salida)
}
