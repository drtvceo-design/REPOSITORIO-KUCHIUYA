#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONNECTORS_DIR="$ROOT_DIR/09_ENTORNO_TRABAJO_KUCHIUYAS/conectores"
PLUGIN_SCRIPTS_DIR="$ROOT_DIR/plugins/flow-kuchiuyas-studio-workspace/scripts"
PANEL_HTML="$ROOT_DIR/09_ENTORNO_TRABAJO_KUCHIUYAS/PANEL_AREA_TRABAJO_LOS_KUCHIUYAS.html"
GALERIA_HTML="$ROOT_DIR/00_GALERIA_FOTOS_Y_VIDEOS/00_ABRIR_GALERIA_VISUAL.html"
WORKSPACE_FILE="$ROOT_DIR/KUCHIUYAS_KUCHITV_MASTER_MULTICUENTA_MULTIAGENTE.code-workspace"

if [ -x "$ROOT_DIR/.venv/bin/python" ]; then
  PYTHON_BIN="$ROOT_DIR/.venv/bin/python"
else
  PYTHON_BIN="$(command -v python3)"
fi

usage() {
  cat <<'EOF'
Uso: ./kuchiuyas_workspace.sh [comando]

Comandos disponibles ($0 API · Cortafuegos Judicial Activo · v2.9.2):
  sync         Ejecuta los 8 conectores locales (incluyendo Suno @drtapiavargas y galería SHA-256)
  status       Muestra el resumen de salud del área de trabajo Los Kuchiuyas
  suno         Sincroniza perfil público https://suno.com/@drtapiavargas (ELEUSIS RADIO) e inventario local
  suno-google  Ejecuta puente Suno -> Google Flow/Veo/Drive/Jukebox (pasa flags a scripts/suno_a_google_bridge.py)
  suno-auto    Ejecuta un ciclo automático idempotente Suno -> Google (acepta --bootstrap, --upload-drive, --publish-jukebox)
  suno-watch   Vigila suno_inbox, Mi unidad/SUNO y Downloads en primer plano (acepta --interval, --upload-drive)
  suno-daemon  Gestiona el LaunchAgent en segundo plano com.kuchiuyas.suno-google-sync [status|start|stop|logs]
  suno-hook    Convierte un video a formato oficial Suno Hooks (9:16, 1080x1920, 10s-4m, <=200 MB) ($0 API)
  radio        ELEUSIS RADIO Facebook Live RTMPS [status|preview|start|stop|logs]
  remote       Control Remoto Web/LAN Videos Musicales Suno (puerto 8790) [status|start|stop|open|logs|url]
  videos-suno  Abre 10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS/ en Finder
  doctor       Diagnóstico integral de .venv, librerías, herramientas, workspaces, paridad plugin, symlinks, JSON y PHP
  galeria      Abre la Galería Visual Interactiva de Fotos y Videos en el navegador
  check        Valida todos los catálogos JSON (public/data/) y sintaxis PHP (public/api/)
  panel        Abre el Panel Visual del Área de Trabajo en el navegador predeterminado
  ide          Abre el Workspace Maestro en VS Code / Antigravity
  serve        Inicia servidor local de pruebas PHP en 127.0.0.1:8088
EOF
}

cmd="${1:-status}"
if [ "$#" -gt 0 ]; then
  shift
fi

case "$cmd" in
  sync)
    "$PYTHON_BIN" "$CONNECTORS_DIR/hub_conectores_kuchiuyas.py" --sync-all
    ;;
  status)
    "$PYTHON_BIN" "$CONNECTORS_DIR/hub_conectores_kuchiuyas.py" --sync-all > /dev/null
    "$PYTHON_BIN" - <<PY
import json
from pathlib import Path
st = json.loads(Path("$ROOT_DIR/09_ENTORNO_TRABAJO_KUCHIUYAS/estado_conectores_kuchiuyas.json").read_text(encoding="utf-8"))
print(f"=== AREA DE TRABAJO LOS KUCHIUYAS (@flow-kuchiuyas-studio · v{st['version']}) ===")
print(f"Actualizado UTC : {st['updated_at_utc']}")
print(f"Cortafuegos     : {st['judicial_firewall']} | Gasto API: \${st['total_api_spend_usd']:.2f}")
print(f"Gemini Notebook : {st['workspace_cloud']['gemini_notebook_title']} ({st['workspace_cloud']['gemini_notebook_id']})")
print(f"Google Drive Hub: {st['workspace_cloud']['google_drive_hub_id']}")
print(f"Google Docs Hub : {st['workspace_cloud']['google_docs_hub_id']}")
suno = st.get("suno_studio", {})
if suno:
    print(f"Suno Principal  : {suno.get('display_name')} ({suno.get('profile_url')})")
for c in st["conectores"]:
    extra = ""
    if c["conector"] == "galeria_multimedia_acceso_rapido":
        extra = f" ({c['unique_assets_total']} activos: {c['videos_total']} videos + {c['images_total']} fotos)"
    elif c["conector"] == "suno_drtapiavargas":
        extra = f" ({c['public_clips']} clips públicos | {c['local_unique_audio']} audios locales únicos | modo={c['sync_mode']})"
    print(f"  - [{c['status']}] {c['conector']}{extra}")
PY
    ;;
  suno)
    "$PYTHON_BIN" "$CONNECTORS_DIR/conector_suno_drtapiavargas.py"
    ;;
  suno-google)
    "$PYTHON_BIN" "$ROOT_DIR/scripts/suno_a_google_bridge.py" "$@"
    ;;
  suno-auto)
    if [[ " $* " == *" --bootstrap "* ]]; then
      "$PYTHON_BIN" "$ROOT_DIR/scripts/suno_auto_pipeline.py" "$@"
    else
      "$PYTHON_BIN" "$ROOT_DIR/scripts/suno_auto_pipeline.py" --once "$@"
    fi
    ;;
  suno-watch)
    "$PYTHON_BIN" "$ROOT_DIR/scripts/suno_auto_pipeline.py" --watch "$@"
    ;;
  suno-daemon)
    PLIST="$HOME/Library/LaunchAgents/com.kuchiuyas.suno-google-sync.plist"
    LOGF="$ROOT_DIR/09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS/suno_auto_sync.log"
    sub="${1:-status}"
    case "$sub" in
      status)
        launchctl print "gui/$(id -u)/com.kuchiuyas.suno-google-sync" 2>&1 | head -n 30 || echo "LaunchAgent no cargado."
        ;;
      start)
        launchctl bootout "gui/$(id -u)/com.kuchiuyas.suno-google-sync" 2>/dev/null || true
        launchctl bootstrap "gui/$(id -u)" "$PLIST"
        echo "LaunchAgent com.kuchiuyas.suno-google-sync iniciado."
        ;;
      stop)
        launchctl bootout "gui/$(id -u)/com.kuchiuyas.suno-google-sync" 2>/dev/null || true
        echo "LaunchAgent com.kuchiuyas.suno-google-sync detenido."
        ;;
      logs)
        tail -n 60 "$LOGF" 2>/dev/null || echo "Aún no existe log en $LOGF"
        ;;
      *)
        echo "Uso: ./kuchiuyas_workspace.sh suno-daemon [status|start|stop|logs]"
        exit 1
        ;;
    esac
    ;;
  suno-hook)
    "$PYTHON_BIN" "$ROOT_DIR/scripts/preparar_suno_hook_9x16.py" "$@"
    ;;
  radio)
    sub="${1:-status}"
    case "$sub" in
      status)  "$PYTHON_BIN" "$ROOT_DIR/scripts/eleusis_radio_facebook_live.py" --status ;;
      preview) "$PYTHON_BIN" "$ROOT_DIR/scripts/eleusis_radio_facebook_live.py" --preview-mp4 ;;
      start)   "$PYTHON_BIN" "$ROOT_DIR/scripts/eleusis_radio_facebook_live.py" --start ;;
      stop)    "$PYTHON_BIN" "$ROOT_DIR/scripts/eleusis_radio_facebook_live.py" --stop ;;
      logs)    "$PYTHON_BIN" "$ROOT_DIR/scripts/eleusis_radio_facebook_live.py" --logs ;;
      *)
        echo "Uso: ./kuchiuyas_workspace.sh radio [status|preview|start|stop|logs]"
        exit 1
        ;;
    esac
    ;;
  remote)
    PLIST="$HOME/Library/LaunchAgents/com.kuchiuyas.suno-remote-control.plist"
    LOGF="$ROOT_DIR/10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS/suno_remote_control.log"
    LAN_IP="$(ipconfig getifaddr en0 2>/dev/null || ipconfig getifaddr en1 2>/dev/null || echo '127.0.0.1')"
    sub="${1:-status}"
    case "$sub" in
      status)
        launchctl print "gui/$(id -u)/com.kuchiuyas.suno-remote-control" 2>&1 | head -n 30 || echo "LaunchAgent no cargado."
        echo "Local : http://127.0.0.1:8790"
        echo "LAN   : http://${LAN_IP}:8790"
        ;;
      start)
        launchctl bootout "gui/$(id -u)/com.kuchiuyas.suno-remote-control" 2>/dev/null || true
        launchctl bootstrap "gui/$(id -u)" "$PLIST"
        echo "Control Remoto iniciado: http://127.0.0.1:8790 | LAN: http://${LAN_IP}:8790"
        ;;
      stop)
        launchctl bootout "gui/$(id -u)/com.kuchiuyas.suno-remote-control" 2>/dev/null || true
        echo "Control Remoto detenido."
        ;;
      open)
        if ! curl -sf --max-time 2 http://127.0.0.1:8790/api/ping >/dev/null 2>&1; then
          launchctl bootout "gui/$(id -u)/com.kuchiuyas.suno-remote-control" 2>/dev/null || true
          launchctl bootstrap "gui/$(id -u)" "$PLIST" 2>/dev/null || true
          sleep 1
        fi
        open "http://127.0.0.1:8790"
        echo "Abierto: http://127.0.0.1:8790 (LAN: http://${LAN_IP}:8790)"
        ;;
      url)
        echo "Local : http://127.0.0.1:8790"
        echo "LAN   : http://${LAN_IP}:8790"
        echo "Create: https://suno.com/create"
        echo "List  : https://suno.com/playlist/f5b96548-cdee-4776-b76a-9a34ff9c52e5"
        echo "Labs  : https://suno.com/labs"
        echo "Hooks : https://suno.com/me/hooks"
        echo "NewHk : https://suno.com/hooks/create"
        echo "Albums: https://suno.com/me/albums"
        echo "FBLive: https://www.facebook.com/live/producer"
        echo "Radio : https://kuchiuyas.com/radio"
        ;;
      logs)
        tail -n 60 "$LOGF" 2>/dev/null || echo "Aún no existe log en $LOGF"
        ;;
      *)
        echo "Uso: ./kuchiuyas_workspace.sh remote [status|start|stop|open|logs|url]"
        exit 1
        ;;
    esac
    ;;
  videos-suno)
    open "$ROOT_DIR/10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS"
    ;;
  doctor)
    "$PYTHON_BIN" - <<PY
import importlib, json, os, shutil, subprocess, sys
from pathlib import Path

root = Path("$ROOT_DIR")
conn_dir = Path("$CONNECTORS_DIR")
plug_dir = Path("$PLUGIN_SCRIPTS_DIR")
errors = []

print(f"=== DOCTOR KUCHIUYAS v2.9.2 ===")
print(f"[PY] {sys.executable} ({sys.version.split()[0]})")
if not (root / ".venv" / "bin" / "python").exists():
    errors.append("Falta .venv/bin/python")
if sys.version_info < (3, 12):
    errors.append(f"Se esperaba Python >= 3.12, detectado {sys.version.split()[0]}")

for mod in ["requests", "bs4", "PIL", "mutagen", "numpy", "scipy", "yaml", "dotenv", "qrcode"]:
    try:
        importlib.import_module(mod)
        print(f"  [OK LIB] {mod}")
    except Exception as e:
        errors.append(f"Falta librería {mod}: {e}")
        print(f"  [ERR LIB] {mod}: {e}")

for tool in ["ffmpeg", "ffprobe", "php", "node", "uv"]:
    p = shutil.which(tool)
    if p:
        print(f"  [OK CLI] {tool} -> {p}")
    else:
        errors.append(f"Falta herramienta CLI: {tool}")
        print(f"  [ERR CLI] {tool}")

ws_files = [p for p in root.rglob("*.code-workspace") if ".git" not in p.parts and "node_modules" not in p.parts]
print(f"[WORKSPACES] {len(ws_files)} archivos .code-workspace encontrados")
for wf in sorted(ws_files):
    try:
        data = json.loads(wf.read_text(encoding="utf-8"))
        for fld in data.get("folders", []):
            fp = Path(fld["path"])
            target = fp if fp.is_absolute() else (wf.parent / fp).resolve()
            if not target.exists():
                errors.append(f"Carpeta faltante en {wf.name}: {fld['path']}")
        print(f"  [OK WS] {wf.relative_to(root)}")
    except Exception as e:
        errors.append(f"Workspace corrupto {wf.relative_to(root)}: {e}")
        print(f"  [ERR WS] {wf.relative_to(root)}: {e}")

c_py = {p.name: p for p in conn_dir.glob("*.py")}
p_py = {p.name: p for p in plug_dir.glob("*.py")}
diffs = []
for name in sorted(set(c_py) | set(p_py)):
    if name not in c_py or name not in p_py:
        diffs.append(f"Solo en un lado: {name}")
    elif c_py[name].read_bytes() != p_py[name].read_bytes():
        diffs.append(f"Contenido difiere: {name}")
if diffs:
    errors.extend(diffs)
    for d in diffs:
        print(f"  [ERR PARIDAD] {d}")
else:
    print(f"  [OK PARIDAD] {len(c_py)} conectores idénticos entre conectores/ y plugins/.../scripts/")

broken_links = []
for dp, dns, fns in os.walk(root):
    dns[:] = [x for x in dns if x not in (".git", "node_modules", ".venv")]
    for name in dns + fns:
        full = Path(dp) / name
        if full.is_symlink() and not full.exists():
            broken_links.append(str(full.relative_to(root)))
if broken_links:
    errors.append(f"Symlinks rotos: {broken_links[:10]}")
    print(f"  [ERR SYMLINKS] {len(broken_links)} rotos")
else:
    print("  [OK SYMLINKS] 0 symlinks rotos en kuchiuyas.com")

j_ok = 0
for jf in sorted((root / "public" / "data").glob("*.json")):
    try:
        json.loads(jf.read_text(encoding="utf-8"))
        j_ok += 1
    except Exception as e:
        errors.append(f"JSON inválido {jf.name}: {e}")
print(f"  [OK JSON] {j_ok} catálogos válidos en public/data/")

php_files = sorted((root / "public" / "api").glob("*.php"))
php_ok = 0
for pf in php_files:
    r = subprocess.run(["php", "-l", str(pf)], capture_output=True, text=True)
    if r.returncode != 0:
        errors.append(f"PHP error {pf.name}: {r.stderr.strip()}")
    else:
        php_ok += 1
print(f"  [OK PHP] {php_ok}/{len(php_files)} archivos sin errores de sintaxis")

if errors:
    print(f"\nDOCTOR FALLO ({len(errors)} errores):")
    for e in errors:
        print("  -", e)
    sys.exit(1)
print("\nDOCTOR OK: 0 errores detectados.")
PY
    ;;
  galeria)
    open "$GALERIA_HTML"
    ;;
  check)
    for f in "$ROOT_DIR"/public/data/*.json; do
      "$PYTHON_BIN" -m json.tool "$f" > /dev/null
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
