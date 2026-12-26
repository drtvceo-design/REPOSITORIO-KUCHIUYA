#!/usr/bin/env python3
"""Conversor local ($0 API) de videos a formato oficial Suno Hooks (9:16, 1080x1920, 10s-240s, <=200 MB).

Cumple especificaciones verificadas de https://suno.com/hooks/create y Cortafuegos Judicial ACTIVE_ZERO_MIX.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
MV_DIR = REPO_ROOT / "10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS"
DEFAULT_HOOKS_DIR = MV_DIR / "07_SUNO_HOOKS_9x16"
HOOKS_CREATE_URL = "https://suno.com/hooks/create"
HOOKS_LIST_URL = "https://suno.com/me/hooks"

MIN_DURATION_SEC = 10.0
DEFAULT_LOOP_TARGET_SEC = 12.0
MAX_DURATION_SEC = 240.0
MAX_TARGET_MB = 180.0
MAX_SUNO_MB = 200.0
AUDIO_BITRATE_KBPS = 192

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


def slugify(text: str) -> str:
    norm = unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", norm.lower()).strip("-")
    return slug or "suno-hook"


def check_firewall(path: Path) -> None:
    low = path.name.lower()
    for term in JUDICIAL_BLOCK_TERMS:
        if term in low:
            raise PermissionError(
                f"BLOQUEADO por Cortafuegos Judicial ACTIVE_ZERO_MIX (término '{term}' en {path.name})"
            )


def probe_media(path: Path) -> dict[str, Any]:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(res.stdout)
    fmt = data.get("format") or {}
    streams = data.get("streams") or []
    vstream = next((s for s in streams if s.get("codec_type") == "video"), {})
    astream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    dur = float(fmt.get("duration") or vstream.get("duration") or 0.0)
    return {
        "duration_sec": round(dur, 2),
        "width": int(vstream.get("width") or 0),
        "height": int(vstream.get("height") or 0),
        "has_audio": astream is not None,
        "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
    }


def _compute_video_bitrate_kbps(target_duration: float) -> int:
    # Target strictly <= MAX_TARGET_MB (with safety margin for container overhead)
    budget_bits = (MAX_TARGET_MB * 0.90) * 8 * 1024 * 1024
    total_kbps = budget_bits / max(1.0, target_duration) / 1000.0
    v_kbps = int(min(5500, max(800, total_kbps - AUDIO_BITRATE_KBPS)))
    return v_kbps


def build_suno_hook(
    video_path: str | Path,
    audio_path: str | Path | None = None,
    start_sec: float = 0.0,
    duration_sec: float | None = None,
    title: str | None = None,
    out_dir: str | Path | None = None,
) -> dict[str, Any]:
    src = Path(video_path).expanduser().resolve()
    if not src.exists() or not src.is_file():
        raise FileNotFoundError(f"No existe el video de entrada: {src}")
    check_firewall(src)

    aud_src: Path | None = None
    if audio_path:
        aud_src = Path(audio_path).expanduser().resolve()
        if not aud_src.exists() or not aud_src.is_file():
            raise FileNotFoundError(f"No existe el audio de entrada: {aud_src}")
        check_firewall(aud_src)

    info = probe_media(src)
    src_dur = float(info["duration_sec"])
    if src_dur <= 0:
        raise ValueError(f"No se pudo determinar la duración del video: {src}")

    start = max(0.0, min(float(start_sec), max(0.0, src_dur - 0.5)))
    avail_dur = max(0.5, src_dur - start)

    looped = False
    if duration_sec is not None:
        target_dur = float(duration_sec)
        if target_dur < MIN_DURATION_SEC:
            target_dur = DEFAULT_LOOP_TARGET_SEC
            looped = avail_dur < target_dur
        elif target_dur > MAX_DURATION_SEC:
            target_dur = MAX_DURATION_SEC
    else:
        if avail_dur < MIN_DURATION_SEC:
            target_dur = DEFAULT_LOOP_TARGET_SEC
            looped = True
        elif avail_dur > MAX_DURATION_SEC:
            target_dur = MAX_DURATION_SEC
        else:
            target_dur = avail_dur

    if not looped and target_dur > avail_dur:
        looped = True

    dest_dir = Path(out_dir).expanduser().resolve() if out_dir else DEFAULT_HOOKS_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    slug = slugify(title or src.stem)
    out_path = dest_dir / f"{slug}_SUNO_HOOK_9x16.mp4"

    v_kbps = _compute_video_bitrate_kbps(target_dur)
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30"

    cmd: list[str] = ["ffmpeg", "-y"]
    if looped:
        loops = max(1, math.ceil(target_dur / max(0.5, src_dur)))
        cmd += ["-stream_loop", str(loops)]
    if start > 0:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", str(src)]

    if aud_src is not None:
        cmd += ["-i", str(aud_src)]
        cmd += [
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11",
        ]
    else:
        cmd += ["-map", "0:v:0"]
        if info["has_audio"]:
            cmd += ["-map", "0:a:0", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11"]
        else:
            # Generate silent stereo audio track so Suno Hooks always receives valid A/V container
            cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000", "-map", "1:a:0"]

    cmd += [
        "-t",
        f"{target_dur:.3f}",
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-profile:v",
        "high",
        "-pix_fmt",
        "yuv420p",
        "-b:v",
        f"{v_kbps}k",
        "-maxrate",
        f"{int(v_kbps * 1.25)}k",
        "-bufsize",
        f"{int(v_kbps * 2.0)}k",
        "-c:a",
        "aac",
        "-b:a",
        f"{AUDIO_BITRATE_KBPS}k",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-movflags",
        "+faststart",
        str(out_path),
    ]

    subprocess.run(cmd, check=True, capture_output=True)
    out_info = probe_media(out_path)
    compliant = (
        out_info["width"] == 1080
        and out_info["height"] == 1920
        and MIN_DURATION_SEC <= out_info["duration_sec"] <= MAX_DURATION_SEC + 0.5
        and out_info["size_mb"] <= MAX_SUNO_MB
    )

    rel_path = None
    try:
        rel_path = out_path.relative_to(MV_DIR.resolve()).as_posix()
    except ValueError:
        rel_path = None

    return {
        "ok": True,
        "cost_usd": 0.0,
        "judicial_firewall": "PASS_ACTIVE_ZERO_MIX",
        "output_path": str(out_path),
        "rel_path": rel_path,
        "filename": out_path.name,
        "width": out_info["width"],
        "height": out_info["height"],
        "duration_sec": out_info["duration_sec"],
        "size_mb": out_info["size_mb"],
        "looped_to_meet_min_10s": looped,
        "video_bitrate_kbps": v_kbps,
        "suno_hooks_compliant": compliant,
        "upload_url": HOOKS_CREATE_URL,
        "hooks_url": HOOKS_LIST_URL,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convierte un video a formato oficial Suno Hooks (9:16, 1080x1920, 10s-240s, <=200 MB) ($0 API)"
    )
    parser.add_argument("--input", required=True, help="Ruta del video origen")
    parser.add_argument("--audio", default=None, help="Audio Suno opcional para reemplazar banda sonora (-14 LUFS)")
    parser.add_argument("--start", type=float, default=0.0, help="Segundo inicial (default: 0)")
    parser.add_argument("--duration", type=float, default=None, help="Duración deseada en segundos (10 a 240)")
    parser.add_argument("--title", default=None, help="Título / nombre base del Hook")
    parser.add_argument("--output-dir", default=None, help="Carpeta destino (default: 07_SUNO_HOOKS_9x16)")
    args = parser.parse_args()

    res = build_suno_hook(
        video_path=args.input,
        audio_path=args.audio,
        start_sec=args.start,
        duration_sec=args.duration,
        title=args.title,
        out_dir=args.output_dir,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
