#!/usr/bin/env python3
"""Servidor Web/LAN de Acceso y Control Remoto ($0 API) para Videos Musicales Suno x Los Kuchiuyas.

Puerto por defecto: 8790 (local: http://127.0.0.1:8790, LAN Wi-Fi: http://<IP>:8790).
Cortafuegos Judicial: ACTIVE_ZERO_MIX. Cero rutas de borrado destructivo.
"""
from __future__ import annotations

import argparse
import io
import json
import mimetypes
import os
import re
import socket
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

try:
    import qrcode
except ImportError:
    qrcode = None

REPO_ROOT = Path(__file__).resolve().parents[1]
MV_DIR = REPO_ROOT / "10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS"
UPLOAD_DIR = MV_DIR / "01_SUBIR_MUSICA_SUNO"
LYRICS_DIR = MV_DIR / "02_LETRAS_Y_PROMPTS_SUNO"
MASTERS_DIR = MV_DIR / "03_MASTERS_AUDIO_Y_CUES_FLOW"
CLIPS_DIR = MV_DIR / "04_CLIPS_VIDEO_INTERPRETADOS_KUCHIUYAS"
FINALS_DIR = MV_DIR / "05_VIDEOS_MUSICALES_FINALES"
PLAYLIST_DIR = MV_DIR / "06_PLAYLIST_KUCHI_TV_SUNO"
HOOKS_DIR = MV_DIR / "07_SUNO_HOOKS_9x16"
RADIO_ROOT_DIR = MV_DIR / "08_ELEUSIS_RADIO_FACEBOOK"
RADIO_DIR = RADIO_ROOT_DIR / "01_ROTACION_RADIO"
PLAYLIST_JSON = PLAYLIST_DIR / "playlist_kuchi_tv_suno.json"
GENRE_PLAYLISTS_JSON = PLAYLIST_DIR / "listas_por_genero.json"
SUNO_CONFIG_PATH = (
    REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "02_INSTRUMENTOS_Y_PARTITURAS" / "suno_config.json"
)
GALERIA_HTML = REPO_ROOT / "00_GALERIA_FOTOS_Y_VIDEOS" / "00_ABRIR_GALERIA_VISUAL.html"
PANEL_HTML = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "PANEL_AREA_TRABAJO_LOS_KUCHIUYAS.html"
HUB_CONNECTORS = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "conectores" / "hub_conectores_kuchiuyas.py"
SUNO_CONNECTOR = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "conectores" / "conector_suno_drtapiavargas.py"
AUTO_PIPELINE = REPO_ROOT / "scripts" / "suno_auto_pipeline.py"
PYTHON_BIN = str(REPO_ROOT / ".venv" / "bin" / "python")
if not Path(PYTHON_BIN).exists():
    PYTHON_BIN = sys.executable

sys.path.insert(0, str(REPO_ROOT / "scripts"))
import suno_a_google_bridge as bridge  # noqa: E402
import preparar_suno_hook_9x16 as hook_conv  # noqa: E402
import eleusis_radio_facebook_live as eleusis_radio  # noqa: E402

CREATE_URL = "https://suno.com/create"
LABS_URL = "https://suno.com/labs"
HOOKS_URL = "https://suno.com/me/hooks"
HOOKS_CREATE_URL = "https://suno.com/hooks/create"
ALBUMS_URL = "https://suno.com/me/albums"
FB_PAGE_URL = "https://www.facebook.com/kuchiuya/"
FB_LIVE_PRODUCER_URL = "https://www.facebook.com/live/producer"
WEB_RADIO_URL = "https://kuchiuyas.com/radio"
PLAYLIST_URL = "https://suno.com/playlist/f5b96548-cdee-4776-b76a-9a34ff9c52e5"
PROFILE_URL = "https://suno.com/@drtapiavargas"
FLOW_URL = "https://flow.google.com/project/c50f2548-f458-4bac-9765-2318764fe94f"
NOTEBOOK_COMPOSITOR_URL = "https://notebook.google.com/notebook/75f9d976-09a9-4274-a13a-b610041ca6fb"

AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".flac", ".ogg"}
VIDEO_EXTS = {".mp4", ".mov", ".webm"}
ALLOWED_BY_TARGET = {
    "music": (UPLOAD_DIR, AUDIO_EXTS),
    "clips": (CLIPS_DIR, VIDEO_EXTS | AUDIO_EXTS | {".png", ".jpg", ".jpeg", ".webp"}),
    "finals": (FINALS_DIR, VIDEO_EXTS),
    "hooks": (HOOKS_DIR, VIDEO_EXTS),
    "radio": (RADIO_DIR, AUDIO_EXTS),
}
MAX_UPLOAD_BYTES = 500 * 1024 * 1024  # 500 MB
JUDICIAL_BLOCK_TERMS = (
    "sirej",
    "nurej",
    "cud",
    "memorial",
    "decreto",
    "expediente",
    "auto ",
    "auto_",
    "auto-",
    "juzgado",
    "sentencia",
    "magistratura",
    "carla_loayza",
    "banco_ganadero",
)

SYNC_PLIST = Path.home() / "Library" / "LaunchAgents" / "com.kuchiuyas.suno-google-sync.plist"
SYNC_LABEL = f"gui/{os.getuid()}/com.kuchiuyas.suno-google-sync"


def _is_judicial_blocked(text: str) -> bool:
    low = text.lower()
    return any(term in low for term in JUDICIAL_BLOCK_TERMS)


def _get_lan_ip() -> str:
    for iface in ("en0", "en1"):
        try:
            r = subprocess.run(
                ["ipconfig", "getifaddr", iface],
                capture_output=True,
                text=True,
                timeout=3,
            )
            ip = r.stdout.strip()
            if r.returncode == 0 and re.match(r"^\d+\.\d+\.\d+\.\d+$", ip):
                return ip
        except Exception:
            pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def _safe_filename(raw_name: str) -> str:
    decoded = unquote(raw_name or "").strip()
    base = Path(decoded).name
    base = re.sub(r"[\x00-\x1f\x7f/\\]+", "_", base).strip(" .")
    return base


def _load_suno_config() -> dict[str, Any]:
    if SUNO_CONFIG_PATH.exists():
        try:
            return json.loads(SUNO_CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def _list_files(directory: Path, exts: set[str] | None = None, recursive: bool = False) -> list[dict[str, Any]]:
    if not directory.exists():
        return []
    iterator = sorted(directory.rglob("*")) if recursive else sorted(directory.iterdir())
    out: list[dict[str, Any]] = []
    for p in iterator:
        if not p.is_file():
            continue
        if p.name.startswith(".") or p.name.startswith("Icon"):
            continue
        if exts is not None and p.suffix.lower() not in exts:
            continue
        if p.name == "README.md" and directory in (UPLOAD_DIR,):
            continue
        try:
            st = p.stat()
            rel = p.relative_to(MV_DIR).as_posix()
            out.append(
                {
                    "name": p.name,
                    "rel_path": rel,
                    "url": f"/files/{rel}",
                    "ext": p.suffix.lower(),
                    "size_mb": round(st.st_size / (1024 * 1024), 2),
                    "mtime": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M"),
                }
            )
        except OSError:
            continue
    return out


def _daemon_status() -> dict[str, Any]:
    try:
        r = subprocess.run(
            ["launchctl", "print", SYNC_LABEL],
            capture_output=True,
            text=True,
            timeout=5,
        )
        running = r.returncode == 0
        state_m = re.search(r"state = ([^\n]+)", r.stdout)
        return {
            "label": "com.kuchiuyas.suno-google-sync",
            "loaded": running,
            "state": state_m.group(1).strip() if state_m else ("loaded" if running else "stopped"),
        }
    except Exception as exc:
        return {"label": "com.kuchiuyas.suno-google-sync", "loaded": False, "state": str(exc)}


def _build_status(port: int) -> dict[str, Any]:
    lan_ip = _get_lan_ip()
    cfg = _load_suno_config()
    presets = []
    for k, v in (cfg.get("suno_v5_presets") or {}).items():
        if isinstance(v, dict):
            presets.append(
                {
                    "id": k,
                    "label": v.get("label", k),
                    "bpm": v.get("bpm", ""),
                    "key": v.get("key", ""),
                    "style_prompt": v.get("style_prompt", ""),
                    "exclude_styles": v.get("exclude_styles", ""),
                    "paired_flow_style": v.get("paired_flow_style", ""),
                }
            )

    playlist_data: dict[str, Any] = {
        "playlist": {
            "id": "f5b96548-cdee-4776-b76a-9a34ff9c52e5",
            "name": "kuchi tv",
            "url": PLAYLIST_URL,
            "clips": [],
        },
        "sync_mode": "pending",
    }
    if PLAYLIST_JSON.exists():
        try:
            playlist_data = json.loads(PLAYLIST_JSON.read_text(encoding="utf-8"))
        except Exception:
            pass

    genre_playlists: list[dict[str, Any]] = []
    if GENRE_PLAYLISTS_JSON.exists():
        try:
            gp_data = json.loads(GENRE_PLAYLISTS_JSON.read_text(encoding="utf-8"))
            genre_playlists = list(gp_data.get("playlists") or [])
        except Exception:
            pass

    return {
        "ok": True,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "cost_usd": 0.0,
        "judicial_firewall": "ACTIVE_ZERO_MIX",
        "local_url": f"http://127.0.0.1:{port}",
        "lan_ip": lan_ip,
        "lan_url": f"http://{lan_ip}:{port}",
        "links": {
            "suno_create": CREATE_URL,
            "suno_labs": LABS_URL,
            "suno_hooks": HOOKS_URL,
            "suno_hooks_create": HOOKS_CREATE_URL,
            "suno_albums": ALBUMS_URL,
            "suno_playlist_kuchi_tv": PLAYLIST_URL,
            "suno_profile": PROFILE_URL,
            "facebook_page": FB_PAGE_URL,
            "facebook_live_producer": FB_LIVE_PRODUCER_URL,
            "web_radio": WEB_RADIO_URL,
            "vip_music_web": "https://kuchiuyas.com/vip-musica",
            "google_flow": FLOW_URL,
            "notebook_compositor": NOTEBOOK_COMPOSITOR_URL,
        },
        "daemon_sync": _daemon_status(),
        "radio": eleusis_radio.get_status(),
        "playlist_kuchi_tv": playlist_data,
        "genre_playlists": genre_playlists,
        "music_uploads": _list_files(UPLOAD_DIR, AUDIO_EXTS),
        "lyrics": _list_files(LYRICS_DIR, {".md", ".txt"}),
        "masters": _list_files(MASTERS_DIR, AUDIO_EXTS | {".md"}, recursive=True),
        "clips": _list_files(CLIPS_DIR, VIDEO_EXTS | AUDIO_EXTS | {".png", ".jpg", ".jpeg", ".webp"}),
        "finals": _list_files(FINALS_DIR, VIDEO_EXTS),
        "hooks": _list_files(HOOKS_DIR, VIDEO_EXTS),
        "presets": presets,
    }


def _master_audio_file(filename: str, title: str | None = None) -> dict[str, Any]:
    safe = _safe_filename(filename)
    if not safe or _is_judicial_blocked(safe):
        raise PermissionError("Archivo bloqueado por cortafuegos judicial ACTIVE_ZERO_MIX.")
    src = (UPLOAD_DIR / safe).resolve()
    if not src.is_relative_to(UPLOAD_DIR.resolve()) or not src.is_file():
        raise FileNotFoundError(f"No se encontró en 01_SUBIR_MUSICA_SUNO: {safe}")
    bridge.check_firewall(src)
    final_title = (title or re.sub(r"[_\-]+", " ", src.stem).strip() or "Suno Track")[:90]
    slug = bridge.slugify(final_title)
    out_dir = MASTERS_DIR / slug
    info = bridge.probe_audio(src)
    wav_out, mp3_out, m4a_out = bridge.run_ffmpeg_masters(src, out_dir, slug, final_title)
    cue_md = bridge.build_cue_sheet(
        title=final_title,
        slug=slug,
        source_name=src.name,
        bpm="Variable BPM",
        duration_sec=info["duration_sec"],
        wav_name=wav_out.name,
        mp3_name=mp3_out.name,
        m4a_name=m4a_out.name,
        music_video_mode=True,
    )
    cue_path = out_dir / f"{slug}_GOOGLE_FLOW_VIDEO_CUES.md"
    cue_path.write_text(cue_md, encoding="utf-8")
    return {
        "ok": True,
        "title": final_title,
        "slug": slug,
        "duration": info["duration"],
        "outputs": [
            wav_out.relative_to(MV_DIR).as_posix(),
            mp3_out.relative_to(MV_DIR).as_posix(),
            m4a_out.relative_to(MV_DIR).as_posix(),
            cue_path.relative_to(MV_DIR).as_posix(),
        ],
    }


def _parse_lyric_sections(text: str) -> dict[str, str]:
    def _extract_block(header_pat: str) -> str:
        m = re.search(rf"##\s*{header_pat}.*?\n(.*?)(?=\n##\s|\Z)", text, re.S | re.I)
        return m.group(1).strip() if m else ""

    title = ""
    t_sec = _extract_block(r"1\.\s*Title")
    if t_sec:
        tm = re.search(r"`([^`]+)`", t_sec)
        title = tm.group(1).strip() if tm else t_sec.splitlines()[0].strip(" `*")

    style_sec = _extract_block(r"2\.\s*Style")
    style_blocks = re.findall(r"```(?:text)?\n(.*?)```", style_sec, re.S)
    style_ext = style_blocks[0].strip() if len(style_blocks) >= 1 else style_sec.strip()
    style_cmp = style_blocks[1].strip() if len(style_blocks) >= 2 else ""

    excl_sec = _extract_block(r"3\.\s*Exclude")
    em = re.search(r"```(?:text)?\n(.*?)```", excl_sec, re.S)
    exclude = em.group(1).strip() if em else excl_sec.strip()

    lyr_sec = _extract_block(r"4\.\s*Lyrics")
    lm = re.search(r"```(?:text)?\n(.*?)```", lyr_sec, re.S)
    lyrics = lm.group(1).strip() if lm else lyr_sec.strip()

    dir_sec = _extract_block(r"5\.\s*Direcci")
    dm = re.search(r"```(?:text)?\n(.*?)```", dir_sec, re.S)
    flow_prompt = dm.group(1).strip() if dm else ""

    return {
        "title": title,
        "style_extended": style_ext,
        "style_compact": style_cmp,
        "exclude": exclude,
        "lyrics": lyrics,
        "flow_prompt": flow_prompt,
        "raw": text,
    }


def _make_html() -> str:
    return r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Control Remoto · Videos Musicales Suno × Los Kuchiuyas</title>
<style>
:root{
  --bg:#0B080D; --card:#140F19; --card2:#1B1422; --border:rgba(242,184,75,.28);
  --oro:#F2B84B; --oro2:#C98B20; --txt:#F8F1E4; --muted:#B7A8C2;
  --ok:#2ED19E; --red:#A8202A; --warn:#F59E0B;
}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(circle at top,#24152f 0%,#0B080D 56%);color:var(--txt);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;line-height:1.45;padding:16px}
.container{max-width:1280px;margin:0 auto}
.header{display:grid;grid-template-columns:1fr auto;gap:18px;align-items:center;background:var(--card);border:1px solid var(--border);border-radius:18px;padding:18px 22px;box-shadow:0 16px 48px rgba(0,0,0,.5)}
@media(max-width:740px){.header{grid-template-columns:1fr;text-align:center}.qr-box{margin:0 auto}}
h1{margin:0 0 6px;color:var(--oro);font-size:1.45rem;letter-spacing:.2px}
.sub{color:var(--muted);font-size:.9rem;margin:0}
.badges{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.badge{font-size:.76rem;padding:4px 10px;border-radius:999px;background:rgba(242,184,75,.12);border:1px solid var(--border);color:var(--oro)}
.badge.ok{background:rgba(46,209,158,.12);border-color:rgba(46,209,158,.4);color:var(--ok)}
.qr-box{text-align:center;background:#fff;color:#0B080D;padding:8px;border-radius:12px;width:136px}
.qr-box img{width:120px;height:120px;display:block}
.qr-box small{font-size:.68rem;font-weight:700;word-break:break-all;display:block;margin-top:4px}
.bar{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
.btn,a.btn{cursor:pointer;display:inline-flex;align-items:center;gap:6px;text-decoration:none;font-size:.86rem;font-weight:600;padding:10px 14px;border-radius:11px;border:1px solid var(--border);background:var(--card2);color:var(--txt);transition:.16s}
.btn:hover,a.btn:hover{border-color:var(--oro);background:rgba(242,184,75,.15);transform:translateY(-1px)}
.btn.primary,a.btn.primary{background:linear-gradient(135deg,var(--oro),var(--oro2));color:#0B080D;border:none}
.btn.ok{border-color:rgba(46,209,158,.45);color:var(--ok)}
.btn.danger{border-color:rgba(168,32,42,.55);color:#f39ca3}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(350px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:16px}
.card h2{margin:0 0 10px;color:var(--oro);font-size:1.05rem;display:flex;align-items:center;justify-content:space-between;gap:8px}
.card h3{margin:12px 0 6px;color:var(--txt);font-size:.9rem}
.drop{border:2px dashed rgba(242,184,75,.42);border-radius:12px;padding:18px;text-align:center;background:rgba(255,255,255,.02);cursor:pointer;transition:.16s}
.drop.over{background:rgba(242,184,75,.14);border-color:var(--oro)}
label{display:block;font-size:.8rem;color:var(--muted);margin:8px 0 4px}
input[type=text],select,textarea{width:100%;background:#0F0A14;border:1px solid rgba(242,184,75,.28);color:var(--txt);border-radius:10px;padding:9px 11px;font-size:.88rem;font-family:inherit}
textarea{min-height:110px;resize:vertical}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:10px}
.item{border:1px solid rgba(255,255,255,.08);background:rgba(255,255,255,.025);border-radius:11px;padding:10px;margin-bottom:8px}
.item-top{display:flex;justify-content:space-between;gap:8px;align-items:center;flex-wrap:wrap}
.item strong{font-size:.9rem}
.meta{font-size:.76rem;color:var(--muted)}
audio,video{width:100%;margin-top:8px;border-radius:8px;max-height:240px;background:#000}
pre.log{background:#09060B;border:1px solid rgba(242,184,75,.22);border-radius:12px;padding:12px;color:var(--ok);font-size:.78rem;max-height:220px;overflow:auto;white-space:pre-wrap;margin:8px 0 0}
.pill-list{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.pill{cursor:pointer;padding:6px 10px;border-radius:9px;font-size:.78rem;background:rgba(46,209,158,.1);border:1px solid rgba(46,209,158,.38);color:var(--ok)}
.pill:hover{background:rgba(46,209,158,.2)}
.copy-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:6px;margin-top:8px}
.toast{position:fixed;bottom:18px;right:18px;background:var(--oro);color:#0B080D;padding:10px 16px;border-radius:11px;font-weight:700;font-size:.86rem;opacity:0;pointer-events:none;transition:.2s;z-index:99}
.toast.show{opacity:1}
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <div>
      <h1>🎛️ Control Remoto · Videos Musicales Suno × Los Kuchiuyas</h1>
      <p class="sub">Letras y música libres creadas en Suno AI; videoclips 35mm interpretados por personajes Kuchiuyas.</p>
      <div class="badges">
        <span class="badge ok">● Online · $0.00 API</span>
        <span class="badge">Cortafuegos: ACTIVE_ZERO_MIX</span>
        <span class="badge" id="badgeDaemon">Daemon: ...</span>
        <span class="badge" id="badgeLan">LAN: ...</span>
      </div>
    </div>
    <div class="qr-box">
      <img src="/api/qr.png" alt="QR Control Remoto LAN">
      <small id="qrUrl">Wi-Fi LAN</small>
    </div>
  </div>

  <div class="bar">
    <a class="btn primary" href="https://suno.com/create" target="_blank" rel="noopener">✨ Crear en Suno</a>
    <a class="btn" href="https://suno.com/playlist/f5b96548-cdee-4776-b76a-9a34ff9c52e5" target="_blank" rel="noopener">📀 Playlist kuchi tv</a>
    <a class="btn" href="https://suno.com/labs" target="_blank" rel="noopener">🧪 Suno Labs</a>
    <a class="btn" href="https://suno.com/me/hooks" target="_blank" rel="noopener">📱 Mis Hooks</a>
    <a class="btn ok" href="https://suno.com/hooks/create" target="_blank" rel="noopener">➕ Crear Hook 9:16</a>
    <a class="btn" href="https://suno.com/me/albums" target="_blank" rel="noopener">💿 Mis Álbumes Suno</a>
    <a class="btn danger" href="https://www.facebook.com/live/producer" target="_blank" rel="noopener">📡 Facebook Live Producer</a>
    <a class="btn" href="https://suno.com/@drtapiavargas" target="_blank" rel="noopener">📻 @drtapiavargas</a>
    <a class="btn" href="https://flow.google.com/project/c50f2548-f458-4bac-9765-2318764fe94f" target="_blank" rel="noopener">🎬 Flow ULTRA</a>
    <a class="btn" href="https://notebook.google.com/notebook/75f9d976-09a9-4274-a13a-b610041ca6fb" target="_blank" rel="noopener">📓 Notebook Compositor</a>
  </div>

  <div class="bar">
    <button class="btn" onclick="doAction('open_suno_create')">🖥️ Abrir Suno Create en Mac</button>
    <button class="btn" onclick="doAction('open_suno_playlist')">🖥️ Abrir Playlist en Mac</button>
    <button class="btn" onclick="doAction('open_suno_labs')">🧪 Abrir Labs en Mac</button>
    <button class="btn" onclick="doAction('open_suno_hooks')">📱 Abrir Hooks en Mac</button>
    <button class="btn" onclick="doAction('open_hooks_folder')">📂 Carpeta Hooks 9:16</button>
    <button class="btn" onclick="doAction('open_suno_albums')">💿 Abrir Álbumes en Mac</button>
    <button class="btn" onclick="doAction('open_fb_live_producer')">📡 Live Producer Mac</button>
    <button class="btn" onclick="doAction('open_radio_folder')">📂 Carpeta Radio</button>
    <button class="btn" onclick="doAction('open_folder')">📂 Abrir Carpeta en Finder</button>
    <button class="btn" onclick="doAction('open_galeria')">🖼️ Abrir Galería Visual</button>
    <button class="btn ok" onclick="doAction('sync_playlist')">🔄 Sync Playlist Suno</button>
    <button class="btn ok" onclick="doAction('process_inbox')">⚡ Masterizar Bandeja ($0)</button>
    <button class="btn" onclick="doAction('sync_all')">🧩 Sync 8 Conectores</button>
    <button class="btn" onclick="doAction('daemon_start')">▶️ Iniciar Daemon</button>
    <button class="btn danger" onclick="doAction('daemon_stop')">⏹ Detener Daemon</button>
  </div>

  <div class="grid">
    <!-- Modulo 1: Subir archivos -->
    <div class="card">
      <h2>📤 Subir Música / Clips / Videoclips</h2>
      <label for="uploadTarget">Carpeta destino en Mac</label>
      <select id="uploadTarget">
        <option value="music">01_SUBIR_MUSICA_SUNO (Audios .mp3/.wav/.m4a/.flac/.ogg)</option>
        <option value="clips">04_CLIPS_VIDEO_INTERPRETADOS_KUCHIUYAS (Clips Flow/Veo)</option>
        <option value="finals">05_VIDEOS_MUSICALES_FINALES (Masters .mp4/.mov)</option>
        <option value="hooks">07_SUNO_HOOKS_9x16 (Videos verticales 9:16 listos para Suno Hooks)</option>
        <option value="radio">08_ELEUSIS_RADIO_FACEBOOK/01_ROTACION_RADIO (Pistas para Radio 24/7)</option>
      </select>
      <label style="display:flex;align-items:center;gap:8px;margin-top:10px;color:var(--txt);cursor:pointer">
        <input type="checkbox" id="autoMaster" checked> Auto-masterizar (-14 LUFS + Cues 8 s Kuchiuyas) al subir audio
      </label>
      <div class="drop" id="dropZone" onclick="document.getElementById('fileInput').click()">
        <strong>Arrastra archivos aquí o toca para elegir</strong>
        <div class="meta">Compatible con Mac, iPad y Celular (hasta 500 MB)</div>
        <input id="fileInput" type="file" multiple style="display:none" onchange="uploadFiles(this.files)">
      </div>
      <div id="uploadProgress" class="meta" style="margin-top:8px"></div>
    </div>

    <!-- Modulo 2: Compositor y 3 Hits Bailables -->
    <div class="card">
      <h2>✍️ Hits Bailables y Compositor Suno <span class="meta">Ruta A/B/C/D</span></h2>
      <div class="meta">Toca un hit precargado para copiar sus bloques en 1 clic a <b>suno.com/create</b>:</div>
      <div class="pill-list" id="lyricPills"></div>
      <div id="selectedLyricBox" style="display:none;margin-top:8px;background:#0F0A14;border:1px solid var(--border);border-radius:10px;padding:10px">
        <strong id="selTitle" style="color:var(--oro)"></strong>
        <div class="copy-grid">
          <button class="btn" onclick="copyField('title')">📋 Title</button>
          <button class="btn" onclick="copyField('style_extended')">📋 Style Ext.</button>
          <button class="btn" onclick="copyField('style_compact')">📋 Style Corto</button>
          <button class="btn" onclick="copyField('exclude')">📋 Exclude</button>
          <button class="btn primary" onclick="copyField('lyrics')">📋 Lyrics</button>
          <button class="btn ok" onclick="copyField('flow_prompt')">🎬 Prompt Flow</button>
        </div>
      </div>
      <h3>Guardar nueva letra libre + prompt</h3>
      <label for="presetSelect">Preset estilístico (suno_config.json)</label>
      <select id="presetSelect" onchange="applyPreset()"></select>
      <label for="lyTitle">Título de la canción</label>
      <input type="text" id="lyTitle" placeholder="Ej. Noche de Oro y Fuego">
      <label for="lyStyle">Style of Music (puedes editar libremente)</label>
      <textarea id="lyStyle" style="min-height:64px" placeholder="BPM, tonalidad, instrumentos, voz..."></textarea>
      <label for="lyExclude">Exclude Styles</label>
      <input type="text" id="lyExclude" value="muddy distortion wall, mumble vocals, lo-fi hiss, clipping, robotic autotune">
      <label for="lyBody">Letra libre (distinta al lore Kuchiuya)</label>
      <textarea id="lyBody" placeholder="[Verse 1]&#10;...&#10;[Chorus]&#10;..."></textarea>
      <label for="lyCast">Personajes Kuchiuyas y escenario 35mm</label>
      <input type="text" id="lyCast" placeholder="Vocalista Kuchiuya + trompetistas en escenario oro/obsidiana">
      <div class="row">
        <button class="btn primary" onclick="saveLyric()">💾 Guardar en 02_LETRAS</button>
        <button class="btn ok" onclick="copyAllAndOpenSuno()">🚀 Copiar Todo y Abrir Suno</button>
      </div>
    </div>
  </div>

  <!-- Modulo 3: Playlist + Biblioteca -->
  <div class="grid" style="margin-top:14px">
    <div class="card">
      <h2>📀 Playlist Suno <code>kuchi tv</code> <span class="meta" id="plMeta"></span></h2>
      <div id="genrePlaylistsBar" class="pill-list" style="margin-bottom:10px"></div>
      <div id="playlistBox"></div>
    </div>
    <div class="card">
      <h2>🎧 Audios Subidos (<code>01_SUBIR_MUSICA_SUNO</code>)</h2>
      <div id="musicBox"></div>
    </div>
  </div>

  <div class="grid" style="margin-top:14px">
    <div class="card">
      <h2>🎬 Clips Kuchiuyas (<code>04_</code>) y Finales (<code>05_</code>)</h2>
      <div id="videosBox"></div>
    </div>
    <div class="card">
      <h2>🎚️ Masters y Cues Flow (<code>03_MASTERS</code>)</h2>
      <div id="mastersBox"></div>
    </div>
  </div>

  <div class="grid" style="margin-top:14px">
    <div class="card">
      <h2>📱 Suno Hooks 9:16 (<code>07_SUNO_HOOKS_9x16</code>) <a class="btn ok" style="padding:5px 10px;font-size:.76rem" href="https://suno.com/hooks/create" target="_blank" rel="noopener">Subir en Suno ↗</a></h2>
      <div class="meta" style="margin-bottom:8px">Límite oficial Suno Hooks: <b>9:16 (1080×1920) · 10 s – 4 min · ≤ 200 MB</b></div>
      <div id="hooksBox"></div>
    </div>
    <div class="card">
      <h2>🧪 Suno Labs (<code>@drtapiavargas</code> · Pro) <a class="btn" style="padding:5px 10px;font-size:.76rem" href="https://suno.com/labs" target="_blank" rel="noopener">Abrir Labs ↗</a></h2>
      <div class="item"><div class="meta"><b>Genre Wheel:</b> ruleta para descubrir géneros y referencias musicales.</div></div>
      <div class="item"><div class="meta"><b>Listen and Rank:</b> escucha y evalúa pistas para ganar créditos extra en Suno.</div></div>
      <div class="item"><div class="meta"><b>MILO-1080 (PREVIEW):</b> secuenciador de 16 pistas MIDI y sintetizador generativo.</div></div>
      <div class="item"><div class="meta"><b>Blue Days (PREVIEW):</b> experiencia interactiva de escucha.</div></div>
    </div>
  </div>

  <div class="card" style="margin-top:14px">
    <h2>📻 ELEUSIS RADIO · Estación Facebook Live (<code>RTMPS</code>) <span class="badge" id="radioStateBadge">EN ESPERA</span></h2>
    <div class="meta">Página destino: <a style="color:var(--oro)" href="https://www.facebook.com/kuchiuya/" target="_blank" rel="noopener">facebook.com/kuchiuya/</a> · Estación web: <code>kuchiuyas.com/radio</code> · Álbumes Suno: <a style="color:var(--oro)" href="https://suno.com/me/albums" target="_blank" rel="noopener">suno.com/me/albums</a></div>
    <div class="meta" id="radioMeta" style="margin-top:6px">Cargando estado de rotación...</div>
    <div class="grid" style="margin-top:10px">
      <div>
        <label for="fbStreamKey">Facebook Stream Key (se guarda solo en <code>~/.config/kuchiuyas/facebook_live.env</code>, chmod 600)</label>
        <input type="password" id="fbStreamKey" placeholder="Pega aquí tu clave de https://www.facebook.com/live/producer" style="width:100%;background:#0F0A14;border:1px solid rgba(242,184,75,.28);color:var(--txt);border-radius:10px;padding:9px 11px;font-size:.88rem">
        <div class="row">
          <button class="btn" onclick="saveRadioKey()">🔐 Guardar Clave Segura</button>
          <a class="btn" href="https://www.facebook.com/live/producer" target="_blank" rel="noopener">📡 Abrir Live Producer</a>
          <a class="btn" href="https://suno.com/me/albums" target="_blank" rel="noopener">💿 Abrir Álbumes Suno</a>
        </div>
        <div class="row">
          <button class="btn ok" onclick="radioPreview()">🎬 Generar Preview 12s</button>
          <button class="btn primary" onclick="radioStart()">🔴 SALIR EN VIVO (Facebook Live)</button>
          <button class="btn danger" onclick="radioStop()">⏹ Detener Radio</button>
        </div>
      </div>
      <div id="radioPreviewBox"><div class="item"><div class="meta">Pulsa «Generar Preview 12s» para ver la cabina HD 1280×720 con ecualizador antes de transmitir.</div></div></div>
    </div>
  </div>

  <div class="card" style="margin-top:14px">
    <h2>🖥️ Consola Remota Mac <span class="meta">Respuesta en vivo</span></h2>
    <pre class="log" id="consoleLog">Listo. Control remoto conectado en $0.00 API.</pre>
  </div>
</div>
<div class="toast" id="toast">Copiado</div>

<script>
let STATE = null;
let SELECTED_LYRIC = null;

function toast(msg){
  const t = document.getElementById('toast');
  t.textContent = msg; t.classList.add('show');
  setTimeout(()=>t.classList.remove('show'), 2200);
}
function log(obj){
  const el = document.getElementById('consoleLog');
  const txt = typeof obj === 'string' ? obj : JSON.stringify(obj, null, 2);
  el.textContent = '[' + new Date().toLocaleTimeString() + '] ' + txt + '\n\n' + el.textContent.slice(0, 6000);
}
function esc(s){
  return String(s||'').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}

async function refresh(){
  const r = await fetch('/api/status');
  STATE = await r.json();
  document.getElementById('badgeLan').textContent = 'LAN: ' + STATE.lan_url;
  document.getElementById('qrUrl').textContent = STATE.lan_url;
  document.getElementById('badgeDaemon').textContent = 'Daemon: ' + (STATE.daemon_sync.loaded ? 'ACTIVO' : 'DETENIDO');

  // Radio state
  const rad = STATE.radio || {};
  const rb = document.getElementById('radioStateBadge');
  rb.textContent = rad.running ? '● EN VIVO (PID '+rad.pid+')' : 'EN ESPERA';
  rb.className = 'badge' + (rad.running ? ' ok' : '');
  document.getElementById('radioMeta').textContent = `Pistas en rotación: ${rad.tracks_count || 0} · Stream Key configurada: ${rad.stream_key_configured ? 'SÍ (chmod 600)' : 'NO'}`;
  const rpv = document.getElementById('radioPreviewBox');
  if(rad.preview_exists){
    rpv.innerHTML = `<div class="item"><div class="meta">Vista previa local 720p (sin transmitir):</div><video controls preload="none" src="/files/${esc(rad.preview_rel_path)}"></video></div>`;
  }

  // Presets dropdown (preserve selection)
  const sel = document.getElementById('presetSelect');
  const prev = sel.value;
  if(!sel.options.length){
    const opt0 = document.createElement('option'); opt0.value=''; opt0.textContent='— Elegir preset o escribir libre —';
    sel.appendChild(opt0);
    for(const p of STATE.presets){
      const o = document.createElement('option');
      o.value = p.id; o.textContent = p.label + (p.bpm ? ' ('+p.bpm+')' : '');
      sel.appendChild(o);
    }
    if(prev) sel.value = prev;
  }

  // Lyric pills
  const pills = document.getElementById('lyricPills');
  pills.innerHTML = '';
  for(const l of STATE.lyrics){
    if(l.name.startsWith('00_')) continue;
    const b = document.createElement('button');
    b.className = 'pill';
    b.textContent = l.name.replace(/\.md$|\.txt$/i,'').replace(/_/g,' ');
    b.onclick = () => loadLyric(l.name);
    pills.appendChild(b);
  }

  // Genre playlists chips (G1-G6)
  const gbar = document.getElementById('genrePlaylistsBar');
  gbar.innerHTML = (STATE.genre_playlists || []).map(g =>
    `<a class="pill" style="text-decoration:none" href="${esc(g.url)}" target="_blank" rel="noopener">${esc(g.code)}: ${esc(g.name)} (${g.unique_songs_count})</a>`
  ).join('');

  // Playlist
  const pl = (STATE.playlist_kuchi_tv || {}).playlist || {};
  const clips = pl.clips || [];
  document.getElementById('plMeta').textContent = clips.length + ' clips · ' + ((STATE.playlist_kuchi_tv||{}).sync_mode || '');
  const pbox = document.getElementById('playlistBox');
  if(!clips.length){
    pbox.innerHTML = '<div class="item"><div class="meta">La playlist <b>kuchi tv</b> aún no tiene canciones públicas. Crea un hit desde los botones de arriba y agrégalo en <a style="color:var(--oro)" href="https://suno.com/playlist/f5b96548-cdee-4776-b76a-9a34ff9c52e5" target="_blank">suno.com/playlist</a>.</div></div>';
  } else {
    pbox.innerHTML = clips.map(c => `
      <div class="item">
        <div class="item-top">
          <strong><a style="color:var(--oro);text-decoration:none" href="${esc(c.song_url)}" target="_blank">${esc(c.title)}</a></strong>
          <span class="meta">${esc(c.duration)} · ${esc(c.play_count)} plays</span>
        </div>
        <div class="meta">${esc((c.tags||'').slice(0,120))}</div>
        ${c.audio_url ? `<audio controls preload="none" src="${esc(c.audio_url)}"></audio>` : ''}
      </div>`).join('');
  }

  // Music uploads
  const mbox = document.getElementById('musicBox');
  if(!STATE.music_uploads.length){
    mbox.innerHTML = '<div class="item"><div class="meta">Bandeja vacía. Sube aquí un .mp3/.wav/.m4a de Suno.</div></div>';
  } else {
    mbox.innerHTML = STATE.music_uploads.map(f => `
      <div class="item">
        <div class="item-top">
          <strong>${esc(f.name)}</strong>
          <span class="meta">${f.size_mb} MB · ${esc(f.mtime)}</span>
        </div>
        <audio controls preload="none" src="${esc(f.url)}"></audio>
        <div class="row">
          <button class="btn ok" onclick="masterOne(${JSON.stringify(f.name)})">⚡ Masterizar + Cues ($0)</button>
          <a class="btn" href="${esc(f.url)}" download>⬇️ Descargar</a>
        </div>
      </div>`).join('');
  }

  // Videos (04 + 05)
  const vbox = document.getElementById('videosBox');
  const vids = [...STATE.finals.map(x=>({...x, tag:'FINAL'})), ...STATE.clips.map(x=>({...x, tag:'CLIP'}))];
  if(!vids.length){
    vbox.innerHTML = '<div class="item"><div class="meta">Sin clips ni videoclips finales aún.</div></div>';
  } else {
    vbox.innerHTML = vids.map(v => `
      <div class="item">
        <div class="item-top"><strong>[${v.tag}] ${esc(v.name)}</strong><span class="meta">${v.size_mb} MB</span></div>
        ${['.mp4','.mov','.webm'].includes(v.ext) ? `<video controls preload="none" src="${esc(v.url)}"></video><div class="row"><button class="btn ok" onclick="makeHook(${JSON.stringify(v.rel_path)})">📱 Convertir a Hook 9:16 ($0)</button><a class="btn" href="${esc(v.url)}" download>⬇️ Descargar</a></div>` : `<a class="btn" href="${esc(v.url)}" target="_blank">Abrir</a>`}
      </div>`).join('');
  }

  // Suno Hooks 9:16 (07)
  const hbox = document.getElementById('hooksBox');
  const hooks = STATE.hooks || [];
  if(!hooks.length){
    hbox.innerHTML = '<div class="item"><div class="meta">Sin Hooks 9:16 todavía. Convierte cualquier clip/video de arriba en 1 clic o súbelo a 07_SUNO_HOOKS_9x16.</div></div>';
  } else {
    hbox.innerHTML = hooks.map(h => `
      <div class="item">
        <div class="item-top"><strong>${esc(h.name)}</strong><span class="meta">${h.size_mb} MB · ${esc(h.mtime)}</span></div>
        <video controls preload="none" src="${esc(h.url)}"></video>
        <div class="row">
          <a class="btn ok" href="https://suno.com/hooks/create" target="_blank" rel="noopener">➕ Subir en Suno Hooks</a>
          <a class="btn" href="${esc(h.url)}" download>⬇️ Descargar MP4 9:16</a>
        </div>
      </div>`).join('');
  }

  // Masters (03)
  const mx = document.getElementById('mastersBox');
  if(!STATE.masters.length){
    mx.innerHTML = '<div class="item"><div class="meta">Aún no hay masters generados.</div></div>';
  } else {
    mx.innerHTML = STATE.masters.map(m => `
      <div class="item">
        <div class="item-top">
          <strong>${esc(m.name)}</strong>
          <span class="meta">${m.size_mb} MB · <a style="color:var(--ok)" href="${esc(m.url)}" target="_blank">Abrir / Descargar</a></span>
        </div>
      </div>`).join('');
  }
}

function applyPreset(){
  const id = document.getElementById('presetSelect').value;
  const p = (STATE && STATE.presets || []).find(x=>x.id===id);
  if(!p) return;
  document.getElementById('lyStyle').value = p.style_prompt || '';
  document.getElementById('lyExclude').value = p.exclude_styles || '';
  document.getElementById('lyCast').value = p.paired_flow_style || '';
  toast('Preset cargado: ' + p.label);
}

async function loadLyric(name){
  const r = await fetch('/api/read-lyric?name=' + encodeURIComponent(name));
  const data = await r.json();
  if(!data.ok){ log(data); return; }
  SELECTED_LYRIC = data.sections;
  document.getElementById('selTitle').textContent = '🎵 ' + (SELECTED_LYRIC.title || name);
  document.getElementById('selectedLyricBox').style.display = 'block';
  toast('Cargado: ' + (SELECTED_LYRIC.title || name));
}

async function copyField(field){
  if(!SELECTED_LYRIC) return;
  const val = SELECTED_LYRIC[field] || '';
  if(!val){ toast('Campo vacío'); return; }
  await navigator.clipboard.writeText(val);
  toast('Copiado: ' + field);
}

async function saveLyric(){
  const payload = {
    title: document.getElementById('lyTitle').value.trim(),
    style: document.getElementById('lyStyle').value.trim(),
    exclude: document.getElementById('lyExclude').value.trim(),
    lyrics: document.getElementById('lyBody').value.trim(),
    cast: document.getElementById('lyCast').value.trim(),
  };
  const r = await fetch('/api/lyrics', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
  const data = await r.json();
  log(data);
  if(data.ok){ toast('Guardado en 02_LETRAS'); refresh(); }
}

async function copyAllAndOpenSuno(){
  const txt = `TITLE: ${document.getElementById('lyTitle').value}\n\nSTYLE:\n${document.getElementById('lyStyle').value}\n\nEXCLUDE:\n${document.getElementById('lyExclude').value}\n\nLYRICS:\n${document.getElementById('lyBody').value}`;
  try{ await navigator.clipboard.writeText(txt); }catch(e){}
  toast('Copiado — abriendo Suno Create');
  window.open('https://suno.com/create', '_blank', 'noopener');
}

async function doAction(action){
  log('Ejecutando acción: ' + action + ' ...');
  const r = await fetch('/api/action', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({action})});
  const data = await r.json();
  log(data);
  toast(data.ok ? 'OK: ' + action : 'Error en ' + action);
  refresh();
}

async function masterOne(filename){
  log('Masterizando ' + filename + ' ...');
  const r = await fetch('/api/master', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({filename})});
  const data = await r.json();
  log(data);
  toast(data.ok ? 'Masterizado OK' : 'Error al masterizar');
  refresh();
}

async function makeHook(relPath){
  log('Convirtiendo a Suno Hook 9:16 (1080x1920): ' + relPath + ' ...');
  const r = await fetch('/api/make-hook', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({rel_path: relPath})});
  const data = await r.json();
  log(data);
  toast(data.ok ? 'Hook 9:16 listo en 07_SUNO_HOOKS_9x16' : 'Error al convertir Hook');
  refresh();
}

async function saveRadioKey(){
  const key = document.getElementById('fbStreamKey').value.trim();
  if(!key){ toast('Pega primero tu Stream Key'); return; }
  const r = await fetch('/api/radio/save-key', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({stream_key: key})});
  const data = await r.json();
  document.getElementById('fbStreamKey').value = '';
  log(data);
  toast(data.ok ? 'Clave guardada (chmod 600)' : 'Error al guardar clave');
  refresh();
}
async function radioPreview(){
  log('Generando preview 12s de ELEUSIS RADIO (720p)...');
  const r = await fetch('/api/radio/preview', {method:'POST', headers:{'Content-Type':'application/json'}, body:'{}'});
  const data = await r.json();
  log(data);
  toast(data.ok ? 'Preview 720p listo' : 'Error en preview');
  refresh();
}
async function radioStart(){
  log('Iniciando transmisión RTMPS hacia Facebook Live...');
  const r = await fetch('/api/radio/start', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({shuffle:true})});
  const data = await r.json();
  log(data);
  toast(data.ok ? 'Radio EN VIVO en Facebook' : (data.error || 'Falta clave de stream'));
  refresh();
}
async function radioStop(){
  const r = await fetch('/api/radio/stop', {method:'POST', headers:{'Content-Type':'application/json'}, body:'{}'});
  const data = await r.json();
  log(data);
  toast('Radio detenida');
  refresh();
}

async function uploadFiles(files){
  const target = document.getElementById('uploadTarget').value;
  const autoMaster = document.getElementById('autoMaster').checked ? '1' : '0';
  const prog = document.getElementById('uploadProgress');
  for(const f of files){
    prog.textContent = `Subiendo ${f.name} (${(f.size/1048576).toFixed(2)} MB)...`;
    const r = await fetch('/api/upload', {
      method:'POST',
      headers:{'X-Filename': encodeURIComponent(f.name), 'X-Target': target, 'X-Auto-Master': autoMaster},
      body: f
    });
    const data = await r.json();
    log(data);
    prog.textContent = data.ok ? `✅ Subido: ${data.filename}` : `⛔ ${data.error}`;
  }
  document.getElementById('fileInput').value = '';
  refresh();
}

const dz = document.getElementById('dropZone');
dz.addEventListener('dragover', e => { e.preventDefault(); dz.classList.add('over'); });
dz.addEventListener('dragleave', () => dz.classList.remove('over'));
dz.addEventListener('drop', e => { e.preventDefault(); dz.classList.remove('over'); uploadFiles(e.dataTransfer.files); });

refresh();
setInterval(refresh, 15000);
</script>
</body>
</html>
"""


class RemoteControlHandler(BaseHTTPRequestHandler):
    server_port = 8790

    def log_message(self, fmt: str, *args: Any) -> None:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {self.address_string()} {fmt % args}", flush=True)

    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        raw = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0:
            return {}
        if length > 2 * 1024 * 1024:
            raise ValueError("JSON demasiado grande")
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_HEAD(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            return
        if parsed.path == "/api/qr.png":
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.end_headers()
            return
        if parsed.path in ("/api/ping", "/api/status"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            return
        self.send_response(404)
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            html = _make_html().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if path == "/api/ping":
            self._send_json({"ok": True, "service": "kuchiuyas-suno-remote-control", "port": self.server_port})
            return

        if path == "/api/status":
            self._send_json(_build_status(self.server_port))
            return

        if path == "/api/qr.png":
            lan_url = f"http://{_get_lan_ip()}:{self.server_port}"
            if qrcode is None:
                self._send_json({"ok": False, "error": "qrcode no instalado"}, 500)
                return
            img = qrcode.make(lan_url)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            raw = buf.getvalue()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)
            return

        if path == "/api/read-lyric":
            qs = parse_qs(parsed.query)
            name = _safe_filename((qs.get("name") or [""])[0])
            if not name or _is_judicial_blocked(name):
                self._send_json({"ok": False, "error": "Nombre inválido o bloqueado"}, 403)
                return
            target = (LYRICS_DIR / name).resolve()
            if not target.is_relative_to(LYRICS_DIR.resolve()) or not target.is_file():
                self._send_json({"ok": False, "error": "Archivo no encontrado"}, 404)
                return
            txt = target.read_text(encoding="utf-8")
            self._send_json({"ok": True, "name": name, "sections": _parse_lyric_sections(txt)})
            return

        if path.startswith("/files/"):
            rel = unquote(path[len("/files/"):]).lstrip("/")
            if _is_judicial_blocked(rel):
                self._send_json({"ok": False, "error": "Bloqueado por cortafuegos"}, 403)
                return
            target = (MV_DIR / rel).resolve()
            if not target.is_relative_to(MV_DIR.resolve()) or not target.is_file():
                self._send_json({"ok": False, "error": "Archivo no encontrado"}, 404)
                return
            self._serve_file_with_range(target)
            return

        self._send_json({"ok": False, "error": "Ruta no encontrada"}, 404)

    def _serve_file_with_range(self, target: Path) -> None:
        size = target.stat().st_size
        ctype, _ = mimetypes.guess_type(str(target))
        if not ctype:
            ctype = "application/octet-stream"
        range_hdr = self.headers.get("Range")
        start, end = 0, size - 1
        status = 200

        if range_hdr and range_hdr.startswith("bytes="):
            m = re.match(r"bytes=(\d*)-(\d*)", range_hdr)
            if m:
                if m.group(1):
                    start = int(m.group(1))
                if m.group(2):
                    end = min(end, int(m.group(2)))
                if start > end or start >= size:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.end_headers()
                    return
                status = 206

        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        with target.open("rb") as fh:
            fh.seek(start)
            remaining = length
            while remaining > 0:
                chunk = fh.read(min(64 * 1024, remaining))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except BrokenPipeError:
                    break
                remaining -= len(chunk)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/api/upload":
                self._handle_upload()
                return
            if path == "/api/lyrics":
                self._handle_save_lyric()
                return
            if path == "/api/master":
                self._handle_master()
                return
            if path == "/api/make-hook":
                self._handle_make_hook()
                return
            if path == "/api/radio/save-key":
                body = self._read_json_body()
                res = eleusis_radio.save_stream_key(str(body.get("stream_key") or ""))
                self._send_json(res, 200)
                return
            if path == "/api/radio/preview":
                res = eleusis_radio.generate_preview(seconds=12)
                self._send_json(res, 200)
                return
            if path == "/api/radio/start":
                body = self._read_json_body()
                res = eleusis_radio.start_live(shuffle=bool(body.get("shuffle", True)))
                self._send_json(res, 200)
                return
            if path == "/api/radio/stop":
                res = eleusis_radio.stop_live()
                self._send_json(res, 200)
                return
            if path == "/api/action":
                self._handle_action()
                return
            self._send_json({"ok": False, "error": "Ruta POST no encontrada"}, 404)
        except PermissionError as exc:
            self._send_json({"ok": False, "error": str(exc)}, 403)
        except FileNotFoundError as exc:
            self._send_json({"ok": False, "error": str(exc)}, 404)
        except Exception as exc:
            traceback.print_exc()
            self._send_json({"ok": False, "error": str(exc)}, 500)

    def _handle_upload(self) -> None:
        raw_name = self.headers.get("X-Filename") or ""
        target_key = (self.headers.get("X-Target") or "music").strip().lower()
        auto_master = (self.headers.get("X-Auto-Master") or "0").strip() == "1"
        length = int(self.headers.get("Content-Length") or 0)

        if target_key not in ALLOWED_BY_TARGET:
            self._send_json({"ok": False, "error": f"Destino inválido: {target_key}"}, 400)
            return
        safe_name = _safe_filename(raw_name)
        if not safe_name:
            self._send_json({"ok": False, "error": "Nombre de archivo vacío o inválido"}, 400)
            return
        if _is_judicial_blocked(safe_name):
            self._send_json(
                {
                    "ok": False,
                    "error": f"BLOQUEADO por Cortafuegos Judicial ACTIVE_ZERO_MIX: {safe_name}",
                },
                403,
            )
            return
        dest_dir, allowed_exts = ALLOWED_BY_TARGET[target_key]
        ext = Path(safe_name).suffix.lower()
        if ext not in allowed_exts:
            self._send_json(
                {
                    "ok": False,
                    "error": f"Extensión '{ext}' no permitida en {target_key}. Permitidas: {sorted(allowed_exts)}",
                },
                400,
            )
            return
        if length <= 0 or length > MAX_UPLOAD_BYTES:
            self._send_json({"ok": False, "error": f"Tamaño fuera de límite (1 byte a {MAX_UPLOAD_BYTES // (1024*1024)} MB)"}, 400)
            return

        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_path = (dest_dir / safe_name).resolve()
        if not dest_path.is_relative_to(dest_dir.resolve()):
            self._send_json({"ok": False, "error": "Ruta inválida"}, 403)
            return
        if dest_path.exists():
            stem = dest_path.stem
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            dest_path = dest_dir / f"{stem}_{ts}{ext}"

        remaining = length
        with dest_path.open("wb") as fh:
            while remaining > 0:
                chunk = self.rfile.read(min(1024 * 1024, remaining))
                if not chunk:
                    break
                fh.write(chunk)
                remaining -= len(chunk)

        res: dict[str, Any] = {
            "ok": True,
            "target": target_key,
            "filename": dest_path.name,
            "rel_path": dest_path.relative_to(MV_DIR).as_posix(),
            "size_mb": round(dest_path.stat().st_size / (1024 * 1024), 2),
        }
        if auto_master and target_key == "music" and ext in AUDIO_EXTS:
            res["mastering"] = _master_audio_file(dest_path.name)
        self._send_json(res, 200)

    def _handle_save_lyric(self) -> None:
        body = self._read_json_body()
        title = str(body.get("title") or "").strip()
        style = str(body.get("style") or "").strip()
        exclude = str(body.get("exclude") or "").strip()
        lyrics = str(body.get("lyrics") or "").strip()
        cast = str(body.get("cast") or "Vocalista y banda Kuchiuya en escenario 35mm oro/obsidiana").strip()
        if not title or not lyrics:
            self._send_json({"ok": False, "error": "Título y letra son obligatorios."}, 400)
            return
        if _is_judicial_blocked(title + " " + lyrics):
            self._send_json({"ok": False, "error": "BLOQUEADO por Cortafuegos Judicial ACTIVE_ZERO_MIX."}, 403)
            return
        slug = bridge.slugify(title)
        filename = f"{datetime.now().strftime('%Y%m%d')}_{slug}.md"
        LYRICS_DIR.mkdir(parents=True, exist_ok=True)
        out = LYRICS_DIR / filename
        md = f"""# {title}

- **Creado desde Control Remoto:** `{datetime.now().strftime('%Y-%m-%d %H:%M')}`
- **Crear en Suno:** {CREATE_URL}
- **Playlist destino (`kuchi tv`):** {PLAYLIST_URL}

## 1. Title
`{title}`

## 2. Style of Music
```text
{style or 'Vibrant Latin dance hit, clear Spanish male vocal, wide stereo studio master -14 LUFS'}
```

```text
{(style[:180] if style else 'Vibrant Latin dance hit, clean studio master')}
```

## 3. Exclude Styles
```text
{exclude or 'muddy distortion wall, mumble vocals, lo-fi hiss, clipping, robotic autotune'}
```

## 4. Lyrics
```text
{lyrics}
```

## 5. Dirección de Videoclip 35mm Interpretado por Los Kuchiuyas (`@flow-kuchiuyas-studio`)
- **Reparto / escenario:** {cast}
```text
Photorealistic 35mm anamorphic music video performing "{title}". {cast}. Anthropomorphic humanoid-pig performers with realistic human skin, human eyes, porcine snout and pig ears. Baroque gold (#F2B84B) and obsidian (#0B080D) lighting. No text overlays, no watermarks.
```
"""
        out.write_text(md, encoding="utf-8")
        self._send_json({"ok": True, "filename": filename, "rel_path": out.relative_to(MV_DIR).as_posix()})

    def _handle_master(self) -> None:
        body = self._read_json_body()
        filename = str(body.get("filename") or "").strip()
        title = body.get("title")
        if not filename:
            self._send_json({"ok": False, "error": "Falta filename"}, 400)
            return
        self._send_json(_master_audio_file(filename, title=str(title) if title else None))

    def _handle_make_hook(self) -> None:
        body = self._read_json_body()
        rel_path = str(body.get("rel_path") or "").strip().lstrip("/")
        if not rel_path or _is_judicial_blocked(rel_path):
            self._send_json({"ok": False, "error": "Ruta inválida o bloqueada por cortafuegos"}, 403)
            return
        src = (MV_DIR / rel_path).resolve()
        if not src.is_relative_to(MV_DIR.resolve()) or not src.is_file():
            self._send_json({"ok": False, "error": f"No se encontró el video: {rel_path}"}, 404)
            return
        audio_path = None
        audio_filename = body.get("audio_filename")
        if audio_filename:
            safe_aud = _safe_filename(str(audio_filename))
            if _is_judicial_blocked(safe_aud):
                self._send_json({"ok": False, "error": "Audio bloqueado por cortafuegos"}, 403)
                return
            cand = (UPLOAD_DIR / safe_aud).resolve()
            if cand.is_relative_to(UPLOAD_DIR.resolve()) and cand.is_file():
                audio_path = cand
        dur = body.get("duration")
        start = float(body.get("start") or 0.0)
        title = body.get("title")
        res = hook_conv.build_suno_hook(
            video_path=src,
            audio_path=audio_path,
            start_sec=start,
            duration_sec=float(dur) if dur is not None else None,
            title=str(title) if title else None,
            out_dir=HOOKS_DIR,
        )
        self._send_json(res, 200)

    def _handle_action(self) -> None:
        body = self._read_json_body()
        action = str(body.get("action") or "").strip()
        if action == "open_suno_create":
            subprocess.Popen(["open", CREATE_URL])
            self._send_json({"ok": True, "action": action, "url": CREATE_URL})
            return
        if action == "open_suno_playlist":
            subprocess.Popen(["open", PLAYLIST_URL])
            self._send_json({"ok": True, "action": action, "url": PLAYLIST_URL})
            return
        if action == "open_suno_labs":
            subprocess.Popen(["open", LABS_URL])
            self._send_json({"ok": True, "action": action, "url": LABS_URL})
            return
        if action == "open_suno_hooks":
            subprocess.Popen(["open", HOOKS_URL])
            self._send_json({"ok": True, "action": action, "url": HOOKS_URL})
            return
        if action == "open_suno_hooks_create":
            subprocess.Popen(["open", HOOKS_CREATE_URL])
            self._send_json({"ok": True, "action": action, "url": HOOKS_CREATE_URL})
            return
        if action == "open_hooks_folder":
            HOOKS_DIR.mkdir(parents=True, exist_ok=True)
            subprocess.Popen(["open", str(HOOKS_DIR)])
            self._send_json({"ok": True, "action": action, "path": str(HOOKS_DIR)})
            return
        if action == "open_suno_albums":
            subprocess.Popen(["open", ALBUMS_URL])
            self._send_json({"ok": True, "action": action, "url": ALBUMS_URL})
            return
        if action == "open_fb_live_producer":
            subprocess.Popen(["open", FB_LIVE_PRODUCER_URL])
            self._send_json({"ok": True, "action": action, "url": FB_LIVE_PRODUCER_URL})
            return
        if action == "open_fb_page":
            subprocess.Popen(["open", FB_PAGE_URL])
            self._send_json({"ok": True, "action": action, "url": FB_PAGE_URL})
            return
        if action == "open_radio_folder":
            RADIO_ROOT_DIR.mkdir(parents=True, exist_ok=True)
            subprocess.Popen(["open", str(RADIO_ROOT_DIR)])
            self._send_json({"ok": True, "action": action, "path": str(RADIO_ROOT_DIR)})
            return
        if action == "open_folder":
            subprocess.Popen(["open", str(MV_DIR)])
            self._send_json({"ok": True, "action": action, "path": str(MV_DIR)})
            return
        if action == "open_galeria":
            subprocess.Popen(["open", str(GALERIA_HTML)])
            self._send_json({"ok": True, "action": action, "path": str(GALERIA_HTML)})
            return
        if action == "open_panel":
            subprocess.Popen(["open", str(PANEL_HTML)])
            self._send_json({"ok": True, "action": action, "path": str(PANEL_HTML)})
            return
        if action == "sync_playlist":
            r = subprocess.run([PYTHON_BIN, str(SUNO_CONNECTOR)], capture_output=True, text=True, timeout=90)
            self._send_json({"ok": r.returncode == 0, "action": action, "output": (r.stdout or r.stderr)[-3000:]})
            return
        if action == "process_inbox":
            r = subprocess.run(
                [PYTHON_BIN, str(AUTO_PIPELINE), "--once", "--no-upload-drive"],
                capture_output=True,
                text=True,
                timeout=300,
            )
            self._send_json({"ok": r.returncode == 0, "action": action, "output": (r.stdout or r.stderr)[-3000:]})
            return
        if action == "sync_all":
            r = subprocess.run(
                [PYTHON_BIN, str(HUB_CONNECTORS), "--sync-all"],
                capture_output=True,
                text=True,
                timeout=120,
            )
            self._send_json({"ok": r.returncode == 0, "action": action, "output": (r.stdout or r.stderr)[-3000:]})
            return
        if action == "daemon_status":
            self._send_json({"ok": True, "action": action, "daemon": _daemon_status()})
            return
        if action == "daemon_start":
            subprocess.run(["launchctl", "bootout", SYNC_LABEL], capture_output=True, text=True)
            r = subprocess.run(
                ["launchctl", "bootstrap", f"gui/{os.getuid()}", str(SYNC_PLIST)],
                capture_output=True,
                text=True,
            )
            self._send_json({"ok": r.returncode == 0, "action": action, "daemon": _daemon_status(), "stderr": r.stderr})
            return
        if action == "daemon_stop":
            r = subprocess.run(["launchctl", "bootout", SYNC_LABEL], capture_output=True, text=True)
            self._send_json({"ok": True, "action": action, "daemon": _daemon_status(), "stderr": r.stderr})
            return
        self._send_json({"ok": False, "error": f"Acción desconocida: {action}"}, 400)


def main() -> int:
    parser = argparse.ArgumentParser(description="Control Remoto Web/LAN para Videos Musicales Suno x Los Kuchiuyas")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8790)
    args = parser.parse_args()

    for d in (UPLOAD_DIR, LYRICS_DIR, MASTERS_DIR, CLIPS_DIR, FINALS_DIR, PLAYLIST_DIR, HOOKS_DIR, RADIO_DIR):
        d.mkdir(parents=True, exist_ok=True)

    RemoteControlHandler.server_port = args.port
    httpd = ThreadingHTTPServer((args.host, args.port), RemoteControlHandler)
    lan_ip = _get_lan_ip()
    print(f"Control Remoto Suno Videos Musicales activo ($0 API):", flush=True)
    print(f"  Local : http://127.0.0.1:{args.port}", flush=True)
    print(f"  LAN   : http://{lan_ip}:{args.port}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nDeteniendo servidor...", flush=True)
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
