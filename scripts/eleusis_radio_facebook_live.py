#!/usr/bin/env python3
"""Motor local ($0 API) para ELEUSIS RADIO · Kuchi TV 24/7 (Preview 720p + Facebook Live RTMPS).

La clave de transmisión de Facebook se guarda EXCLUSIVAMENTE en ~/.config/kuchiuyas/facebook_live.env (chmod 600).
Jamás se escribe en Git, HTML ni se devuelve en respuestas JSON.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import signal
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = ImageDraw = ImageFont = None

REPO_ROOT = Path(__file__).resolve().parents[1]
MV_DIR = REPO_ROOT / "10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS"
RADIO_DIR = MV_DIR / "08_ELEUSIS_RADIO_FACEBOOK"
ROTACION_DIR = RADIO_DIR / "01_ROTACION_RADIO"
SUNO_UPLOAD_DIR = MV_DIR / "01_SUBIR_MUSICA_SUNO"
PUBLIC_AUDIO_DIR = REPO_ROOT / "public" / "media" / "audio"
TRACKS_JSON = REPO_ROOT / "public" / "data" / "tracks.json"

BACKDROP_PATH = RADIO_DIR / "eleusis_radio_backdrop_720p.png"
PREVIEW_PATH = RADIO_DIR / "preview_eleusis_radio_720p.mp4"
PLAYLIST_TXT = RADIO_DIR / "radio_playlist.txt"
PID_JSON = RADIO_DIR / "radio_pid.json"
LOG_PATH = RADIO_DIR / "radio_live.log"

ENV_DIR = Path.home() / ".config" / "kuchiuyas"
ENV_FILE = ENV_DIR / "facebook_live.env"
DEFAULT_RTMP_BASE = "rtmps://live-api-s.facebook.com:443/rtmp/"

AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".flac", ".ogg"}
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


def _is_blocked(name: str) -> bool:
    low = name.lower()
    return any(term in low for term in JUDICIAL_BLOCK_TERMS)


def _read_env() -> dict[str, str]:
    data: dict[str, str] = {}
    if not ENV_FILE.exists():
        return data
    try:
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    except Exception:
        pass
    return data


def save_stream_key(stream_key: str, rtmp_base: str = DEFAULT_RTMP_BASE) -> dict[str, Any]:
    key = (stream_key or "").strip()
    if not key or len(key) < 8:
        raise ValueError("La clave de stream de Facebook parece vacía o inválida.")
    if any(ch in key for ch in ("\n", "\r", " ")):
        raise ValueError("La clave de stream no debe contener espacios ni saltos de línea.")
    base = (rtmp_base or DEFAULT_RTMP_BASE).strip()
    if not base.endswith("/"):
        base += "/"
    ENV_DIR.mkdir(parents=True, exist_ok=True)
    os.chmod(ENV_DIR, 0o700)
    content = (
        "# Credenciales privadas Facebook Live para ELEUSIS RADIO (NO subir a Git)\n"
        f"FACEBOOK_RTMP_BASE={base}\n"
        f"FACEBOOK_STREAM_KEY={key}\n"
    )
    ENV_FILE.write_text(content, encoding="utf-8")
    os.chmod(ENV_FILE, 0o600)
    return {
        "ok": True,
        "stream_key_configured": True,
        "env_file": str(ENV_FILE),
        "rtmp_base": base,
    }


def list_radio_tracks() -> list[dict[str, str]]:
    title_map: dict[str, str] = {}
    if TRACKS_JSON.exists():
        try:
            for t in json.loads(TRACKS_JSON.read_text(encoding="utf-8")):
                stem = Path(str(t.get("audio_url") or "")).stem.lower()
                if stem:
                    title_map[stem] = str(t.get("title") or stem)
        except Exception:
            pass

    tracks: list[dict[str, str]] = []
    seen: set[str] = set()
    sources = [
        ("rotacion_radio", ROTACION_DIR),
        ("suno_uploads", SUNO_UPLOAD_DIR),
        ("jukebox_web", PUBLIC_AUDIO_DIR),
    ]
    for source_name, directory in sources:
        if not directory.exists():
            continue
        for entry in sorted(directory.iterdir()):
            if not entry.is_file():
                continue
            if entry.suffix.lower() not in AUDIO_EXTS:
                continue
            if entry.name.startswith(".") or _is_blocked(entry.name):
                continue
            resolved = str(entry.resolve())
            if resolved in seen:
                continue
            seen.add(resolved)
            tracks.append(
                {
                    "source": source_name,
                    "filename": entry.name,
                    "title": title_map.get(entry.stem.lower(), entry.stem.replace("-", " ").replace("_", " ").title()),
                    "path": resolved,
                }
            )
    return tracks


def _load_font(size: int, bold: bool = False) -> Any:
    if ImageFont is None:
        return None
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for fp in candidates:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def ensure_radio_backdrop(force: bool = False) -> Path:
    RADIO_DIR.mkdir(parents=True, exist_ok=True)
    if BACKDROP_PATH.exists() and not force:
        return BACKDROP_PATH
    if Image is None:
        raise RuntimeError("Pillow (PIL) no está disponible en .venv")

    w, h = 1280, 720
    img = Image.new("RGB", (w, h), (11, 8, 13))
    draw = ImageDraw.Draw(img)

    # Subtle radial-style layered glow
    for r in range(560, 40, -14):
        alpha = max(0, int(34 * (1 - r / 560)))
        col = (11 + alpha, 8 + int(alpha * 0.55), 13 + int(alpha * 0.25))
        draw.ellipse((w // 2 - r, h // 2 - int(r * 0.65), w // 2 + r, h // 2 + int(r * 0.65)), fill=col)

    # Outer & inner baroque gold frames
    gold = (242, 184, 75)
    gold_dim = (135, 98, 36)
    cream = (248, 241, 228)
    emerald = (46, 209, 158)
    crimson = (168, 32, 42)

    draw.rounded_rectangle((36, 36, w - 36, h - 36), radius=24, outline=gold_dim, width=2)
    draw.rounded_rectangle((48, 48, w - 48, h - 48), radius=20, outline=gold, width=3)

    # Live badge top-left
    draw.rounded_rectangle((84, 82, 272, 126), radius=22, fill=crimson)
    f_badge = _load_font(20, bold=True)
    draw.text((108, 92), "● EN VIVO · 24/7", fill=cream, font=f_badge)

    # Right tag
    draw.rounded_rectangle((w - 306, 82, w - 84, 126), radius=22, outline=emerald, width=2)
    draw.text((w - 284, 93), "SONIDO HD · -14 LUFS", fill=emerald, font=_load_font(18, bold=True))

    # Main station heading
    f_title = _load_font(62, bold=True)
    title_txt = "ELEUSIS RADIO"
    tb = draw.textbbox((0, 0), title_txt, font=f_title)
    draw.text(((w - (tb[2] - tb[0])) // 2, 152), title_txt, fill=gold, font=f_title)

    f_sub = _load_font(28, bold=True)
    sub_txt = "KUCHI TV · MÚSICA MULTIGÉNERO SUNO AI"
    sb = draw.textbbox((0, 0), sub_txt, font=f_sub)
    draw.text(((w - (sb[2] - sb[0])) // 2, 232), sub_txt, fill=cream, font=f_sub)

    # Central visualizer frame (ffmpeg showwaves renders inside x=140..1140, y=300..520)
    draw.rounded_rectangle((132, 294, w - 132, 526), radius=18, fill=(18, 12, 24), outline=gold_dim, width=2)
    draw.line((150, 410, w - 150, 410), fill=(52, 39, 64), width=1)

    # Footer links
    f_foot = _load_font(22, bold=False)
    foot_txt = "facebook.com/kuchiuya/   •   kuchiuyas.com/radio   •   suno.com/@drtapiavargas"
    fb = draw.textbbox((0, 0), foot_txt, font=f_foot)
    draw.text(((w - (fb[2] - fb[0])) // 2, 566), foot_txt, fill=gold, font=f_foot)

    f_note = _load_font(18, bold=False)
    note_txt = "Cumbia · Salsa · Merengue · Nu-Disco · Rock-Ópera · Sinfónico · Corridos Épicos"
    nb = draw.textbbox((0, 0), note_txt, font=f_note)
    draw.text(((w - (nb[2] - nb[0])) // 2, 612), note_txt, fill=(184, 169, 194), font=f_note)

    img.save(BACKDROP_PATH, format="PNG")
    return BACKDROP_PATH


def _write_concat_playlist(tracks: list[dict[str, str]], shuffle: bool = True) -> Path:
    RADIO_DIR.mkdir(parents=True, exist_ok=True)
    ordered = list(tracks)
    if shuffle:
        random.shuffle(ordered)
    lines = []
    for t in ordered:
        esc = t["path"].replace("'", "'\\''")
        lines.append(f"file '{esc}'")
    PLAYLIST_TXT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return PLAYLIST_TXT


def _is_pid_running(pid: int | None) -> bool:
    if not pid or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def get_status() -> dict[str, Any]:
    env = _read_env()
    key_ok = bool(env.get("FACEBOOK_STREAM_KEY"))
    rtmp_base = env.get("FACEBOOK_RTMP_BASE") or DEFAULT_RTMP_BASE
    tracks = list_radio_tracks()

    pid = None
    running = False
    started_at = None
    if PID_JSON.exists():
        try:
            meta = json.loads(PID_JSON.read_text(encoding="utf-8"))
            pid = int(meta.get("pid") or 0) or None
            started_at = meta.get("started_at")
            running = _is_pid_running(pid)
        except Exception:
            pass

    return {
        "ok": True,
        "running": running,
        "pid": pid if running else None,
        "started_at": started_at if running else None,
        "tracks_count": len(tracks),
        "tracks_sample": [t["title"] for t in tracks[:6]],
        "stream_key_configured": key_ok,
        "env_file": str(ENV_FILE),
        "rtmp_base": rtmp_base,
        "backdrop_exists": BACKDROP_PATH.exists(),
        "backdrop_path": str(BACKDROP_PATH),
        "preview_exists": PREVIEW_PATH.exists(),
        "preview_rel_path": "08_ELEUSIS_RADIO_FACEBOOK/preview_eleusis_radio_720p.mp4",
        "log_path": str(LOG_PATH),
        "facebook_page_url": "https://www.facebook.com/kuchiuya/",
        "facebook_live_producer_url": "https://www.facebook.com/live/producer",
        "web_radio_url": "https://kuchiuyas.com/radio",
        "albums_url": "https://suno.com/me/albums",
    }


def generate_preview(out_path: str | Path | None = None, seconds: int = 12) -> dict[str, Any]:
    backdrop = ensure_radio_backdrop(force=True)
    tracks = list_radio_tracks()
    if not tracks:
        raise RuntimeError("No hay pistas de audio disponibles para generar el preview de radio.")
    dest = Path(out_path).expanduser().resolve() if out_path else PREVIEW_PATH
    dest.parent.mkdir(parents=True, exist_ok=True)
    sample = tracks[0]

    filter_complex = (
        "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,asplit=2[aout][awave];"
        "[awave]showwaves=s=996x200:mode=cline:colors=0xF2B84B|0x2ED19E:rate=30:scale=sqrt[wave];"
        "[0:v][wave]overlay=x=142:y=310:format=auto[vout]"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-loop",
        "1",
        "-framerate",
        "30",
        "-i",
        str(backdrop),
        "-stream_loop",
        "-1",
        "-i",
        sample["path"],
        "-filter_complex",
        filter_complex,
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        "-t",
        str(max(3, min(60, int(seconds)))),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        "-r",
        "30",
        "-b:v",
        "2200k",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-movflags",
        "+faststart",
        str(dest),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return {
        "ok": True,
        "output_path": str(dest),
        "rel_path": (
            dest.relative_to(MV_DIR).as_posix()
            if dest.resolve().is_relative_to(MV_DIR.resolve())
            else None
        ),
        "seconds": int(seconds),
        "sample_track": sample["title"],
        "size_mb": round(dest.stat().st_size / (1024 * 1024), 2),
    }


def start_live(shuffle: bool = True) -> dict[str, Any]:
    st = get_status()
    if st["running"]:
        return {"ok": True, "already_running": True, "pid": st["pid"]}
    env = _read_env()
    key = env.get("FACEBOOK_STREAM_KEY")
    if not key:
        raise RuntimeError(
            "Falta FACEBOOK_STREAM_KEY en ~/.config/kuchiuyas/facebook_live.env. "
            "Guárdala primero desde el Control Remoto (:8790) o con --set-key."
        )
    rtmp_base = env.get("FACEBOOK_RTMP_BASE") or DEFAULT_RTMP_BASE
    if not rtmp_base.endswith("/"):
        rtmp_base += "/"
    target_url = f"{rtmp_base}{key}"

    tracks = list_radio_tracks()
    if not tracks:
        raise RuntimeError("No hay pistas disponibles para transmitir.")

    backdrop = ensure_radio_backdrop()
    playlist_path = _write_concat_playlist(tracks, shuffle=shuffle)

    filter_complex = (
        "[1:a]aresample=48000,loudnorm=I=-14:TP=-1.5:LRA=11,asplit=2[aout][awave];"
        "[awave]showwaves=s=996x200:mode=cline:colors=0xF2B84B|0x2ED19E:rate=30:scale=sqrt[wave];"
        "[0:v][wave]overlay=x=142:y=310:format=auto[vout]"
    )
    cmd = [
        "ffmpeg",
        "-re",
        "-loop",
        "1",
        "-framerate",
        "30",
        "-i",
        str(backdrop),
        "-stream_loop",
        "-1",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(playlist_path),
        "-filter_complex",
        filter_complex,
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        "-b:v",
        "2500k",
        "-maxrate",
        "2500k",
        "-bufsize",
        "5000k",
        "-g",
        "60",
        "-r",
        "30",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-f",
        "flv",
        target_url,
    ]
    RADIO_DIR.mkdir(parents=True, exist_ok=True)
    log_fh = LOG_PATH.open("a", encoding="utf-8")
    proc = subprocess.Popen(
        cmd,
        stdout=log_fh,
        stderr=log_fh,
        stdin=subprocess.DEVNULL,
        start_new_session=True,
    )
    from datetime import datetime, timezone

    PID_JSON.write_text(
        json.dumps(
            {
                "pid": proc.pid,
                "started_at": datetime.now(timezone.utc).isoformat(),
                "tracks_count": len(tracks),
                "rtmp_base": rtmp_base,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return {
        "ok": True,
        "running": True,
        "pid": proc.pid,
        "tracks_count": len(tracks),
        "rtmp_base": rtmp_base,
        "log_path": str(LOG_PATH),
    }


def stop_live() -> dict[str, Any]:
    if not PID_JSON.exists():
        return {"ok": True, "running": False, "note": "Sin transmisión activa registrada."}
    try:
        meta = json.loads(PID_JSON.read_text(encoding="utf-8"))
        pid = int(meta.get("pid") or 0)
    except Exception:
        pid = 0
    stopped = False
    if _is_pid_running(pid):
        try:
            os.killpg(os.getpgid(pid), signal.SIGTERM)
            stopped = True
        except Exception:
            try:
                os.kill(pid, signal.SIGTERM)
                stopped = True
            except Exception:
                pass
    try:
        PID_JSON.unlink(missing_ok=True)
    except Exception:
        pass
    return {"ok": True, "running": False, "stopped_pid": pid if stopped else None}


def main() -> int:
    parser = argparse.ArgumentParser(description="ELEUSIS RADIO · Motor Facebook Live RTMPS & Preview ($0 API)")
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--status", action="store_true")
    g.add_argument("--set-key", action="store_true", help="Guarda FACEBOOK_STREAM_KEY en ~/.config/kuchiuyas/facebook_live.env")
    g.add_argument("--preview-mp4", nargs="?", const=str(PREVIEW_PATH), help="Genera video preview 720p local sin transmitir")
    g.add_argument("--start", action="store_true", help="Inicia transmisión en vivo RTMPS hacia Facebook Live")
    g.add_argument("--stop", action="store_true", help="Detiene la transmisión activa")
    g.add_argument("--logs", action="store_true", help="Muestra últimas líneas de radio_live.log")
    parser.add_argument("--key", default=None, help="Stream Key (con --set-key; o pasar por stdin)")
    parser.add_argument("--rtmp-base", default=DEFAULT_RTMP_BASE)
    parser.add_argument("--seconds", type=int, default=12)
    parser.add_argument("--no-shuffle", action="store_true")
    args = parser.parse_args()

    if args.status:
        print(json.dumps(get_status(), indent=2, ensure_ascii=False))
        return 0
    if args.set_key:
        key_val = args.key if args.key is not None else sys.stdin.read().strip()
        print(json.dumps(save_stream_key(key_val, args.rtmp_base), indent=2, ensure_ascii=False))
        return 0
    if args.preview_mp4 is not None:
        print(json.dumps(generate_preview(args.preview_mp4, seconds=args.seconds), indent=2, ensure_ascii=False))
        return 0
    if args.start:
        print(json.dumps(start_live(shuffle=not args.no_shuffle), indent=2, ensure_ascii=False))
        return 0
    if args.stop:
        print(json.dumps(stop_live(), indent=2, ensure_ascii=False))
        return 0
    if args.logs:
        if LOG_PATH.exists():
            lines = LOG_PATH.read_text(encoding="utf-8", errors="replace").splitlines()[-60:]
            print("\n".join(lines))
        else:
            print("Aún no existe log en", LOG_PATH)
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
