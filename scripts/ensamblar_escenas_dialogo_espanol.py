#!/usr/bin/env python3
"""
Auto-ensamblador de las 6 Escenas con Diálogo en Español (Personajes Cerdos Humanoides)
Película / Serie: «El Anestesiólogo: El Colla que Doblegó al Beni» (1953–2020)

Escanea 05_EXTERIORES_FLOW_ULTRA_CAP1/ buscando:
  40_dial_01_balcon_1953_padre_hijo.mp4
  41_dial_02_maestro_discipulo_1970.mp4
  42_dial_03_pacto_chelo_diego_1981.mp4
  43_dial_04_hospital_trinidad_chelo_rosa.mp4
  44_dial_05_quirofano_1996_chelo_elmer.mp4
  45_dial_06_prole_hijos_mesa_estancia.mp4

Por cada clip presente en disco genera en 09_ESCENAS_CON_DIALOGO_ESPANOL/:
  1) 01_LIMPIAS_DIALOGO/         -> Audio español original normalizado (-14.0 LUFS, claridad máxima)
  2) 02_CON_CUERDAS_SUTILES/     -> Con cuerdas clásicas atenuadas a -26 dB debajo del diálogo
Y concatena todas las escenas disponibles en:
  00_REEL_ESCENAS_DIALOGO_ESPANOL_16x9.mp4 (1280x720, 30 fps, H.264 yuv420p, AAC 192k / 48 kHz).
Costo API: $0 (100% ffmpeg local).
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path("/Users/kuchimac/Desktop/kuchiuyas.com")
PELI = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
FLOW_DIR = PELI / "05_EXTERIORES_FLOW_ULTRA_CAP1"
OUT_DIR = PELI / "09_ESCENAS_CON_DIALOGO_ESPANOL"
CLEAN_DIR = OUT_DIR / "01_LIMPIAS_DIALOGO"
SCORE_DIR = OUT_DIR / "02_CON_CUERDAS_SUTILES"
CLASSICAL = (
    PELI
    / "01_MUSICA_Y_STEMS"
    / "05_EL_ANESTESIOLOGO_VERSION_INSTRUMENTAL_CLASICA_ORQUESTAL.mp3"
)
REEL_OUT = OUT_DIR / "00_REEL_ESCENAS_DIALOGO_ESPANOL_16x9.mp4"

SCENES = [
    ("40_dial_01_balcon_1953_padre_hijo.mp4", "01_BALCON_1953_PADRE_E_HIJO", 0.0),
    ("41_dial_02_maestro_discipulo_1970.mp4", "02_MAESTRO_Y_DISCIPULO_1970", 12.0),
    ("42_dial_03_pacto_chelo_diego_1981.mp4", "03_PACTO_CHELO_Y_DIEGO_1981", 24.0),
    ("43_dial_04_hospital_trinidad_chelo_rosa.mp4", "04_HOSPITAL_TRINIDAD_1982_ROSA", 38.0),
    ("44_dial_05_quirofano_1996_chelo_elmer.mp4", "05_QUIROFANO_1996_DR_ELMER", 52.0),
    ("45_dial_06_prole_hijos_mesa_estancia.mp4", "06_PROLE_8_HIJOS_MESA_ESTANCIA", 68.0),
]

W, H, FPS = 1280, 720, 30


def run(cmd: list[str], desc: str, capture: bool = False) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        print(f"[ERROR] {desc}:\n{proc.stderr[-1800:]}", file=sys.stderr)
        sys.exit(1)
    return proc


def get_dur(path: Path) -> float:
    return float(
        run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            f"dur {path.name}",
            capture=True,
        ).stdout.strip()
    )


def has_audio(path: Path) -> bool:
    out = run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(path)],
        f"has_audio {path.name}",
        capture=True,
    ).stdout.strip()
    return bool(out)


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    SCORE_DIR.mkdir(parents=True, exist_ok=True)

    available = [(FLOW_DIR / fn, slug, off) for fn, slug, off in SCENES if (FLOW_DIR / fn).is_file()]
    if not available:
        print(f"[INFO] Aún no hay clips 40_dial_01..45_dial_06 descargados en {FLOW_DIR}.")
        print("       Descárgalos desde Google Flow ULTRA y vuelve a ejecutar este script.")
        return

    print(f"=== Procesando {len(available)}/6 escenas con diálogo en español ===", flush=True)
    scored_clips: list[Path] = []
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},format=yuv420p"

    for src, slug, offset in available:
        dur = get_dur(src)
        fo = max(0.4, dur - 0.5)
        out_clean = CLEAN_DIR / f"{slug}_DIALOGO_LIMPIO.mp4"
        out_score = SCORE_DIR / f"{slug}_CON_CUERDAS.mp4"

        if has_audio(src):
            af_clean = (
                "highpass=f=70,equalizer=f=2800:t=q:w=1.2:g=1.8,"
                f"loudnorm=I=-14.0:TP=-1.0:LRA=8,afade=t=in:st=0:d=0.15,afade=t=out:st={fo:.2f}:d=0.35"
            )
            run(
                [
                    "ffmpeg", "-y", "-v", "error", "-i", str(src),
                    "-vf", vf, "-af", af_clean,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                    str(out_clean),
                ],
                f"clean {slug}",
            )
            fc = (
                "[0:a]aresample=48000,highpass=f=70,equalizer=f=2800:t=q:w=1.2:g=1.8,"
                f"loudnorm=I=-14.0:TP=-1.0:LRA=8[dlg];"
                f"[1:a]aresample=48000,volume=-26dB,afade=t=in:st=0:d=0.4,afade=t=out:st={fo:.2f}:d=0.4[mus];"
                f"[dlg][mus]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={fo:.2f}:d=0.35[aout]"
            )
            run(
                [
                    "ffmpeg", "-y", "-v", "error", "-i", str(out_clean),
                    "-ss", f"{offset:.2f}", "-t", f"{dur:.2f}", "-i", str(CLASSICAL),
                    "-filter_complex", fc, "-map", "0:v:0", "-map", "[aout]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", str(out_score),
                ],
                f"score {slug}",
            )
        else:
            run(
                [
                    "ffmpeg", "-y", "-v", "error", "-i", str(src),
                    "-ss", f"{offset:.2f}", "-t", f"{dur:.2f}", "-i", str(CLASSICAL),
                    "-map", "0:v:0", "-map", "1:a:0", "-vf", vf,
                    "-af", f"loudnorm=I=-15:TP=-1.2:LRA=9,afade=t=out:st={fo:.2f}:d=0.4",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest",
                    str(out_clean),
                ],
                f"fallback {slug}",
            )
            run(["cp", str(out_clean), str(out_score)], f"copy {slug}")

        scored_clips.append(out_score)
        print(f"  [OK] {slug} ({dur:.2f}s) -> limpio + con cuerdas sutiles", flush=True)

    with tempfile.TemporaryDirectory(prefix="dial_reel_") as td:
        clist = Path(td) / "list.txt"
        clist.write_text("\n".join(f"file '{p}'" for p in scored_clips) + "\n", encoding="utf-8")
        run(
            [
                "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(clist),
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                str(REEL_OUT),
            ],
            "concat dialogue reel",
        )
    print(f"\n[OK] Reel de Diálogo en Español listo: {REEL_OUT} ({get_dur(REEL_OUT):.2f}s, {REEL_OUT.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
