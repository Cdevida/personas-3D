# Cargar desde Bash antes de compilar o hacer retratos.
export PATH=$HOME/.local/bin:$PATH
TALLER=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
export LIBCLANG_PATH="$TALLER/clang/clang/native"
export BINDGEN_EXTRA_CLANG_ARGS="-I$(ls -d /usr/lib/gcc/x86_64-linux-gnu/*/include | tail -1)"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$TALLER/target}"
export PYTHONPATH="$TALLER/py"
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
export LP_NUM_THREADS=3 RAYON_NUM_THREADS=4 CARGO_BUILD_JOBS=4 OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
