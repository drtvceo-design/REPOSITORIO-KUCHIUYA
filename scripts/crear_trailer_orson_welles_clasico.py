#!/usr/bin/env python3
"""
Tráiler Narrado con Voz Estilo Orson Welles (Barítono Teatral Profundo en Español)
sobre la Versión Instrumental Clásica Orquestal Muy Suave («Elegía de Sombras», La menor · 85 BPM).
Motor de voz: Voicebox Local MLX (Qwen3-TTS 1.7B, perfil Narrador_Orson_Welles_ES) -> $0 API externa.
Mezcla y Masterización: FFmpeg 2-Pass EBU R128 (-15.0 LUFS / -1.0 dBTP).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path("/Users/kuchimac/Desktop/kuchiuyas.com")
MUSIC_WAV = (
    ROOT
    / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
    / "01_MUSICA_Y_STEMS"
    / "05_EL_ANESTESIOLOGO_VERSION_INSTRUMENTAL_CLASICA_ORQUESTAL_24BIT.wav"
)
OUT_DIR = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO" / "02_AUDIOS_MUSA_Y_PRODUCTOS_DUALES"
OUT_MP3 = OUT_DIR / "06_TRAILER_VOZ_ORSON_WELLES_MUSICA_CLASICA_SUAVE.mp3"
OUT_M4A = OUT_DIR / "06_TRAILER_VOZ_ORSON_WELLES_MUSICA_CLASICA_SUAVE_WHATSAPP.m4a"
OUT_WAV = OUT_DIR / "06_TRAILER_VOZ_ORSON_WELLES_MUSICA_CLASICA_SUAVE_24BIT.wav"
OUT_TXT = OUT_DIR / "06_TRAILER_VOZ_ORSON_WELLES_MUSICA_CLASICA_SUAVE.txt"

VOICEBOX_URL = "http://127.0.0.1:17493/v1/audio/speech"
VOICE_PROFILE = "Narrador_Orson_Welles_ES"

# 6 bloques teatrales sincronizados a los 3 actos de Elegía de Sombras (127.0s)
CUES: list[tuple[float, str]] = [
    (
        4.5,
        "En un rincón olvidado del mundo, donde el tiempo se detiene y el rostro humano jamás logra esconder lo que el alma calla...",
    ),
    (
        18.5,
        "nace una crónica de poder, ciencia y ambición sin límites. Desde los claustros blancos de Sucre en mil novecientos cincuenta y tres, hasta las selvas ardientes del Beni...",
    ),
    (
        39.0,
        "un médico solitario descubrió el secreto más peligroso de todos: quien gobierna el sueño de los hombres, gobierna también su destino.",
    ),
    (
        57.5,
        "Le llamaron El Anestesiólogo. El colla que doblegó al Beni. Junto a un viejo rastreador de Mocoví, levantó un imperio entre el bisturí y la pólvora, mientras ocho hijos heredaban la sombra de su apellido.",
    ),
    (
        85.5,
        "Porque los años pasan, los imperios caen, y la pandemia del año dos mil veinte apagó los monitores. Pero el silencio nunca cerró su leyenda.",
    ),
    (
        104.5,
        "Donde termina el juramento hipocrático, empieza el instinto animal. El Anestesiólogo. Serie película de Ariplantéater. Próximamente.",
    ),
]


def run_cmd(cmd: list[str], desc: str, capture: bool = False) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        print(f"[ERROR] {desc}:\n{proc.stderr[-1600:]}", file=sys.stderr)
        sys.exit(1)
    return proc


def get_dur(path: Path) -> float:
    out = run_cmd(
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
    return float(out)


def synth_cue(text: str, out_wav: Path, idx: int) -> float:
    payload = json.dumps(
        {
            "model": "qwen",
            "voice": VOICE_PROFILE,
            "input": text,
            "response_format": "wav",
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        VOICEBOX_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-Voicebox-Client-Id": "antigravity",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=240) as resp:
        data = resp.read()
    out_wav.write_bytes(data)
    dur = get_dur(out_wav)
    print(f"  [OK] Cue {idx + 1}/{len(CUES)} sintetizado ({dur:.2f}s, {len(data) / 1024:.0f} KB)", flush=True)
    return dur


def main() -> None:
    if not MUSIC_WAV.is_file():
        print(f"[ERROR] No existe música clásica: {MUSIC_WAV}", file=sys.stderr)
        sys.exit(1)

    music_dur = get_dur(MUSIC_WAV)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Guardar guion exacto
    script_lines = [
        "# GUION DE TRÁILER — VOZ BARÍTONO ESTILO ORSON WELLES + MÚSICA CLÁSICA MUY SUAVE",
        f"# Música: {MUSIC_WAV.name} ({music_dur:.2f}s · La menor · 85 BPM)",
        f"# Perfil Voicebox local ($0 API): {VOICE_PROFILE}",
        "",
    ]
    for i, (t0, txt) in enumerate(CUES, 1):
        script_lines.append(f"[{t0:05.1f}s] BLOQUE {i}: {txt}")
    OUT_TXT.write_text("\n".join(script_lines) + "\n", encoding="utf-8")

    with tempfile.TemporaryDirectory(prefix="welles_trailer_") as td:
        tmp = Path(td)
        cue_paths: list[tuple[float, Path, float]] = []

        print(f"1/3 Sintetizando {len(CUES)} bloques de voz barítono estilo Orson Welles en Voicebox local...", flush=True)
        prev_end = 0.0
        for idx, (target_start, txt) in enumerate(CUES):
            raw_wav = tmp / f"cue_raw_{idx:02d}.wav"
            clean_wav = tmp / f"cue_clean_{idx:02d}.wav"
            synth_cue(txt, raw_wav, idx)

            # Trim leading/trailing dead air and apply subtle theatrical Orson Welles baritone polish per cue
            run_cmd(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-i",
                    str(raw_wav),
                    "-af",
                    (
                        "aformat=sample_rates=48000:channel_layouts=stereo,"
                        "highpass=f=45:poles=2,"
                        "equalizer=f=105:t=q:w=1.0:g=3.2,"
                        "equalizer=f=310:t=q:w=1.3:g=-2.2,"
                        "equalizer=f=2700:t=q:w=1.2:g=2.2,"
                        "equalizer=f=7500:t=q:w=2.0:g=-1.4,"
                        "acompressor=threshold=-18dB:ratio=2.4:attack=10:release=140:knee=5:makeup=1.22,"
                        "aecho=0.85:0.88:28:0.07,"
                        "loudnorm=I=-15.5:TP=-1.5:LRA=8"
                    ),
                    "-ar",
                    "48000",
                    "-ac",
                    "2",
                    "-c:a",
                    "pcm_s24le",
                    str(clean_wav),
                ],
                f"polish cue {idx}",
            )
            cdur = get_dur(clean_wav)
            # Ensure clean cinematic pause (>= 2.2s) after previous cue so nothing ever overlaps
            actual_start = max(target_start, prev_end + 2.2)
            prev_end = actual_start + cdur
            cue_paths.append((actual_start, clean_wav, cdur))
            print(f"       -> Posición en línea de tiempo: {actual_start:.1f}s – {prev_end:.1f}s", flush=True)

        total_dur = max(music_dur, prev_end + 5.0)
        print(f"2/3 Mezclando voz Orson Welles al frente + música clásica muy suave (duración total {total_dur:.1f}s)...", flush=True)

        # Build continuous voice track padded to total_dur
        voice_track = tmp / "voice_full.wav"
        v_inputs: list[str] = []
        v_filters: list[str] = []
        v_labels: list[str] = []
        for idx, (st, cwav, _) in enumerate(cue_paths):
            v_inputs += ["-i", str(cwav)]
            ms = int(round(st * 1000))
            lbl = f"v{idx}"
            v_labels.append(f"[{lbl}]")
            v_filters.append(f"[{idx}:a]adelay={ms}|{ms}[{lbl}]")

        v_filters.append(
            "".join(v_labels)
            + f"amix=inputs={len(cue_paths)}:duration=longest:normalize=0,"
            f"apad=whole_dur={total_dur:.2f},atrim=0:{total_dur:.2f},"
            "aformat=sample_rates=48000:channel_layouts=stereo[vout]"
        )
        run_cmd(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                *v_inputs,
                "-filter_complex",
                ";".join(v_filters),
                "-map",
                "[vout]",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-c:a",
                "pcm_s24le",
                str(voice_track),
            ],
            "assemble voice track",
        )

        # Mix voice upfront (1.0) with ULTRA-SOFT classical orchestral bed (volume 0.24 ≈ -12.4 dB + gentle sidechain ducking down to ~-19 dB during speech!)
        mixed_raw = tmp / "mixed_raw.wav"
        fade_out_st = max(1.0, total_dur - 3.5)
        fc_mix = (
            "[1:a]asplit=2[vsc][vmix];"
            "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"apad=whole_dur={total_dur:.2f},atrim=0:{total_dur:.2f},"
            "equalizer=f=2400:t=q:w=1.0:g=-2.8,"
            "volume=0.26[m_soft];"
            "[m_soft][vsc]sidechaincompress=threshold=0.015:ratio=4.5:attack=18:release=520:makeup=1.0[m_ducked];"
            "[vmix]volume=1.18[v_front];"
            f"[m_ducked][v_front]amix=inputs=2:duration=first:normalize=0,"
            f"afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_st:.2f}:d=3.5[mix]"
        )
        run_cmd(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(MUSIC_WAV),
                "-i",
                str(voice_track),
                "-filter_complex",
                fc_mix,
                "-map",
                "[mix]",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-c:a",
                "pcm_s24le",
                str(mixed_raw),
            ],
            "mix welles + soft classical",
        )

        # 3. 2-Pass EBU R128 mastering (-15.0 LUFS / -1.0 dBTP) -> WAV 24-bit + MP3 320k + M4A WhatsApp
        print("3/3 Masterizando EBU R128 2-Pass (-15.0 LUFS / -1.0 dBTP) -> WAV 24-bit + MP3 320k + M4A WhatsApp...", flush=True)
        p1 = run_cmd(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(mixed_raw),
                "-af",
                "loudnorm=I=-15.0:TP=-1.0:LRA=10:print_format=json",
                "-f",
                "null",
                "-",
            ],
            "loudnorm pass 1",
            capture=True,
        )
        st = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', p1.stderr, re.DOTALL).group(0))
        ln = (
            f"loudnorm=I=-15.0:TP=-1.0:LRA=10:"
            f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
            f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
            f"offset={st['target_offset']}:linear=true"
        )
        run_cmd(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(mixed_raw),
                "-af",
                ln,
                "-ar",
                "48000",
                "-ac",
                "2",
                "-c:a",
                "pcm_s24le",
                str(OUT_WAV),
            ],
            "export 24bit wav",
        )
        run_cmd(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(OUT_WAV),
                "-c:a",
                "libmp3lame",
                "-b:a",
                "320k",
                "-q:a",
                "0",
                "-ar",
                "48000",
                "-id3v2_version",
                "3",
                "-metadata",
                "title=El Anestesiólogo — Tráiler Narrado (Voz Estilo Orson Welles & Orquesta Clásica Suave)",
                "-metadata",
                "artist=Los Kuchiuyas · Estudio MUSA",
                str(OUT_MP3),
            ],
            "export 320k mp3",
        )
        run_cmd(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(OUT_WAV),
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                "-ar",
                "44100",
                "-movflags",
                "+faststart",
                str(OUT_M4A),
            ],
            "export whatsapp m4a",
        )

    print("\n=== ¡TRÁILER ORSON WELLES + ORQUESTA CLÁSICA SUAVE COMPLETADO! ===")
    print(f"  MP3 320k: {OUT_MP3} ({OUT_MP3.stat().st_size / 1e6:.2f} MB, {get_dur(OUT_MP3):.2f}s)")
    print(f"  M4A WApp: {OUT_M4A} ({OUT_M4A.stat().st_size / 1e6:.2f} MB)")
    print(f"  WAV 24b : {OUT_WAV} ({OUT_WAV.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
