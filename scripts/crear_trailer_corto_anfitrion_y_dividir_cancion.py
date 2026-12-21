#!/usr/bin/env python3
"""
1) Divide la canción maestra de 7:10 en 4 bloques modulares por acto (320 kbps / 48 kHz).
2) Sintetiza los 4 bloques del Anfitrión Misterioso sin Nombre (voz barítono grave estilo Orson Welles)
   mediante Voicebox local MLX ($0 API externa).
3) Construye el Audio y Video Tráiler Corto Oficial (~1:46) combinando:
   - Cama clásica muy suave (Elegía de Sombras) + voz del Anfitrión Misterioso
   - Explosión IN CRESCENDO desde el-anestesiologo-tema-cinematico.mp3 (riff + coro + solo)
   - Exclusivamente escenas de Beni, llano, pampa, ganado, caballos y Chelo + Diego Cruz juntos a caballo
   - Cierre con la pregunta puente al Capítulo 1: «¿Quién era Chelo Vargo Vergoglio?»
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
FULL_WAV = (
    ROOT
    / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
    / "01_MUSICA_Y_STEMS"
    / "01_EL_ANESTESIOLOGO_REMASTER_CINEMATICO_LIMPIO_MASTER_24BIT.wav"
)
CLASSICAL_WAV = (
    ROOT
    / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
    / "01_MUSICA_Y_STEMS"
    / "05_EL_ANESTESIOLOGO_VERSION_INSTRUMENTAL_CLASICA_ORQUESTAL_24BIT.wav"
)
TEMA_CINE_MP3 = ROOT / "public" / "media" / "audio" / "el-anestesiologo-tema-cinematico.mp3"
CLIPS_DIR = (
    ROOT
    / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
    / "04_ESCENAS_YOUTUBE_JINETES_CABALLO"
    / "01_CLIPS_CABALLO_Y_ESCENAS"
)

SPLIT_DIR = (
    ROOT
    / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
    / "01_MUSICA_Y_STEMS"
    / "08_CANCION_DIVIDIDA_POR_ACTOS"
)
AUDIOS_DIR = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO" / "02_AUDIOS_MUSA_Y_PRODUCTOS_DUALES"
OUT_MP3 = AUDIOS_DIR / "07_TRAILER_CORTO_ANFITRION_ORSON_WELLES_1m46.mp3"
OUT_M4A = AUDIOS_DIR / "07_TRAILER_CORTO_ANFITRION_ORSON_WELLES_1m46_WHATSAPP.m4a"
OUT_VIDEO = (
    ROOT
    / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
    / "04_ESCENAS_YOUTUBE_JINETES_CABALLO"
    / "EL_ANESTESIOLOGO_TRAILER_CORTO_ANFITRION_BENI_16x9.mp4"
)

VOICEBOX_URL = "http://127.0.0.1:17493/v1/audio/speech"
VOICE_PROFILE = "Narrador_Orson_Welles_V3_Clean_ES"

HOST_CUES: list[tuple[float, str]] = [
    (2.2, "No pregunten todavía quién soy, ni desde qué rincón les hablo."),
    (8.0, "Guarden mi voz; con el tiempo descubrirán mi lugar en esta tragedia."),
    (15.0, "Créanme una certeza: la historia de Chelo Vargo, El Anestesiólogo, es verdadera."),
    (22.5, "Ocurrió en una Bolivia mágica y feroz, donde el mito aún galopa."),
    (29.8, "Cuando nació, el destino rompió el molde para no volver a copiarlo."),
    (36.8, "Esta... es la historia de un colla que doblegó al Beni."),
    (95.5, "Pero antes de cabalgar por la pampa, volvamos al principio."),
    (101.0, "¿Quién era... Chelo Vargo Vergoglio?"),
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


def split_full_song_into_4_acts() -> None:
    SPLIT_DIR.mkdir(parents=True, exist_ok=True)
    parts = [
        ("01_PARTE_1_INTRO_Y_VERSO_SUCRE_1m07.mp3", 0.0, 67.3),
        ("02_PARTE_2_CORO_BENI_Y_ARIPLANTEATER_1m44.mp3", 108.6, 211.5),
        ("03_PARTE_3_DIEGO_CRUZ_MOCOVI_Y_SUCRE_1m20.mp3", 281.0, 360.5),
        ("04_PARTE_4_PANDEMIA_PROFECIA_Y_SOLO_FINAL_1m09.mp3", 360.5, 429.8),
    ]
    print("1/4 Dividiendo la canción de 7:10 en 4 bloques modulares por acto...", flush=True)
    for fname, s0, s1 in parts:
        dur = s1 - s0
        out_p = SPLIT_DIR / fname
        fo_st = max(0.5, dur - 2.0)
        af = f"atrim=start={s0:.2f}:end={s1:.2f},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.6,afade=t=out:st={fo_st:.2f}:d=2.0"
        run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(FULL_WAV),
                "-af",
                af,
                "-c:a",
                "libmp3lame",
                "-b:a",
                "320k",
                "-q:a",
                "0",
                "-ar",
                "48000",
                str(out_p),
            ],
            f"split {fname}",
        )
        print(f"    [OK] {fname} ({get_dur(out_p):.2f}s)", flush=True)


def synth_host_cue(text: str, out_wav: Path, idx: int) -> None:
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
    with urllib.request.urlopen(req, timeout=360) as resp:
        raw = resp.read()
    out_wav.write_bytes(raw)
    print(f"    [OK] Anfitrión bloque {idx + 1}/4 ({get_dur(out_wav):.2f}s, {len(raw) / 1024:.0f} KB)", flush=True)


def build_short_trailer_audio() -> tuple[float, float, float]:
    """Genera audio del Tráiler Corto (~1:46) y devuelve (total_dur, explosion_start, closing_start)."""
    AUDIOS_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="host_short_trailer_") as td:
        tmp = Path(td)
        print("2/4 Sintetizando 4 bloques del Anfitrión Misterioso (voz Orson Welles en Voicebox local)...", flush=True)

        polished_cues: list[tuple[float, Path, float]] = []
        prev_end = 0.0
        for idx, (target_t, text) in enumerate(HOST_CUES):
            raw_w = tmp / f"h_raw_{idx}.wav"
            pol_w = tmp / f"h_pol_{idx}.wav"
            synth_host_cue(text, raw_w, idx)
            af = (
                "aformat=sample_rates=48000:channel_layouts=stereo,"
                "asetrate=48000*0.895,aresample=48000,atempo=1.08,"
                "highpass=f=38:poles=2,"
                "equalizer=f=82:t=q:w=0.9:g=4.5,"
                "equalizer=f=150:t=q:w=1.1:g=2.2,"
                "equalizer=f=310:t=q:w=1.3:g=-2.8,"
                "equalizer=f=2500:t=q:w=1.2:g=2.4,"
                "equalizer=f=7200:t=q:w=2.0:g=-1.6,"
                "acompressor=threshold=-18dB:ratio=2.6:attack=10:release=140:knee=5:makeup=1.25,"
                "aecho=0.85:0.88:34:0.10,"
                "loudnorm=I=-14.5:TP=-1.5:LRA=8"
            )
            run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(raw_w), "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(pol_w)],
                f"polish host cue {idx}",
            )
            cdur = get_dur(pol_w)
            if idx < 6:
                st = max(target_t, prev_end + 0.85)
                prev_end = st + cdur
            else:
                st = 0.0  # placed dynamically right after the guitar climax cuts!
            polished_cues.append((st, pol_w, cdur))

        intro_len = max(46.0, prev_end + 1.8)
        explosion_start = intro_len - 1.2  # 1.2s crescendo crossfade

        # Build the cinematic rock explosion segment from el-anestesiologo-tema-cinematico.mp3
        # 00:18.0–00:34.0 (riff 16s) + 01:07.5–01:21.5 (coro Beni 14s) + 02:56.0–03:18.0 (solo final 22s)
        rock_seg = tmp / "rock_crescendo.wav"
        fc_rock = (
            "[0:a]atrim=start=18.0:end=34.0,asetpts=PTS-STARTPTS,volume=-1.2dB[r0];"
            "[0:a]atrim=start=67.5:end=81.5,asetpts=PTS-STARTPTS,volume=0.4dB[r1];"
            "[0:a]atrim=start=176.0:end=198.0,asetpts=PTS-STARTPTS,volume=1.2dB[r2];"
            "[r0][r1]acrossfade=d=0.6:c1=qsin:c2=qsin[x1];"
            "[x1][r2]acrossfade=d=0.6:c1=qsin:c2=qsin,"
            "afade=t=in:st=0:d=0.4,afade=t=out:st=49.5:d=1.3,"
            "aformat=sample_rates=48000:channel_layouts=stereo[rout]"
        )
        run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(TEMA_CINE_MP3), "-filter_complex", fc_rock, "-map", "[rout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(rock_seg)],
            "build rock explosion segment",
        )
        rock_dur = get_dur(rock_seg)
        closing_start = explosion_start + rock_dur - 0.8
        _, cue7_wav, cue7_dur = polished_cues[6]
        _, cue8_wav, cue8_dur = polished_cues[7]
        cue8_start = closing_start + 0.6 + cue7_dur + 0.9
        total_dur = cue8_start + cue8_dur + 3.0

        print(
            f"3/4 Mezclando Tráiler Corto ({total_dur:.1f}s | Intro clásica: 0–{explosion_start:.1f}s | "
            f"Explosión: {explosion_start:.1f}–{closing_start:.1f}s | Cierre Anfitrión: {closing_start:.1f}–{total_dur:.1f}s)...",
            flush=True,
        )

        # Build voice track (Blocks 0-5 in intro + Blocks 6-7 in closing)
        voice_full = tmp / "voice_full.wav"
        v_inputs: list[str] = []
        v_filters: list[str] = []
        v_labels: list[str] = []
        final_cues = [
            (polished_cues[0][0], polished_cues[0][1]),
            (polished_cues[1][0], polished_cues[1][1]),
            (polished_cues[2][0], polished_cues[2][1]),
            (polished_cues[3][0], polished_cues[3][1]),
            (polished_cues[4][0], polished_cues[4][1]),
            (polished_cues[5][0], polished_cues[5][1]),
            (closing_start + 0.6, cue7_wav),
            (cue8_start, cue8_wav),
        ]
        for idx, (st, cwav) in enumerate(final_cues):
            v_inputs += ["-i", str(cwav)]
            ms = int(round(st * 1000))
            v_labels.append(f"[v{idx}]")
            v_filters.append(f"[{idx}:a]adelay={ms}|{ms}[v{idx}]")
        v_filters.append(
            "".join(v_labels)
            + f"amix=inputs=8:duration=longest:normalize=0,apad=whole_dur={total_dur:.2f},atrim=0:{total_dur:.2f},"
            "aformat=sample_rates=48000:channel_layouts=stereo[vout]"
        )
        run(
            ["ffmpeg", "-y", "-v", "error", *v_inputs, "-filter_complex", ";".join(v_filters), "-map", "[vout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(voice_full)],
            "build host voice track",
        )

        # Build music bed: soft classical intro + rock explosion + quiet classical tail for closing question
        exp_ms = int(round(explosion_start * 1000))
        close_ms = int(round(closing_start * 1000))
        tail_len = max(6.0, total_dur - closing_start)
        music_bed = tmp / "music_bed.wav"
        fc_music = (
            f"[0:a]atrim=start=0:end={intro_len + 0.5:.2f},asetpts=PTS-STARTPTS,"
            f"equalizer=f=2400:t=q:w=1.0:g=-2.8,volume=0.28,"
            f"afade=t=in:st=0:d=0.6,afade=t=out:st={max(1.0, intro_len - 1.2):.2f}:d=1.6[m_intro];"
            f"[1:a]volume=0.92,adelay={exp_ms}|{exp_ms}[m_rock];"
            f"[0:a]atrim=start=0:end={tail_len:.2f},asetpts=PTS-STARTPTS,"
            f"volume=0.24,afade=t=in:st=0:d=0.8,afade=t=out:st={max(1.0, tail_len - 2.6):.2f}:d=2.6,"
            f"adelay={close_ms}|{close_ms}[m_tail];"
            f"[m_intro][m_rock][m_tail]amix=inputs=3:duration=longest:normalize=0,"
            f"apad=whole_dur={total_dur:.2f},atrim=0:{total_dur:.2f},"
            "aformat=sample_rates=48000:channel_layouts=stereo[mout]"
        )
        run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(CLASSICAL_WAV), "-i", str(rock_seg), "-filter_complex", fc_music, "-map", "[mout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(music_bed)],
            "build music bed",
        )

        # Mix voice upfront + gentle sidechain ducking over music bed
        mixed = tmp / "mixed.wav"
        fc_mix = (
            "[1:a]asplit=2[vsc][vmix];"
            "[0:a][vsc]sidechaincompress=threshold=0.018:ratio=4.0:attack=18:release=480:makeup=1.0[md];"
            "[vmix]volume=1.18[vf];"
            f"[md][vf]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={total_dur - 2.2:.2f}:d=2.2[out]"
        )
        run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(music_bed), "-i", str(voice_full), "-filter_complex", fc_mix, "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", str(mixed)],
            "mix short trailer",
        )

        # 2-pass EBU R128 (-14.0 LUFS / -1.0 dBTP)
        p1 = run(["ffmpeg", "-y", "-i", str(mixed), "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=10:print_format=json", "-f", "null", "-"], "ln1", capture=True)
        st = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', p1.stderr, re.DOTALL).group(0))
        ln = (
            f"loudnorm=I=-14.0:TP=-1.0:LRA=10:"
            f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
            f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
            f"offset={st['target_offset']}:linear=true"
        )
        run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(mixed), "-af", ln,
                "-c:a", "libmp3lame", "-b:a", "320k", "-q:a", "0", "-ar", "48000",
                "-id3v2_version", "3",
                "-metadata", "title=El Anestesiólogo — Tráiler Corto Oficial (Anfitrión Misterioso)",
                "-metadata", "artist=Los Kuchiuyas · Estudio MUSA",
                str(OUT_MP3),
            ],
            "export short trailer mp3",
        )
        run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(OUT_MP3),
                "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart",
                str(OUT_M4A),
            ],
            "export short trailer whatsapp m4a",
        )
    return get_dur(OUT_MP3), explosion_start, closing_start


def build_short_trailer_video(total_dur: float, explosion_start: float, closing_start: float) -> None:
    """
    EXCLUSIVAMENTE Beni, llano, pampa, ganado, caballos y Chelo + Diego Cruz juntos a caballo!
    Cero escenas urbanas, quirúrgicas o spoilers.
    """
    print(f"4/4 Montando Video Tráiler Corto Oficial 16:9 ({total_dur:.2f}s) — solo Beni, pampa, caballos y Chelo + Diego...", flush=True)

    # Phase 1: Intro (0 -> explosion_start) — wide Beni plain, horses & slow golden trots
    intro_dur = explosion_start
    intro_shots = [
        (0.22, "10_beni_ganado_pampa.mp4", 0.0, 1.00, False),
        (0.18, "11_jinete_caballo_negro_palmeras.mp4", 0.0, 1.02, False),
        (0.22, "04_dos_jinetes_sabana_palmeras.mp4", 0.0, 1.00, False),
        (0.19, "05_dos_jinetes_contraluz_galope.mp4", 0.0, 1.02, False),
        (0.19, "13_dos_jinetes_selva_verde_rifles.mp4", 0.0, 1.00, False),
    ]

    # Phase 2: Rock Explosion (explosion_start -> closing_start) — energetic cuts of BOTH riders galloping!
    rock_dur = closing_start - explosion_start
    rock_shots = [
        (0.11, "06_dos_jinetes_polvo_dorado.mp4", 0.0, 1.02, False),
        (0.11, "07_dos_jinetes_carga_caballeria.mp4", 0.0, 1.04, False),
        (0.10, "04_dos_jinetes_sabana_palmeras.mp4", 0.4, 1.10, True),
        (0.11, "12_dos_jinetes_atardecer_heroico.mp4", 0.0, 1.04, False),
        (0.10, "13_dos_jinetes_selva_verde_rifles.mp4", 0.4, 1.08, True),
        (0.09, "11_jinete_caballo_negro_palmeras.mp4", 0.0, 1.08, True),
        (0.10, "06_dos_jinetes_polvo_dorado.mp4", 0.5, 1.14, True),
        (0.09, "07_dos_jinetes_carga_caballeria.mp4", 0.4, 1.12, True),
        (0.10, "05_dos_jinetes_contraluz_galope.mp4", 0.2, 1.10, True),
        (0.09, "12_dos_jinetes_atardecer_heroico.mp4", 0.4, 1.12, True),
    ]

    # Phase 3: Closing question (closing_start -> total_dur) — lone calm sunset hero hold fading to black
    close_dur = max(4.0, total_dur - closing_start)
    close_shots = [
        (0.55, "12_dos_jinetes_atardecer_heroico.mp4", 0.0, 1.00, False),
        (0.45, "05_dos_jinetes_contraluz_galope.mp4", 0.0, 1.00, False),
    ]

    all_shots: list[tuple[float, str, float, float, bool]] = []
    for frac, name, st, z, hf in intro_shots:
        all_shots.append((intro_dur * frac, name, st, z, hf))
    for frac, name, st, z, hf in rock_shots:
        all_shots.append((rock_dur * frac, name, st, z, hf))
    for frac, name, st, z, hf in close_shots:
        all_shots.append((close_dur * frac, name, st, z, hf))

    with tempfile.TemporaryDirectory(prefix="short_vid_") as td:
        tmp = Path(td)
        segs: list[Path] = []
        for idx, (dur, fname, st, zoom, hflip) in enumerate(all_shots):
            src = CLIPS_DIR / fname
            sdur = get_dur(src)
            speed = 1.0
            if sdur < dur + 0.08:
                speed = max(0.40, (sdur - 0.1) / dur)
            elif st + dur > sdur - 0.08:
                st = max(0.0, sdur - dur - 0.08)

            filters = []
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
                cy = int(round((zh - H) * 0.36))
                filters.append(f"scale={zw}:{zh}:flags=lanczos,crop={W}:{H}:{cx}:{cy}")
            else:
                filters.append(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}")
            filters.append("eq=saturation=1.18:contrast=1.06:brightness=0.015")
            filters.append(f"fps={FPS},format=yuv420p")

            out_s = tmp / f"s_{idx:02d}.mp4"
            run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{st:.3f}", "-i", str(src), "-t", f"{dur:.3f}", "-an",
                    "-vf", ",".join(filters),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", str(FPS),
                    str(out_s),
                ],
                f"short seg {idx} {fname}",
            )
            segs.append(out_s)

        clist = tmp / "concat.txt"
        clist.write_text("\n".join(f"file '{p}'" for p in segs) + "\n", encoding="utf-8")
        raw_v = tmp / "raw.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(clist), "-c", "copy", str(raw_v)], "concat short")

        fo = max(1.0, total_dur - 2.6)
        run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(raw_v), "-i", str(OUT_MP3),
                "-map", "0:v:0", "-map", "1:a:0",
                "-vf", f"fade=t=in:st=0:d=0.6,fade=t=out:st={fo:.2f}:d=2.6,format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest",
                str(OUT_VIDEO),
            ],
            "mux short trailer",
        )

    t_close = max(10, int(total_dur - 5))
    mm_c, ss_c = divmod(t_close, 60)
    for lbl, ts in [("01_beni_intro", "00:00:08"), ("02_cabalgata_explosion", "00:01:02"), ("03_cierre_pregunta", f"00:{mm_c:02d}:{ss_c:02d}")]:
        run(
            ["ffmpeg", "-y", "-v", "error", "-ss", ts, "-i", str(OUT_VIDEO), "-frames:v", "1", "-q:v", "2", f"/tmp/verify_short_{lbl}.jpg"],
            f"short thumb {lbl}",
        )
    print(f"    [OK] Video Tráiler Corto listo: {OUT_VIDEO} ({OUT_VIDEO.stat().st_size / 1e6:.2f} MB, {get_dur(OUT_VIDEO):.2f}s)", flush=True)


def main() -> None:
    split_full_song_into_4_acts()
    total_dur, exp_st, close_st = build_short_trailer_audio()
    build_short_trailer_video(total_dur, exp_st, close_st)
    ev = run(["ffmpeg", "-i", str(OUT_MP3), "-af", "ebur128=peak=true", "-f", "null", "-"], "ebur128", capture=True)
    summary = [l.strip() for l in ev.stderr.splitlines() if any(k in l for k in ["I:", "LRA:", "Peak:"])][-3:]
    print("\n=== ¡TRÁILER CORTO OFICIAL + CANCIÓN DIVIDIDA EN 4 ACTOS LISTOS! ===")
    print("  EBU R128:", " | ".join(summary))
    print(f"  Video 16:9: {OUT_VIDEO}")
    print(f"  Audio 320k: {OUT_MP3}")
    print(f"  Audio M4A : {OUT_M4A}")


if __name__ == "__main__":
    main()
