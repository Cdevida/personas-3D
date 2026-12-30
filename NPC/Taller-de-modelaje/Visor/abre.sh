#!/bin/bash
# Abre el visor del Taller de modelaje en el navegador. Para cerrarlo del todo: systemctl --user stop visor-modelaje
systemctl --user is-active -q visor-modelaje || systemd-run --user --quiet --collect --unit=visor-modelaje python3 "$(cd "$(dirname "$0")" && pwd)/servidor.py" 8920
for _ in 1 2 3 4 5 6 7 8 9 10; do curl -sf -o /dev/null http://127.0.0.1:8920/lista.json && break; sleep .2; done
# Con la RTX, en un Firefox aparte (perfil propio) para no tocar el que ya esté abierto. «abre.sh normal» usa el navegador de siempre.
if [ "$1" != normal ] && command -v firefox >/dev/null && [ -e /dev/nvidia0 ]; then
  d="${XDG_CACHE_HOME:-$HOME/.cache}/visor-modelaje"; mkdir -p "$d"
  __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json setsid firefox --no-remote --profile "$d" http://127.0.0.1:8920/ >/dev/null 2>&1 &
else xdg-open http://127.0.0.1:8920/ >/dev/null 2>&1; fi
