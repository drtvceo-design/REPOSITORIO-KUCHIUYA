#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONNECTORS_DIR="$ROOT_DIR/09_ENTORNO_TRABAJO_KUCHIUYAS/conectores"
PANEL_HTML="$ROOT_DIR/09_ENTORNO_TRABAJO_KUCHIUYAS/PANEL_AREA_TRABAJO_LOS_KUCHIUYAS.html"
GALERIA_HTML="$ROOT_DIR/00_GALERIA_FOTOS_Y_VIDEOS/00_ABRIR_GALERIA_VISUAL.html"
WORKSPACE_FILE="$ROOT_DIR/KUCHIUYAS_KUCHITV_MASTER_MULTICUENTA_MULTIAGENTE.code-workspace"

usage() {
  cat <<'EOF'
Uso: ./kuchiuyas_workspace.sh [comando]

Comandos disponibles ($0 API · Cortafuegos Judicial Activo · v2.8.0):
  sync      Ejecuta los 7 conectores locales (incluyendo galería SHA-256) y actualiza estado JSON
  status    Muestra el resumen de salud del area de trabajo Los Kuchiuyas
  galeria   Abre la Galería Visual Interactiva de Fotos y Videos en el navegador
  check     Valida todos los catalogos JSON (public/data/) y sintaxis PHP (public/api/)
  panel     Abre el Panel Visual del Area de Trabajo en el navegador predeterminado
  ide       Abre el Workspace Maestro en VS Code / Antigravity
  serve     Inicia servidor local de pruebas PHP en 127.0.0.1:8088
EOF
}

cmd="${1:-status}"

case "$cmd" in
  sync)
    python3 "$CONNECTORS_DIR/hub_conectores_kuchiuyas.py" --sync-all
    ;;
  status)
    python3 "$CONNECTORS_DIR/hub_conectores_kuchiuyas.py" --sync-all > /dev/null
    python3 - <<PY
import json
from pathlib import Path
st = json.loads(Path("$ROOT_DIR/09_ENTORNO_TRABAJO_KUCHIUYAS/estado_conectores_kuchiuyas.json").read_text(encoding="utf-8"))
print("=== AREA DE TRABAJO LOS KUCHIUYAS (@flow-kuchiuyas-studio · v2.8.0) ===")
print(f"Actualizado UTC : {st['updated_at_utc']}")
print(f"Cortafuegos     : {st['judicial_firewall']} | Gasto API: \${st['total_api_spend_usd']:.2f}")
print(f"Gemini Notebook : {st['workspace_cloud']['gemini_notebook_title']} ({st['workspace_cloud']['gemini_notebook_id']})")
print(f"Google Drive Hub: {st['workspace_cloud']['google_drive_hub_id']}")
print(f"Google Docs Hub : {st['workspace_cloud']['google_docs_hub_id']}")
for c in st["conectores"]:
    extra = ""
    if c["conector"] == "galeria_multimedia_acceso_rapido":
        extra = f" ({c['unique_assets_total']} activos: {c['videos_total']} videos + {c['images_total']} fotos)"
    print(f"  - [{c['status']}] {c['conector']}{extra}")
PY
    ;;
  galeria)
    open "$GALERIA_HTML"
    ;;
  check)
    for f in "$ROOT_DIR"/public/data/*.json; do
      python3 -m json.tool "$f" > /dev/null
      echo "[OK JSON] $(basename "$f")"
    done
    for p in "$ROOT_DIR"/public/api/*.php; do
      php -l "$p"
    done
    ;;
  panel)
    open "$PANEL_HTML"
    ;;
  ide)
    open "$WORKSPACE_FILE"
    ;;
  serve)
    echo "Iniciando servidor local kuchiuyas.com en 127.0.0.1:8088 (Ctrl+C para detener)..."
    php -S 127.0.0.1:8088 -t "$ROOT_DIR/public"
    ;;
  *)
    usage
    exit 1
    ;;
esac
