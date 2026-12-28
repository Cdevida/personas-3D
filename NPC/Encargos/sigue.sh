#!/bin/bash
# Sigue la conversación de un encargo con nuevas instrucciones: sigue.sh <carpeta> <encargo> <texto> [otra carpeta donde puede escribir]
P=$(cd "$(dirname "$0")/.." && pwd); cd "$P/$1" || exit 1; O=Registro/$2; R=Registro/$3; mkdir -p "$R"
id=$(grep -m1 -o '"thread_id":"[^"]*"' "$O/eventos.jsonl" | cut -d'"' -f4); [ -n "$id" ] || { echo "sin conversación"; exit 1; }
extra=(); [ -n "$4" ] && extra=(-c "sandbox_workspace_write.writable_roots=[\"$P/$4\"]")
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
nice -n 5 codex exec resume -c 'web_search="live"' --skip-git-repo-check --ignore-user-config -c 'sandbox_mode="workspace-write"' -c 'approval_policy="never"' "${extra[@]}" --json -o "$R/ultima-respuesta.txt" "$id" - < "$P/Encargos/$3.txt" > "$R/eventos.jsonl" 2> "$R/errores.txt"
echo "$3 termina con código $?"; tail -c 1500 "$R/ultima-respuesta.txt"
