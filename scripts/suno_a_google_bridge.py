#!/usr/bin/env python3
"""Puente local ($0 API): Convierte pistas creadas en Suno (@drtapiavargas) en masters listos para Google Flow ULTRA, Veo 3.1, Google Drive Hub, NotebookLM y kuchiuyas.com."""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT_ROOT = (
    REPO_ROOT
    / "09_ENTORNO_TRABAJO_KUCHIUYAS"
    / "02_INSTRUMENTOS_Y_PARTITURAS"
    / "suno_google_exports"
)
PUBLIC_AUDIO_DIR = REPO_ROOT / "public" / "media" / "audio"
TRACKS_JSON = REPO_ROOT / "public" / "data" / "tracks.json"
DRIVE_HUB_ID = "1jbN22hzWIM7zuXxFjq5vgKyLkAlGLUNc"
DRIVE_SUBFOLDER_NAME = "00_MUSICA_SUNO_DRTAPIAVARGAS_A_GOOGLE"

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
)


def slugify(text: str) -> str:
    norm = unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", norm.lower()).strip("-")
    return slug or "suno-track"


def format_mmss(seconds: float) -> str:
    total = int(round(seconds))
    m, s = divmod(total, 60)
    return f"{m}:{s:02d}"


def check_firewall(path: Path) -> None:
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"No existe el archivo de audio: {path}")
    if path.suffix.lower() not in AUDIO_EXTS:
        raise ValueError(
            f"Extensión no permitida ({path.suffix}). Solo se aceptan: {sorted(AUDIO_EXTS)}"
        )
    low = path.name.lower()
    for term in JUDICIAL_BLOCK_TERMS:
        if term in low:
            raise PermissionError(
                f"BLOQUEADO por cortafuegos judicial ACTIVE_ZERO_MIX (término '{term}' en {path.name})"
            )


def probe_audio(path: Path) -> dict[str, Any]:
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
    audio_stream = next(
        (s for s in (data.get("streams") or []) if s.get("codec_type") == "audio"), {}
    )
    duration = float(fmt.get("duration") or audio_stream.get("duration") or 0.0)
    return {
        "duration_sec": round(duration, 2),
        "duration": format_mmss(duration),
        "codec": audio_stream.get("codec_name"),
        "sample_rate_hz": int(audio_stream.get("sample_rate") or 0),
        "channels": int(audio_stream.get("channels") or 0),
        "bitrate_kbps": int(round(int(fmt.get("bit_rate") or 0) / 1000))
        if fmt.get("bit_rate")
        else None,
        "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
        "tags": fmt.get("tags") or {},
    }


def build_cue_sheet(
    title: str,
    slug: str,
    source_name: str,
    bpm: str,
    duration_sec: float,
    wav_name: str,
    mp3_name: str,
    m4a_name: str,
    music_video_mode: bool = False,
) -> str:
    blocks = max(1, math.ceil(duration_sec / 8.0))
    rows = []
    for i in range(blocks):
        t0 = i * 8
        t1 = min(duration_sec, (i + 1) * 8)
        visual_note = (
            "Videoclip 35mm: vocalista/banda/baile Kuchiuya interpretando la canción (letra libre) · `@flow-kuchiuyas-studio`"
            if music_video_mode
            else "Clip Veo 3.1 / Flow (`16:9` o `9:16`) · `@flow-kuchiuyas-studio` 35mm anamórfico full-color"
        )
        rows.append(
            f"| `{i + 1:02d}` | `{format_mmss(t0)}–{format_mmss(t1)}` | `{t1 - t0:.1f} s` | {visual_note} |"
        )
    rows_md = "\n".join(rows)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    if music_video_mode:
        concept_line = (
            "\n- **Modo Videoclip Kuchiuyas:** Letra y música libres/distintas al lore Kuchiuya; "
            "el videoclip 35mm es cantado, tocado e interpretado en cámara por personajes Kuchiuyas.\n"
            "- **Playlist Suno `kuchi tv`:** https://suno.com/playlist/f5b96548-cdee-4776-b76a-9a34ff9c52e5"
        )
        flow_prompt = (
            f'Photorealistic 35mm anamorphic music video in vibrant full color performing the standalone song "{title}". '
            "Expressive anthropomorphic humanoid-pig vocalist and live band (realistic human skin, human eyes, porcine snout and pig ears) "
            "singing, playing instruments, and dancing passionately on a baroque gold (#F2B84B) and obsidian (#0B080D) stage. "
            "Dynamic beat-synced camera cuts matching the track pulse. No text overlays, no watermarks."
        )
    else:
        concept_line = ""
        flow_prompt = (
            f'Photorealistic 35mm anamorphic cinema live-action sequence in vibrant full color matching "{title}" '
            "(ELEUSIS RADIO / Ariplantéater). Baroque warm gold (#F2B84B) and deep obsidian (#0B080D) accents, smooth cinematic "
            "camera motion synced to the music pulse, expressive anthropomorphic humanoid characters with realistic human skin, "
            "human eyes, porcine snout and porcine ears. No text overlays, no watermarks."
        )
    return f"""# 🎬 HOJA DE CUES · SUNO (`@drtapiavargas`) → GOOGLE FLOW ULTRA / VEO 3.1
- **Canción:** `{title}` (`{slug}`)
- **Fuente Suno:** `{source_name}` (https://suno.com/@drtapiavargas · `ELEUSIS RADIO`)
- **Duración:** `{format_mmss(duration_sec)}` (`{duration_sec:.2f} s`) · **Tempo:** `{bpm}`
- **Bloques Veo 3.1 de `8 s`:** `{blocks}` clips
- **Generado:** `{now_str}` (`$0` API){concept_line}

## Masters Listos para Google
- **Google Flow / Veo / YouTube (Video Master):** `{wav_name}` (`48 kHz · 24-bit PCM · -14 LUFS`)
- **Web / Jukebox `kuchiuyas.com`:** `{mp3_name}` (`44.1 kHz · 320 kbps · -14 LUFS`)
- **WhatsApp / Telegram / Preview Móvil:** `{m4a_name}` (`44.1 kHz · 128 kbps · -16 LUFS`)

## Guion de Montaje (Bloques de 8 s · Beat-Sync)
| Clip | Rango | Duración | Dirección Visual (`@flow-kuchiuyas-studio`) |
| :---: | :---: | :---: | :--- |
{rows_md}

## Prompt Base para Google Flow ULTRA (`$0` API)
```text
{flow_prompt}
```

## Ensamblaje Final con `ffmpeg` (Reemplazar audio de Flow por Master de Suno)
```bash
ffmpeg -y -i VIDEO_ENSAMBLADO_FLOW.mp4 -i "{wav_name}" \\
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -shortest \\
  "{slug}_MASTER_FINAL_SUNO_FLOW.mp4"
```
"""


def run_ffmpeg_masters(
    src: Path, out_dir: Path, slug: str, title: str
) -> tuple[Path, Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    wav_out = out_dir / f"{slug}_GOOGLE_FLOW_MASTER_48KHZ_24BIT.wav"
    mp3_out = out_dir / f"{slug}_STUDIO_320K.mp3"
    m4a_out = out_dir / f"{slug}_WHATSAPP_128K.m4a"

    meta_args = [
        "-metadata",
        f"title={title}",
        "-metadata",
        "artist=ELEUSIS RADIO (@drtapiavargas)",
        "-metadata",
        "album=Los Kuchiuyas · Suno AI",
        "-metadata",
        "comment=Suno https://suno.com/@drtapiavargas",
    ]

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(src),
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-c:a",
            "pcm_s24le",
            *meta_args,
            str(wav_out),
        ],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(src),
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "320k",
            *meta_args,
            str(mp3_out),
        ],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(src),
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            *meta_args,
            str(m4a_out),
        ],
        check=True,
        capture_output=True,
    )
    return wav_out, mp3_out, m4a_out


def publish_to_jukebox(
    mp3_path: Path, slug: str, title: str, subtitle: str, bpm: str, duration: str
) -> dict[str, Any]:
    PUBLIC_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    dest = PUBLIC_AUDIO_DIR / f"{slug}.mp3"
    shutil.copy2(mp3_path, dest)
    tracks = json.loads(TRACKS_JSON.read_text(encoding="utf-8"))
    entry = {
        "id": slug,
        "title": title,
        "subtitle": subtitle,
        "bpm": bpm,
        "duration": duration,
        "audio_url": f"/media/audio/{slug}.mp3",
    }
    updated = False
    for idx, t in enumerate(tracks):
        if t.get("id") == slug:
            tracks[idx] = entry
            updated = True
            break
    if not updated:
        tracks.insert(0, entry)
    TRACKS_JSON.write_text(
        json.dumps(tracks, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return {"action": "updated" if updated else "inserted", "dest": str(dest)}


def _resolve_gdrive_bin() -> str | None:
    found = shutil.which("gdrive")
    if found:
        return found
    fallback = Path("/Users/kuchimac/.gemini/antigravity/bin/gdrive")
    return str(fallback) if fallback.exists() else None


def _gdrive_ls(gdrive_bin: str, folder_id: str, env: dict[str, str]) -> list[dict[str, Any]]:
    res = subprocess.run(
        [gdrive_bin, "readonly", "ls", folder_id, "--max", "0", "--json"],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )
    if res.returncode != 0 or not res.stdout.strip():
        return []
    parsed = json.loads(res.stdout)
    return parsed if isinstance(parsed, list) else parsed.get("files", [])


def _gdrive_ensure_folder(
    gdrive_bin: str, name: str, parent_id: str, env: dict[str, str]
) -> tuple[str | None, str | None]:
    items = _gdrive_ls(gdrive_bin, parent_id, env)
    for it in items:
        if (
            it.get("name") == name
            and it.get("mimeType") == "application/vnd.google-apps.folder"
        ):
            return str(it["id"]), None

    res = subprocess.run(
        [gdrive_bin, "mutate", "mkdir", name, "--parent", parent_id, "--json"],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )
    if res.returncode != 0:
        return None, (res.stderr or res.stdout).strip()
    raw = res.stdout.strip()
    try:
        data = json.loads(raw)
        return str(data.get("id") or data.get("folder", {}).get("id")), None
    except Exception:
        m = re.search(r"\(ID:\s*([A-Za-z0-9_-]+)\)", raw)
        if m:
            return m.group(1), None
        return None, f"unparsed_mkdir_output: raw={raw[:180]}"


def sync_files_to_drive(
    files: list[Path],
    account: str = "drtvceo@gmail.com",
    subfolder: str | None = None,
) -> dict[str, Any]:
    import os

    gdrive_bin = _resolve_gdrive_bin()
    if not gdrive_bin:
        return {"status": "skipped_no_gdrive_cli"}

    env = dict(os.environ)
    env["AGY_ACCOUNT"] = account

    root_folder_id, err = _gdrive_ensure_folder(
        gdrive_bin, DRIVE_SUBFOLDER_NAME, DRIVE_HUB_ID, env
    )
    if not root_folder_id:
        return {
            "status": "error_create_root_folder",
            "account": account,
            "error": err,
        }

    target_folder_id = root_folder_id
    if subfolder:
        sub_id, sub_err = _gdrive_ensure_folder(gdrive_bin, subfolder, root_folder_id, env)
        if not sub_id:
            return {
                "status": "error_create_subfolder",
                "account": account,
                "root_folder_id": root_folder_id,
                "subfolder": subfolder,
                "error": sub_err,
            }
        target_folder_id = sub_id

    existing_by_name = {
        str(it.get("name")): str(it.get("id"))
        for it in _gdrive_ls(gdrive_bin, target_folder_id, env)
        if it.get("mimeType") != "application/vnd.google-apps.folder" and it.get("id")
    }

    synced = []
    for f in files:
        if not f.exists():
            synced.append({"file": f.name, "ok": False, "action": "missing_local"})
            continue
        existing_id = existing_by_name.get(f.name)
        if existing_id:
            cmd = [gdrive_bin, "mutate", "update", existing_id, str(f), "--json"]
            action = "updated"
        else:
            cmd = [
                gdrive_bin,
                "mutate",
                "upload",
                str(f),
                "--parent",
                target_folder_id,
                "--json",
            ]
            action = "uploaded"
        up = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=180)
        file_id = existing_id
        if up.returncode == 0 and up.stdout.strip():
            raw_up = up.stdout.strip()
            try:
                parsed = json.loads(raw_up)
                file_id = str(parsed.get("id") or existing_id or "")
            except Exception:
                m_id = re.search(r"\(ID:\s*([A-Za-z0-9_-]+)\)", raw_up)
                if m_id:
                    file_id = m_id.group(1)
        synced.append(
            {
                "file": f.name,
                "ok": up.returncode == 0,
                "action": action,
                "file_id": file_id,
                "detail": (up.stderr or up.stdout).strip()[:200] if up.returncode != 0 else "ok",
            }
        )

    all_ok = all(item.get("ok") for item in synced)
    return {
        "status": "OK" if all_ok else "partial_error",
        "account": account,
        "root_folder_id": root_folder_id,
        "folder_id": target_folder_id,
        "folder_name": f"{DRIVE_SUBFOLDER_NAME}/{subfolder}" if subfolder else DRIVE_SUBFOLDER_NAME,
        "synced": synced,
    }


def upload_to_drive(files: list[Path], account: str) -> dict[str, Any]:
    return sync_files_to_drive(files=files, account=account, subfolder=None)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Puente Suno AI (@drtapiavargas) -> Google Flow / Drive / Jukebox ($0 API)"
    )
    parser.add_argument("--input", required=True, help="Ruta del archivo de audio de Suno")
    parser.add_argument("--title", required=True, help="Título oficial de la canción")
    parser.add_argument(
        "--subtitle",
        default="Suno AI (@drtapiavargas · ELEUSIS RADIO)",
        help="Subtítulo para Jukebox web",
    )
    parser.add_argument("--bpm", default="Variable BPM", help="Tempo estimado (ej. '118 BPM')")
    parser.add_argument("--output-dir", default=None, help="Directorio de salida opcional")
    parser.add_argument(
        "--publish-jukebox",
        action="store_true",
        help="Copia el MP3 320k a public/media/audio/ y actualiza public/data/tracks.json",
    )
    parser.add_argument(
        "--upload-drive",
        action="store_true",
        help="Sube los masters y la hoja de cues al Hub de Google Drive vía gdrive CLI",
    )
    parser.add_argument(
        "--drive-account",
        default="drtvceo@gmail.com",
        help="Cuenta Google conectada para gdrive CLI (default: drtvceo@gmail.com)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Solo valida cortafuegos, inspecciona con ffprobe y calcula bloques de 8 s",
    )
    parser.add_argument(
        "--music-video-mode",
        action="store_true",
        help="Genera prompts de videoclip 35mm interpretado en cámara por personajes Kuchiuyas (letra libre)",
    )
    args = parser.parse_args()

    src = Path(args.input).expanduser().resolve()
    check_firewall(src)
    info = probe_audio(src)
    slug = slugify(args.title)
    out_dir = Path(args.output_dir).expanduser().resolve() if args.output_dir else DEFAULT_OUT_ROOT / slug
    blocks_8s = max(1, math.ceil(info["duration_sec"] / 8.0))

    summary: dict[str, Any] = {
        "status": "DRY_RUN_OK" if args.dry_run else "OK",
        "cost_usd": 0.0,
        "judicial_firewall": "PASS_ACTIVE_ZERO_MIX",
        "source_profile": "https://suno.com/@drtapiavargas",
        "input": str(src),
        "title": args.title,
        "slug": slug,
        "bpm": args.bpm,
        "audio_info": {
            "duration_sec": info["duration_sec"],
            "duration": info["duration"],
            "codec": info["codec"],
            "sample_rate_hz": info["sample_rate_hz"],
            "channels": info["channels"],
            "bitrate_kbps": info["bitrate_kbps"],
            "size_mb": info["size_mb"],
        },
        "google_flow_blocks_8s": blocks_8s,
        "output_dir": str(out_dir),
    }

    if args.dry_run:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    wav_out, mp3_out, m4a_out = run_ffmpeg_masters(src, out_dir, slug, args.title)
    cue_md = build_cue_sheet(
        title=args.title,
        slug=slug,
        source_name=src.name,
        bpm=args.bpm,
        duration_sec=info["duration_sec"],
        wav_name=wav_out.name,
        mp3_name=mp3_out.name,
        m4a_name=m4a_out.name,
        music_video_mode=args.music_video_mode,
    )
    cue_path = out_dir / f"{slug}_GOOGLE_FLOW_VIDEO_CUES.md"
    cue_path.write_text(cue_md, encoding="utf-8")

    summary["outputs"] = {
        "google_flow_wav": str(wav_out),
        "studio_mp3": str(mp3_out),
        "whatsapp_m4a": str(m4a_out),
        "cue_sheet_md": str(cue_path),
    }

    if args.publish_jukebox:
        summary["jukebox"] = publish_to_jukebox(
            mp3_out, slug, args.title, args.subtitle, args.bpm, info["duration"]
        )

    if args.upload_drive:
        summary["google_drive"] = upload_to_drive(
            [wav_out, mp3_out, m4a_out, cue_path], args.drive_account
        )

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
