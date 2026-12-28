#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
if [[ ${1:-} != --desde-mallas ]]; then
    bash ejecutar.sh cargo build --manifest-path fabrica/Cargo.toml --release --offline
    . fabrica/entorno.sh
    unset RAPIDO PEINADOS
    bash ejecutar.sh "$CARGO_TARGET_DIR/release/npcs" Salida
fi
bash peinar.sh Salida/{Ciudadana_Carmen,Policia_Lucia,Policia_Mateo,Policia_Ramon}
bash ejecutar.sh python3 fabrica/empaqueta.py Salida ../Personajes
bash ejecutar.sh python3 comprobar_personas.py
