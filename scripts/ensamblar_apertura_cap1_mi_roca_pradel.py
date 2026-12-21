#!/usr/bin/env python3
"""
Ensamblador de la Apertura Real del Capítulo 1 — «Hacienda Mi Roca Pradel (1953)»
Película / Serie: «El Anestesiólogo: El Colla que Doblegó al Beni» (1953–2020)

Sincroniza los 3 exteriores Flow ULTRA ya en disco + 3 clips HD locales
exactamente contra 01_PARTE_1_INTRO_Y_VERSO_SUCRE_1m07.mp3 (67.30 s).
Salida: 1280x720, 30 fps, H.264 yuv420p, AAC 192k / 48 kHz, gradación cálida 35mm.
Costo API: $0 (100% ffmpeg local).
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path("/Users/kuchimac/Desktop/kuchiuyas.com")
PELI = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
FLOW_CAP1 = PELI / "05_EXTERIORES_FLOW_ULTRA_CAP1"
YT_CLIPS = PELI / "04_ESCENAS_YOUTUBE_JINETES_CABALLO" / "01_CLIPS_CABALLO_Y_ESCENAS"
AUDIO_ACT1 = (
    PELI
    / "01_MUSICA_Y_STEMS"
    / "08_CANCION_DIVIDIDA_POR_ACTOS"
    / "01_PARTE_1_INTRO_Y_VERSO_SUCRE_1m07.mp3"
)
OUT_VIDEO = FLOW_CAP1 / "CAP1_APERTURA_MI_ROCA_PRADEL_1953_16x9.mp4"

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
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            f"dur {path.name}",
            capture=True,
        ).stdout.strip()
    )


def main() -> None:
    if not AUDIO_ACT1.is_file():
        print(f"[ERROR] No existe audio Acto 1: {AUDIO_ACT1}", file=sys.stderr)
        sys.exit(1)

    target_dur = get_dur(AUDIO_ACT1)
    print(f"Montando Apertura Capítulo 1 (Mi Roca Pradel 1953) — duración objetivo: {target_dur:.2f}s", flush=True)

    # Secuencia editorial de 10 planos que suma exactamente 67.30 s (ajustada dinámicamente si varía audio_dur)
    # (peso_dur, ruta, inicio_s, zoom, hflip, cy_bias)
    base_shots = [
        (8.0, FLOW_CAP1 / "01_dron_mi_roca_pradel_1953.mp4", 0.0, 1.00, False, 0.50),
        (5.8, YT_CLIPS / "09_sucre_catedral_dron.mp4", 0.0, 1.02, False, 0.50),
        (7.8, FLOW_CAP1 / "02_campesinos_pututus_hacienda_1953.mp4", 0.0, 1.00, False, 0.50),
        (7.8, FLOW_CAP1 / "03_ventana_balcon_padre_chelo_1953.mp4", 0.0, 1.00, False, 0.45),
        (5.4, FLOW_CAP1 / "02_campesinos_pututus_hacienda_1953.mp4", 1.4, 1.18, False, 0.38),
        (4.4, YT_CLIPS / "03_joven_kuchiuya_rifle.mp4", 0.0, 1.04, False, 0.40),
        (7.2, FLOW_CAP1 / "03_ventana_balcon_padre_chelo_1953.mp4", 0.6, 1.18, False, 0.30),
        (6.6, FLOW_CAP1 / "01_dron_mi_roca_pradel_1953.mp4", 1.0, 1.16, True, 0.48),
        (6.2, YT_CLIPS / "04_dos_jinetes_sabana_palmeras.mp4", 0.0, 1.02, False, 0.45),
        (8.1, FLOW_CAP1 / "03_ventana_balcon_padre_chelo_1953.mp4", 0.2, 1.08, False, 0.35),
    ]

    weight_sum = sum(s[0] for s in base_shots)
    shots = [(w * target_dur / weight_sum, p, st, z, hf, cy) for (w, p, st, z, hf, cy) in base_shots]

    for _, p, *_ in shots:
        if not p.is_file():
            print(f"[ERROR] Falta clip fuente: {p}", file=sys.stderr)
            sys.exit(1)

    with tempfile.TemporaryDirectory(prefix="cap1_apertura_") as td:
        tmp = Path(td)
        segs: list[Path] = []

        for idx, (dur, src, st, zoom, hflip, cy_bias) in enumerate(shots):
            sdur = get_dur(src)
            avail = max(0.5, sdur - st - 0.06)
            speed = 1.0
            in_dur = dur
            if avail < dur:
                speed = max(0.65, avail / dur)
                in_dur = avail

            filters: list[str] = []
            if abs(speed - 1.0) > 0.005:
                filters.append(f"setpts=PTS/{speed:.4f}")
            if hflip:
                filters.append("hflip")

            if zoom > 1.01:
                zw = int(round(W * zoom))
                zh = int(round(H * zoom))
                zw += zw % 2
                zh += zh % 2
                cx = (zw - W) // 2
                cy = max(0, min(zh - H, int(round((zh - H) * cy_bias))))
                filters.append(f"scale={zw}:{zh}:flags=lanczos,crop={W}:{H}:{cx}:{cy}")
            else:
                filters.append(
                    f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
                )

            # Gradación cálida 35mm de época (1953)
            filters.append("eq=saturation=1.14:contrast=1.06:brightness=0.012")
            filters.append("colorbalance=rs=0.03:gs=0.01:bs=-0.03:rm=0.02:gm=0.005:bm=-0.02")
            filters.append(f"fps={FPS},tpad=stop_mode=clone:stop_duration=0.4,trim=0:{dur:.3f},setpts=PTS-STARTPTS,format=yuv420p")

            out_s = tmp / f"seg_{idx:02d}.mp4"
            run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-ss",
                    f"{st:.3f}",
                    "-i",
                    str(src),
                    "-t",
                    f"{in_dur + 0.15:.3f}",
                    "-an",
                    "-vf",
                    ",".join(filters),
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "18",
                    "-r",
                    str(FPS),
                    "-pix_fmt",
                    "yuv420p",
                    str(out_s),
                ],
                f"seg {idx:02d} {src.name}",
            )
            segs.append(out_s)
            print(f"  [OK] Plano {idx + 1:02d}/10 · {src.name} ({dur:.2f}s, zoom={zoom:.2f}x, vel={speed:.2f}x)", flush=True)

        clist = tmp / "concat.txt"
        clist.write_text("\n".join(f"file '{p}'" for p in segs) + "\n", encoding="utf-8")
        raw_v = tmp / "raw.mp4"
        run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(clist), "-c", "copy", str(raw_v)],
            "concat cap1",
        )

        fo_v = max(1.0, target_dur - 2.4)
        fo_a = max(1.0, target_dur - 2.0)
        run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(raw_v),
                "-i",
                str(AUDIO_ACT1),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-vf",
                f"fade=t=in:st=0:d=0.8,fade=t=out:st={fo_v:.2f}:d=2.4,format=yuv420p",
                "-af",
                f"loudnorm=I=-14.0:TP=-1.0:LRA=9,afade=t=in:st=0:d=0.4,afade=t=out:st={fo_a:.2f}:d=2.0",
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-movflags",
                "+faststart",
                "-shortest",
                str(OUT_VIDEO),
            ],
            "mux cap1 apertura",
        )

    final_dur = get_dur(OUT_VIDEO)
    size_mb = OUT_VIDEO.stat().st_size / 1e6
    print(f"\n[OK] Apertura Capítulo 1 ensamblada: {OUT_VIDEO}")
    print(f"     Duración: {final_dur:.2f} s | Tamaño: {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
