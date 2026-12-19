#!/usr/bin/env python3
"""
Masterización de Estudio Cinema + Mejora de Vocalización (Mid/Side + 2-Pass EBU R128)
Fuente directa: 48 kHz PCM WAV sin compresión (cero pérdida doble MP3, cero palabras cortadas)
Costo API: $0 (100% ffmpeg local)
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path("/Users/kuchimac/Desktop/kuchiuyas.com")
WAV_MASTER = Path(
    "/Users/kuchimac/.gemini/antigravity/scratch/"
    "00_BOVEDA_CENTRAL_SAGA_KUCHIUYA_ARIPLANTEATER/"
    "10_MUSICA_SUNO_CANCIONES_STEMS_Y_VOCES/"
    "38_Suno_Relato_Epico_Cinematico_Drive2026.wav"
)
OUT_DIR = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO" / "02_AUDIOS_MUSA_Y_PRODUCTOS_DUALES"
OUT_MP3 = OUT_DIR / "02_PRODUCTO_A_TEMA_MUSICAL_CINEMATICO_GENERICO_3m20.mp3"
OUT_WAV = OUT_DIR / "02_PRODUCTO_A_TEMA_MUSICAL_CINEMATICO_GENERICO_3m20_MASTER_24BIT.wav"
BACKUP_MP3 = OUT_DIR / "02_PRODUCTO_A_TEMA_MUSICAL_CINEMATICO_GENERICO_3m20_ORIGINAL_BACKUP.mp3"


def run(cmd: list[str], desc: str, capture: bool = False) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        cmd,
        stdout=subprocess.PIPE if capture else subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if proc.returncode != 0:
        print(f"[ERROR] {desc}:\n{proc.stderr[-1800:]}", file=sys.stderr)
        sys.exit(1)
    return proc


def two_pass_loudnorm(in_wav: Path, out_wav: Path, out_mp3: Path, target_i: float = -14.0, target_tp: float = -1.0, target_lra: float = 8.5) -> dict:
    """Ejecuta normalización EBU R128 verdadera de 2 pasadas (lineal, sin bombeo) y exporta WAV 24-bit + MP3 320k."""
    p1 = run(
        [
            "ffmpeg", "-y", "-i", str(in_wav),
            "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json",
            "-f", "null", "-",
        ],
        "loudnorm pass 1",
        capture=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.DOTALL)
    if not m:
        print("[ERROR] No se pudo leer JSON de loudnorm pass 1", file=sys.stderr)
        sys.exit(1)
    stats = json.loads(m.group(0))

    ln_filter = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=summary"
    )

    # Export 24-bit / 48 kHz studio WAV
    run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(in_wav),
            "-af", ln_filter,
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
            str(out_wav),
        ],
        "export 24-bit WAV",
    )

    # Export 320 kbps / 48 kHz CBR MP3
    run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(out_wav),
            "-c:a", "libmp3lame", "-b:a", "320k", "-q:a", "0", "-ar", "48000",
            "-id3v2_version", "3",
            "-metadata", "title=El Anestesiólogo — Tema Musical Cinematográfico (Studio Vocal Master)",
            "-metadata", "artist=Los Kuchiuyas · Estudio MUSA",
            "-metadata", "album=El Anestesiólogo: El Colla que Doblegó al Beni (OST)",
            str(out_mp3),
        ],
        "export 320k MP3",
    )
    return stats


def master_producto_a() -> None:
    if not WAV_MASTER.is_file():
        print(f"[ERROR] Falta WAV maestro: {WAV_MASTER}", file=sys.stderr)
        sys.exit(1)

    if OUT_MP3.is_file() and not BACKUP_MP3.is_file():
        shutil.copy2(OUT_MP3, BACKUP_MP3)
        print(f"Respaldo preservado: {BACKUP_MP3.name}")

    # Cortes verificados exactamente en silencios/respiraciones musicales (0 palabras cortadas)
    # 0.0–67.2 (Intro + Verso 1 completo hasta "ni ante ninguna contienda")
    # 107.6–144.6 (Suspenso "cortante como cuchillo" + Coro 1 + "tragedia estilo Karamázov")
    # 165.4–211.5 (Ariplantéater + El Teniente + Coro "El único heredero")
    # 377.4–429.8 (Gran Clímax "El Colla que doblegó al Beni" + Mocoví + Solo final hasta acorde último)
    segs = [
        (0.0, 67.3),
        (108.6, 144.6),
        (165.6, 211.5),
        (377.4, 429.8),
    ]
    cf = 1.0
    net_dur = sum(s1 - s0 for s0, s1 in segs) - cf * (len(segs) - 1)
    fade_out_st = max(1.0, net_dur - 2.6)

    with tempfile.TemporaryDirectory(prefix="chelo_vocal_master_") as tmp:
        tmp_dir = Path(tmp)
        spliced_wav = tmp_dir / "spliced_raw.wav"
        sculpted_wav = tmp_dir / "sculpted_ms.wav"

        # 1. Clean lossless splice on musical phrase boundaries
        parts = []
        for idx, (s0, s1) in enumerate(segs):
            parts.append(f"[0:a]atrim=start={s0:.3f}:end={s1:.3f},asetpts=PTS-STARTPTS[s{idx}]")
        cur = "s0"
        for idx in range(1, len(segs)):
            nxt = f"x{idx}"
            parts.append(f"[{cur}][s{idx}]acrossfade=d={cf:.2f}:c1=qsin:c2=qsin[{nxt}]")
            cur = nxt
        parts.append(f"[{cur}]afade=t=in:st=0:d=0.35,afade=t=out:st={fade_out_st:.3f}:d=2.6[aout]")

        print("1/3 Empalmando 4 bloques sin cortes de palabra desde WAV 48 kHz sin compresión...")
        run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(WAV_MASTER),
                "-filter_complex", ";".join(parts),
                "-map", "[aout]",
                "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
                str(spliced_wav),
            ],
            "lossless splice",
        )

        # 2. True Mid/Side Vocalization Clarity + Cinema Soundstage Mastering
        # Split L/R -> Mid (0.5L + 0.5R) & Side (0.5L - 0.5R), sculpt separately, recombine L=M+S, R=M-S
        ms_fc = (
            "[0:a]asplit=2[in_m][in_s];"
            # MID: Voz protagonista nítida, articulación clara, cero barro 275Hz, de-ess 6.4kHz, cuerpo grave cálido
            "[in_m]pan=mono|c0=0.5*c0+0.5*c1,"
            "highpass=f=30:poles=2,"
            "equalizer=f=64:t=q:w=1.0:g=2.0,"
            "equalizer=f=275:t=q:w=1.3:g=-3.6,"
            "equalizer=f=520:t=q:w=1.4:g=-1.6,"
            "equalizer=f=2300:t=q:w=1.1:g=2.8,"
            "equalizer=f=3800:t=q:w=1.4:g=1.6,"
            "equalizer=f=6400:t=q:w=2.4:g=-2.6,"
            "equalizer=f=8600:t=q:w=2.0:g=-1.5,"
            "acompressor=threshold=-17dB:ratio=2.0:attack=12:release=120:knee=5:makeup=1.15[mid];"
            # SIDE: Guitarras y orquesta en abanico panorámico, bolsillo libre para la voz, aire sedoso 10.5kHz
            "[in_s]pan=mono|c0=0.5*c0-0.5*c1,"
            "highpass=f=130:poles=2,"
            "equalizer=f=300:t=q:w=1.2:g=-2.0,"
            "equalizer=f=1800:t=q:w=0.9:g=-2.5,"
            "equalizer=f=3100:t=q:w=1.2:g=-2.2,"
            "treble=g=2.2:f=10500:w=0.7,"
            "volume=1.14[side];"
            # Recombine exact L=M+S, R=M-S + subtle cohesive cinema glue limiter safety
            "[mid][side]amerge=inputs=2,"
            "pan=stereo|c0=c0+c1|c1=c0-c1,"
            "acompressor=threshold=-14dB:ratio=1.6:attack=22:release=160:knee=6:makeup=1.07[vout]"
        )
        print("2/3 Aplicando ingeniería Mid/Side (claridad vocal + profundidad sinfónica + de-essing)...")
        run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(spliced_wav),
                "-filter_complex", ms_fc,
                "-map", "[vout]",
                "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
                str(sculpted_wav),
            ],
            "mid-side vocal mastering",
        )

        # 3. Two-pass EBU R128 mastering (-14.0 LUFS / -1.0 dBTP)
        print("3/3 Ejecutando normalización EBU R128 de 2 pasadas (-14 LUFS, -1.0 dBTP) -> WAV 24-bit + MP3 320k...")
        two_pass_loudnorm(sculpted_wav, OUT_WAV, OUT_MP3, target_i=-14.0, target_tp=-1.0, target_lra=8.5)

    # Final verification
    v = run(["ffmpeg", "-i", str(OUT_MP3), "-af", "ebur128=peak=true", "-f", "null", "-"], "verify ebur128", capture=True)
    summary_lines = [l for l in v.stderr.splitlines() if any(k in l for k in ["I:", "LRA:", "Peak:"])]
    print("\n=== MASTER VOCAL & SONIDO COMPLETADO ===")
    print(f"  MP3 320k: {OUT_MP3} ({OUT_MP3.stat().st_size / 1e6:.2f} MB)")
    print(f"  WAV 24b : {OUT_WAV} ({OUT_WAV.stat().st_size / 1e6:.2f} MB)")
    print("  EBU R128:", " | ".join(s.strip() for s in summary_lines[-3:]))


if __name__ == "__main__":
    master_producto_a()
