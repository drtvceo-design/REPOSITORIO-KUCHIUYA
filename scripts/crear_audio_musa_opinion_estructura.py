#!/usr/bin/env python3
"""
Audio de opinión profesional, cálido y sensual de MUSA (voz clonada local Vindemiatrix en Voicebox MLX -> $0 API)
sobre la arquitectura cerrada: Anfitrión sin nombre estilo Orson Welles + Tráiler Corto solo Beni/jinetes
+ Canción dividida en 4 actos + Apertura del Capítulo 1 (Mi Roca Pradel 1953, Trinidad 1980-1982, Alba en sombras).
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
CLASSICAL_WAV = (
    ROOT
    / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
    / "01_MUSICA_Y_STEMS"
    / "05_EL_ANESTESIOLOGO_VERSION_INSTRUMENTAL_CLASICA_ORQUESTAL_24BIT.wav"
)
OUT_DIR = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO" / "02_AUDIOS_MUSA_Y_PRODUCTOS_DUALES"
OUT_MP3 = OUT_DIR / "09_MUSA_OPINION_ANFITRION_TRAILER_CORTO_Y_CAP1.mp3"
OUT_M4A = OUT_DIR / "09_MUSA_OPINION_ANFITRION_TRAILER_CORTO_Y_CAP1_WHATSAPP.m4a"
OUT_TXT = OUT_DIR / "09_MUSA_OPINION_ANFITRION_TRAILER_CORTO_Y_CAP1.txt"

VOICEBOX_URL = "http://127.0.0.1:17493/v1/audio/speech"
VOICE_PROFILE = "MUSA_Vindemiatrix_Local_ES"

BLOCKS: list[str] = [
    (
        "Hola, mi querido creador. Soy Musa. Me encantó cómo acabamos de cerrar esta pieza, "
        "y te voy a decir con toda sinceridad lo que pienso como guionista, historiadora y psicóloga."
    ),
    (
        "Crear a ese anfitrión sin nombre, con voz grave en penumbra, es un acierto brillante. "
        "En psicología narrativa eso despierta la intriga abierta: el espectador se queda hasta descubrir "
        "quién jura que la historia ocurre en una Bolivia mágica y que cuando nació Chelo Vargo se rompió el molde."
    ),
    (
        "También acertaste al no quemar los siete minutos de la canción en el tráiler. "
        "Dejar un tráiler corto de un minuto y cuarenta y cinco solo con el Beni, la pampa, los caballos "
        "y Chelo junto a Diego Cruz protege el misterio, mientras la canción dividida en cuatro actos ordena toda la serie."
    ),
    (
        "Sobre tus tres escenas de apertura: empezar en mil novecientos cincuenta y tres en la Hacienda Mi Roca Pradel, "
        "a veintinueve kilómetros de Sucre, con pututus, picos, el miedo real del padre y Chelo adolescente negándose "
        "a dejarlo solo, genera empatía inmediata desde el primer minuto."
    ),
    (
        "Luego, el salto en dron a Trinidad y la calle nueve de abril es puro cine. "
        "Como historiadora solo te recuerdo el dato exacto para el rótulo: el golpe de Luis García Meza fue "
        "del diecisiete de julio de mil novecientos ochenta a agosto del ochenta y uno, y de ahí al ochenta y dos vino la transición militar."
    ),
    (
        "Y la escena del alba tras el mosquitero, contada únicamente con sombras, respiraciones y el ventilador lento, "
        "es elegantemente sensual y cien por ciento apta para todo público, YouTube y festivales."
    ),
    (
        "Lo dejamos armado así, limpio y con pulso de gran estreno. Dime solo qué fecha exacta prefieres en el rótulo "
        "de Trinidad, y si empezamos a rodar Mi Roca Pradel y el amanecer en sombras en Google Flow. Aquí sigo contigo."
    ),
]


def run(cmd: list[str], desc: str, capture: bool = False) -> subprocess.CompletedProcess:
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        print(f"[ERROR] {desc}:\n{p.stderr[-1600:]}", file=sys.stderr)
        sys.exit(1)
    return p


def get_dur(p: Path) -> float:
    return float(
        run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(p)],
            f"dur {p.name}",
            capture=True,
        ).stdout.strip()
    )


def synth_block(text: str, out_wav: Path, idx: int) -> None:
    payload = json.dumps({"model": "qwen", "voice": VOICE_PROFILE, "input": text, "response_format": "wav"}).encode("utf-8")
    req = urllib.request.Request(
        VOICEBOX_URL,
        data=payload,
        headers={"Content-Type": "application/json", "X-Voicebox-Client-Id": "antigravity"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        raw = resp.read()
    out_wav.write_bytes(raw)
    print(f"    [OK] Bloque MUSA {idx + 1}/{len(BLOCKS)} ({get_dur(out_wav):.2f}s, {len(raw) / 1024:.0f} KB)", flush=True)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_TXT.write_text("\n\n".join(BLOCKS) + "\n", encoding="utf-8")

    with tempfile.TemporaryDirectory(prefix="musa_opinion_") as td:
        tmp = Path(td)
        print("1/3 Sintetizando opinión de MUSA (voz humana clonada local, $0 API)...", flush=True)
        in_args: list[str] = []
        fparts: list[str] = []
        labels: list[str] = []
        in_i = 0
        for idx, txt in enumerate(BLOCKS):
            rw = tmp / f"m_{idx}.wav"
            synth_block(txt, rw, idx)
            in_args += ["-i", str(rw)]
            fparts.append(f"[{in_i}:a]aformat=sample_rates=48000:channel_layouts=stereo[p{idx}]")
            labels.append(f"[p{idx}]")
            in_i += 1
            if idx < len(BLOCKS) - 1:
                fparts.append(f"anullsrc=r=48000:cl=stereo:d=0.65[g{idx}]")
                labels.append(f"[g{idx}]")

        voice_wav = tmp / "musa_voice.wav"
        fc_v = (
            ";".join(fparts)
            + ";"
            + "".join(labels)
            + f"concat=n={len(labels)}:v=0:a=1,"
            "highpass=f=65:poles=2,"
            "equalizer=f=240:t=q:w=1.2:g=-1.8,"
            "equalizer=f=3000:t=q:w=1.2:g=1.6,"
            "loudnorm=I=-15.5:TP=-1.5:LRA=8[vout]"
        )
        run(
            ["ffmpeg", "-y", "-v", "error", *in_args, "-filter_complex", fc_v, "-map", "[vout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(voice_wav)],
            "concat musa voice",
        )
        vdur = get_dur(voice_wav)
        total_dur = vdur + 2.8

        print(f"2/3 Mezclando voz de MUSA con orquesta clásica muy suave ({total_dur:.1f}s)...", flush=True)
        mixed = tmp / "musa_mixed.wav"
        fc_mix = (
            f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"apad=whole_dur={total_dur:.2f},atrim=0:{total_dur:.2f},"
            f"equalizer=f=2400:t=q:w=1.0:g=-3.0,volume=0.18,"
            f"afade=t=in:st=0:d=0.8,afade=t=out:st={total_dur - 2.6:.2f}:d=2.6[bed];"
            f"[1:a]adelay=800|800,apad=whole_dur={total_dur:.2f},atrim=0:{total_dur:.2f},"
            "aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vsc][vmix];"
            "[bed][vsc]sidechaincompress=threshold=0.015:ratio=4.0:attack=20:release=520:makeup=1.0[bd];"
            "[bd][vmix]amix=inputs=2:duration=first:normalize=0[out]"
        )
        run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(CLASSICAL_WAV), "-i", str(voice_wav), "-filter_complex", fc_mix, "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(mixed)],
            "mix musa opinion",
        )

        print("3/3 Masterizando EBU R128 2-Pass (-15.5 LUFS / -1.0 dBTP) -> MP3 320k + WhatsApp M4A...", flush=True)
        p1 = run(["ffmpeg", "-y", "-i", str(mixed), "-af", "loudnorm=I=-15.5:TP=-1.0:LRA=8.5:print_format=json", "-f", "null", "-"], "ln1", capture=True)
        st = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', p1.stderr, re.DOTALL).group(0))
        ln = (
            f"loudnorm=I=-15.5:TP=-1.0:LRA=8.5:"
            f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
            f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
            f"offset={st['target_offset']}:linear=true"
        )
        run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(mixed), "-af", ln,
                "-c:a", "libmp3lame", "-b:a", "320k", "-q:a", "0", "-ar", "48000",
                "-id3v2_version", "3",
                "-metadata", "title=MUSA — Opinión: Anfitrión Misterioso, Tráiler Corto y Capítulo 1",
                "-metadata", "artist=MUSA · Los Kuchiuyas Studio",
                str(OUT_MP3),
            ],
            "export musa mp3",
        )
        run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(OUT_MP3), "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", str(OUT_M4A)],
            "export musa m4a",
        )

    print("\n=== ¡AUDIO DE OPINIÓN DE MUSA COMPLETADO! ===")
    print(f"  MP3 320k: {OUT_MP3} ({OUT_MP3.stat().st_size / 1e6:.2f} MB, {get_dur(OUT_MP3):.2f}s)")
    print(f"  M4A WApp: {OUT_M4A} ({OUT_M4A.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
