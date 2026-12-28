#!/bin/bash
# Encarga una pieza a ChatGPT: lanza.sh <carpeta> <encargo> [otra carpeta donde puede escribir]
P=$(cd "$(dirname "$0")/.." && pwd); cd "$P/$1" || exit 1; R=Registro/$2; mkdir -p "$R"
e=$2; extra=()
[ -n "$3" ] && extra=(-c "sandbox_workspace_write.writable_roots=[\"$P/$3\"]")
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
nice -n 5 codex exec -c 'web_search="live"' --skip-git-repo-check --ignore-user-config -c 'sandbox_mode="workspace-write"' -c 'approval_policy="never"' "${extra[@]}" --json -o "$R/ultima-respuesta.txt" - < "$P/Encargos/$e.txt" > "$R/eventos.jsonl" 2> "$R/errores.txt"
echo "$e termina con código $?"; tail -c 1500 "$R/ultima-respuesta.txt"
