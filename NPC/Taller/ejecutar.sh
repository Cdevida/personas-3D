#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
. fabrica/entorno.sh
export PYTHONNOUSERSITE=1
# Limitar también las bibliotecas nativas que consultan la afinidad.
exec nice -n 10 "$@"
