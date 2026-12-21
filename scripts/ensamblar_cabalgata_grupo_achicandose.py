#!/usr/bin/env python3
"""
Ensamblador del Arco de Cabalgata: «El Grupo Achicándose (7 → 5 → 4 → 2 → 1)»
Película / Serie: «El Anestesiólogo: El Colla que Doblegó al Beni» (1953–2020)

Características:
- Auto-actualizable: para cada plano usa automáticamente el clip de Google Flow ULTRA
  (26_cab_01_tropa_7_jinetes.mp4 .. 33_cab_08_solo_chelo_ocaso.mp4) si ya está en disco
  (conservando su sonido ambiente nativo), y si aún no se descargó cae limpiamente en los
  clips HD verificados de YouTube en 04_ESCENAS_YOUTUBE_JINETES_CABALLO/01_CLIPS_CABALLO_Y_ESCENAS/.
- Genera sonido ambiente orgánico multicapa (brisa de sabana filtrada + cascos de caballo
  sincronizados al ritmo de cada fase: tropa/galope -> dúo -> paso solitario + grillos al ocaso).
- Banda sonora dinámica que refleja el achicamiento del grupo:
    Fase 1 & 2 (tropa y dúo galopando) -> 02_PARTE_2_CORO_BENI_Y_ARIPLANTEATER_1m44.mp3
    Fase 3 (Chelo solo al ocaso)       -> crossfade 3.0s a 05_EL_ANESTESIOLOGO_VERSION_INSTRUMENTAL_CLASICA_ORQUESTAL.mp3
- Exporta:
    1) 3 secuencias maestras en la raíz de 07_SECUENCIAS_CABALGATA_GRUPO_ACHICANDOSE/
       - 01_SECUENCIA_GRUPO_ACHICANDOSE_AMBIENTE_Y_BANDA_SONORA.mp4
       - 02_SECUENCIA_GRUPO_ACHICANDOSE_SOLO_AMBIENTE.mp4
       - 03_SECUENCIA_GRUPO_ACHICANDOSE_SOLO_BANDA_SONORA.mp4
    2) 6 escenas modulares individuales × 3 pistas = 18 MP4s en 01_ESCENAS_MODULARES_3_PISTAS/
Costo API: $0 (100% ffmpeg + Python stdlib local).
"""

from __future__ import annotations

import math
import random
import re
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path("/Users/kuchimac/Desktop/kuchiuyas.com")
PELI = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
FLOW_DIR = PELI / "05_EXTERIORES_FLOW_ULTRA_CAP1"
YT_DIR = PELI / "04_ESCENAS_YOUTUBE_JINETES_CABALLO" / "01_CLIPS_CABALLO_Y_ESCENAS"
OUT_DIR = PELI / "07_SECUENCIAS_CABALGATA_GRUPO_ACHICANDOSE"
MOD_DIR = OUT_DIR / "01_ESCENAS_MODULARES_3_PISTAS"

SONG_BENI = (
    PELI
    / "01_MUSICA_Y_STEMS"
    / "08_CANCION_DIVIDIDA_POR_ACTOS"
    / "02_PARTE_2_CORO_BENI_Y_ARIPLANTEATER_1m44.mp3"
)
SONG_SOLO_CLASSICAL = (
    PELI
    / "01_MUSICA_Y_STEMS"
    / "05_EL_ANESTESIOLOGO_VERSION_INSTRUMENTAL_CLASICA_ORQUESTAL.mp3"
)

W, H, FPS = 1280, 720, 30
SR = 48000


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


def has_audio(path: Path) -> bool:
    out = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "csv=p=0",
            str(path),
        ],
        f"has_audio {path.name}",
        capture=True,
    ).stdout.strip()
    return bool(out)


def pick_source(flow_name: str, fallback_path: Path) -> tuple[Path, bool]:
    fp = FLOW_DIR / flow_name
    if fp.is_file() and fp.stat().st_size > 100_000:
        return fp, True
    return fallback_path, False


def synth_savanna_ambience_wav(
    out_wav: Path,
    duration: float,
    pace: str,
    seed: int = 1981,
    dusk_crickets: bool = False,
) -> None:
    """
    Genera una cama estéreo orgánica y suave (48 kHz, 16-bit) de viento en la sabana beniana
    (ruido marrón doblemente filtrado en graves/medios con oleaje estéreo lento y cero artefactos).
    Los clips nativos de Google Flow ULTRA conservan su audio real de cascos/agua/trueno.
    """
    rng = random.Random(seed)
    n_samples = int(round(duration * SR))

    # Nivel muy sutil acorde al impulso de cada fase (más abierto en tropa/galope, más sereno en solo)
    gain_map = {"troupe": 0.42, "gallop": 0.38, "trot": 0.32, "walk": 0.24}
    base_gain = gain_map.get(pace, 0.30)

    buf_l = [0.0] * n_samples
    buf_r = [0.0] * n_samples

    # 1. Brisa cálida de sabana (2 polos LP muy suaves) + suave aliento de pasto alto (banda media sutil)
    lp_l1 = lp_l2 = lp_l3 = 0.0
    lp_r1 = lp_r2 = lp_r3 = 0.0
    wind_alpha = 0.011 if not dusk_crickets else 0.008
    air_alpha = 0.045
    for i in range(n_samples):
        t = i / SR
        swell_l = 0.62 + 0.38 * math.sin(2.0 * math.pi * 0.13 * t + seed)
        swell_r = 0.62 + 0.38 * math.sin(2.0 * math.pi * 0.11 * t + seed + 1.55)
        nl = rng.uniform(-1.0, 1.0)
        nr = rng.uniform(-1.0, 1.0)
        lp_l1 += wind_alpha * (nl - lp_l1)
        lp_l2 += wind_alpha * (lp_l1 - lp_l2)
        lp_l3 += air_alpha * (nl - lp_l3)
        lp_r1 += wind_alpha * (nr - lp_r1)
        lp_r2 += wind_alpha * (lp_r1 - lp_r2)
        lp_r3 += air_alpha * (nr - lp_r3)
        buf_l[i] = (lp_l2 * 1.15 + (lp_l3 - lp_l2) * 0.08) * base_gain * swell_l
        buf_r[i] = (lp_r2 * 1.15 + (lp_r3 - lp_r2) * 0.08) * base_gain * swell_r

    # Fade in/out suave en los bordes para concatenación sin clics
    fade_n = min(int(0.32 * SR), n_samples // 4)
    for i in range(fade_n):
        w = i / max(1, fade_n)
        buf_l[i] *= w
        buf_r[i] *= w
        buf_l[n_samples - 1 - i] *= w
        buf_r[n_samples - 1 - i] *= w

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray(n_samples * 4)
        for i in range(n_samples):
            sl = max(-32767, min(32767, int(buf_l[i] * 32767.0)))
            sr_ = max(-32767, min(32767, int(buf_r[i] * 32767.0)))
            struct.pack_into("<hh", frames, i * 4, sl, sr_)
        wf.writeframes(frames)


def render_video_seg(
    src: Path,
    out_v: Path,
    dur: float,
    start: float,
    zoom: float,
    hflip: bool,
    cy_bias: float,
    warm_grade: bool = True,
    max_src_end: float | None = None,
) -> float:
    sdur = get_dur(src)
    if max_src_end is not None:
        sdur = min(sdur, max_src_end)
    avail = max(0.5, sdur - start - 0.06)
    speed = 1.0
    in_dur = dur
    if avail < dur:
        speed = max(0.50, avail / dur)
        in_dur = avail

    vf: list[str] = []
    if abs(speed - 1.0) > 0.005:
        vf.append(f"setpts=PTS/{speed:.4f}")
    if hflip:
        vf.append("hflip")
    if zoom > 1.01:
        zw = int(round(W * zoom))
        zh = int(round(H * zoom))
        zw += zw % 2
        zh += zh % 2
        cx = (zw - W) // 2
        cy = max(0, min(zh - H, int(round((zh - H) * cy_bias))))
        vf.append(f"scale={zw}:{zh}:flags=lanczos,crop={W}:{H}:{cx}:{cy}")
    else:
        vf.append(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}")

    if warm_grade:
        vf.append("eq=saturation=1.15:contrast=1.06:brightness=0.012")
        vf.append("colorbalance=rs=0.025:gs=0.008:bs=-0.025")
    vf.append(f"fps={FPS},tpad=stop_mode=clone:stop_duration=0.4,trim=0:{dur:.3f},setpts=PTS-STARTPTS,format=yuv420p")

    run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-ss",
            f"{start:.3f}",
            "-i",
            str(src),
            "-t",
            f"{in_dur + 0.15:.3f}",
            "-an",
            "-vf",
            ",".join(vf),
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
            str(out_v),
        ],
        f"render seg {out_v.name}",
    )
    return get_dur(out_v)


def extract_or_build_ambient(src: Path, out_amb: Path, dur: float, start: float, pace: str, seed: int, dusk: bool) -> str:
    if has_audio(src):
        fo = max(0.4, dur - 0.5)
        run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-ss",
                f"{start:.3f}",
                "-i",
                str(src),
                "-t",
                f"{dur:.3f}",
                "-af",
                f"aresample={SR},apad=whole_dur={dur:.3f},atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
                f"loudnorm=I=-18:TP=-1.5:LRA=9,afade=t=in:st=0:d=0.25,afade=t=out:st={fo:.2f}:d=0.45",
                "-ar",
                str(SR),
                "-ac",
                "2",
                "-c:a",
                "pcm_s16le",
                str(out_amb),
            ],
            f"native amb {src.name}",
        )
        return "Flow nativo"
    else:
        synth_savanna_ambience_wav(out_amb, dur, pace=pace, seed=seed, dusk_crickets=dusk)
        return f"Sabana orgánica ({pace})"


def loudnorm_two_pass(in_wav: Path, out_wav: Path, target_i: float = -14.0) -> None:
    p1 = run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(in_wav),
            "-af",
            f"loudnorm=I={target_i}:TP=-1.0:LRA=9:print_format=json",
            "-f",
            "null",
            "-",
        ],
        "loudnorm pass1",
        capture=True,
    )
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', p1.stderr, re.DOTALL)
    if not m:
        run(["ffmpeg", "-y", "-v", "error", "-i", str(in_wav), "-af", f"loudnorm=I={target_i}:TP=-1.0:LRA=9", str(out_wav)], "ln fallback")
        return
    st = __import__("json").loads(m.group(0))
    ln = (
        f"loudnorm=I={target_i}:TP=-1.0:LRA=9:"
        f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
        f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
        f"offset={st['target_offset']}:linear=true"
    )
    run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(in_wav), "-af", ln, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)],
        "loudnorm pass2",
    )


def mux_video_audio(video_in: Path, audio_in: Path, out_mp4: Path, dur: float, fade_vid: bool = True) -> None:
    fo = max(0.8, dur - 1.8)
    args = ["ffmpeg", "-y", "-v", "error", "-i", str(video_in), "-i", str(audio_in), "-map", "0:v:0", "-map", "1:a:0"]
    if fade_vid:
        args += ["-vf", f"fade=t=in:st=0:d=0.6,fade=t=out:st={fo:.2f}:d=1.8,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p"]
    else:
        args += ["-c:v", "copy"]
    args += ["-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-movflags", "+faststart", "-shortest", str(out_mp4)]
    run(args, f"mux {out_mp4.name}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    MOD_DIR.mkdir(parents=True, exist_ok=True)

    # Planos del arco completo: Fase 1 (Tropa) -> Fase 2 (Dúo Chelo & Diego) -> Fase 3 (Solo Chelo)
    # Cada entrada: (slug_mod, phase, flow_file, yt_fallback, dur, start, zoom, hflip, cy_bias, pace, dusk, mod_label)
    timeline = [
        # --- FASE 1: TROPA / GRUPO GRANDE EN EL BENI ---
        ("01_FASE1_TROPA_EN_MARCHA", 1, "26_cab_01_tropa_7_jinetes.mp4", YT_DIR / "08_fabricano_multitud_banderas.mp4", 6.2, 0.0, 1.00, False, 0.48, "troupe", False, "Fase 1 · Tropa en marcha"),
        ("01_FASE1_TROPA_EN_MARCHA", 1, "27_cab_02_tropa_5_cruce_rio.mp4", YT_DIR / "10_beni_ganado_pampa.mp4", 5.2, 0.0, 1.02, False, 0.50, "troupe", False, "Fase 1 · Cruce de sabana"),
        ("02_FASE1_GRUPO_REDUCIDO_TORMENTA", 1, "28_cab_03_tropa_4_tormenta.mp4", YT_DIR / "08_fabricano_multitud_banderas.mp4", 4.6, 1.2, 1.15, True, 0.44, "trot", False, "Fase 1 · Grupo reducido"),
        # --- FASE 2: DÚO CHELO & DIEGO — MÚLTIPLES VISTAS Y GALOPE ---
        ("03_FASE2_DUO_SABANA_Y_DRON", 2, "29_cab_04_duo_dron_alto.mp4", YT_DIR / "04_dos_jinetes_sabana_palmeras.mp4", 6.0, 0.0, 1.00, False, 0.46, "gallop", False, "Fase 2 · Dúo sabana abierta"),
        ("04_FASE2_DUO_GALOPE_POLVO_DORADO", 2, "30_cab_05_duo_perfil_lateral.mp4", YT_DIR / "06_dos_jinetes_polvo_dorado.mp4", 5.8, 0.0, 1.02, False, 0.44, "gallop", False, "Fase 2 · Dúo galope polvo"),
        ("04_FASE2_DUO_GALOPE_POLVO_DORADO", 2, "29_cab_04_duo_dron_alto.mp4", YT_DIR / "07_dos_jinetes_carga_caballeria.mp4", 5.4, 0.0, 1.03, False, 0.45, "gallop", False, "Fase 2 · Carga en llanura"),
        ("05_FASE2_DUO_SELVA_Y_ATARDECER", 2, "31_cab_06_duo_trasero_sol.mp4", YT_DIR / "13_dos_jinetes_selva_verde_rifles.mp4", 5.0, 0.0, 1.04, False, 0.45, "trot", False, "Fase 2 · Selva verde"),
        ("05_FASE2_DUO_SELVA_Y_ATARDECER", 2, "32_cab_07_separacion_dos_a_uno.mp4", YT_DIR / "05_dos_jinetes_contraluz_galope.mp4", 5.2, 0.0, 1.02, False, 0.46, "trot", True, "Fase 2 · Contraluz/Separación"),
        ("05_FASE2_DUO_SELVA_Y_ATARDECER", 2, "31_cab_06_duo_trasero_sol.mp4", YT_DIR / "12_dos_jinetes_atardecer_heroico.mp4", 4.6, 0.0, 1.02, False, 0.42, "trot", True, "Fase 2 · Atardecer heroico"),
        # --- FASE 3: SOLO 1 JINETE — DR. CHELO VARGO (cabello negro; no usar 11_jinete_caballo_negro que es Diego Cruz café claro) ---
        ("06_FASE3_SOLO_CHELO_CABALLO_NEGRO", 3, "33_cab_08_solo_chelo_ocaso.mp4", YT_DIR / "02_jinete_revolver_sol.mp4", 4.0, 0.0, 1.02, False, 0.42, "walk", True, "Fase 3 · Silueta solitaria al sol"),
        ("06_FASE3_SOLO_CHELO_CABALLO_NEGRO", 3, "33_cab_08_solo_chelo_ocaso.mp4", YT_DIR / "01_dr_chelo_quirofano.mp4", 3.2, 0.0, 1.06, False, 0.36, "walk", True, "Fase 3 · Dr. Chelo (cabello negro)"),
        ("06_FASE3_SOLO_CHELO_CABALLO_NEGRO", 3, "33_cab_08_solo_chelo_ocaso.mp4", YT_DIR / "02_jinete_revolver_sol.mp4", 3.8, 0.2, 1.14, True, 0.38, "walk", True, "Fase 3 · Ocaso solitario final"),
    ]

    print("=== Montando Arco de Cabalgata: Grupo Achicándose (7 → 5 → 4 → 2 → 1) ===", flush=True)
    flow_hits = 0

    with tempfile.TemporaryDirectory(prefix="cabalgata_arc_") as td:
        tmp = Path(td)
        seg_videos: list[Path] = []
        seg_ambs: list[Path] = []
        seg_durs: list[float] = []
        mod_groups: dict[str, list[tuple[Path, Path, float, int]]] = {}

        t_cursor = 0.0
        phase3_start = None

        for idx, (slug, phase, flow_name, fb, dur, st, z, hf, cy, pace, dusk, label) in enumerate(timeline):
            src, is_flow = pick_source(flow_name, fb)
            if is_flow:
                flow_hits += 1
            out_v = tmp / f"v_{idx:02d}.mp4"
            out_a = tmp / f"a_{idx:02d}.wav"
            max_end = 2.05 if (not is_flow and fb.name == "11_jinete_caballo_negro_palmeras.mp4") else None
            real_dur = render_video_seg(src, out_v, dur, st, z, hf, cy, max_src_end=max_end)
            amb_src = extract_or_build_ambient(src, out_a, real_dur, st, pace, seed=1980 + idx * 17, dusk=dusk)

            if phase == 3 and phase3_start is None:
                phase3_start = t_cursor
            t_cursor += real_dur

            seg_videos.append(out_v)
            seg_ambs.append(out_a)
            seg_durs.append(real_dur)
            mod_groups.setdefault(slug, []).append((out_v, out_a, real_dur, phase))
            tag = "FLOW ULTRA" if is_flow else "Local HD"
            print(f"  [OK] Plano {idx + 1:02d}/{len(timeline)} ({tag}) · {label} ({real_dur:.2f}s | {amb_src})", flush=True)

        total_dur = sum(seg_durs)
        p3_start = phase3_start if phase3_start is not None else total_dur * 0.72
        print(f"\nDuración total: {total_dur:.2f} s | Transición musical Fase 1-2 → Fase 3 (Solo): {p3_start:.2f} s | Clips Flow en disco: {flow_hits}/{len(timeline)}", flush=True)

        # Concatenar video maestro
        vlist = tmp / "vlist.txt"
        vlist.write_text("\n".join(f"file '{p}'" for p in seg_videos) + "\n", encoding="utf-8")
        master_v = tmp / "master_v.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(vlist), "-c", "copy", str(master_v)], "concat master video")

        # Concatenar ambiente maestro
        alist = tmp / "alist.txt"
        alist.write_text("\n".join(f"file '{p}'" for p in seg_ambs) + "\n", encoding="utf-8")
        master_amb_raw = tmp / "master_amb_raw.wav"
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(alist), "-c", "copy", str(master_amb_raw)], "concat master amb")
        master_amb = tmp / "master_amb.wav"
        loudnorm_two_pass(master_amb_raw, master_amb, target_i=-17.5)

        # Banda sonora dinámica: Coro épico del Beni (Fase 1 & 2) -> crossfade 2.6s tras frase completa ("que jamás será vencido") -> Cuerdas clásicas (Fase 3 solo)
        xfade = 2.6
        beni_end = 51.8
        solo_len = max(4.0, total_dur - beni_end + xfade + 1.5)
        master_song_raw = tmp / "master_song_raw.wav"
        fc_song = (
            f"[0:a]atrim=start=0:end={beni_end:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.6,aformat=sample_rates={SR}:channel_layouts=stereo[sb];"
            f"[1:a]atrim=start=0:end={solo_len:.3f},asetpts=PTS-STARTPTS,"
            f"aformat=sample_rates={SR}:channel_layouts=stereo[sc];"
            f"[sb][sc]acrossfade=d={xfade:.2f}:c1=qsin:c2=qsin,"
            f"apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},"
            f"afade=t=out:st={max(1.0, total_dur - 2.4):.2f}:d=2.4[sout]"
        )
        run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(SONG_BENI), "-i", str(SONG_SOLO_CLASSICAL), "-filter_complex", fc_song, "-map", "[sout]", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(master_song_raw)],
            "build dynamic soundtrack",
        )
        master_song = tmp / "master_song.wav"
        loudnorm_two_pass(master_song_raw, master_song, target_i=-14.5)

        # Mix Cine: Banda Sonora en primer plano + brisa orgánica suave por debajo
        master_mix_raw = tmp / "master_mix_raw.wav"
        fc_mix = (
            "[0:a]volume=0.92[m_s];"
            "[1:a]volume=0.34[m_a];"
            f"[m_s][m_a]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={max(1.0, total_dur - 2.2):.2f}:d=2.2[mout]"
        )
        run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(master_song), "-i", str(master_amb), "-filter_complex", fc_mix, "-map", "[mout]", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(master_mix_raw)],
            "build cine mix",
        )
        master_mix = tmp / "master_mix.wav"
        loudnorm_two_pass(master_mix_raw, master_mix, target_i=-14.0)

        # Exportar las 3 secuencias maestras
        m1 = OUT_DIR / "01_SECUENCIA_GRUPO_ACHICANDOSE_AMBIENTE_Y_BANDA_SONORA.mp4"
        m2 = OUT_DIR / "02_SECUENCIA_GRUPO_ACHICANDOSE_SOLO_AMBIENTE.mp4"
        m3 = OUT_DIR / "03_SECUENCIA_GRUPO_ACHICANDOSE_SOLO_BANDA_SONORA.mp4"
        mux_video_audio(master_v, master_mix, m1, total_dur, fade_vid=True)
        mux_video_audio(master_v, master_amb, m2, total_dur, fade_vid=True)
        mux_video_audio(master_v, master_song, m3, total_dur, fade_vid=True)
        print("\n=== 3 Secuencias Maestras Exportadas ===")
        for mp in (m1, m2, m3):
            print(f"  [OK] {mp.name} ({get_dur(mp):.2f}s, {mp.stat().st_size / 1e6:.2f} MB)")

        # Exportar 6 escenas modulares × 3 pistas = 18 clips en 01_ESCENAS_MODULARES_3_PISTAS/
        print("\n=== Exportando 6 Escenas Modulares × 3 Pistas (18 MP4s) ===", flush=True)
        mod_count = 0
        for s_idx, (slug, items) in enumerate(mod_groups.items()):
            mdur = sum(x[2] for x in items)
            mv_list = tmp / f"mv_{slug}.txt"
            mv_list.write_text("\n".join(f"file '{x[0]}'" for x in items) + "\n", encoding="utf-8")
            mv = tmp / f"mv_{slug}.mp4"
            run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(mv_list), "-c", "copy", str(mv)], f"mod v {slug}")

            ma_list = tmp / f"ma_{slug}.txt"
            ma_list.write_text("\n".join(f"file '{x[1]}'" for x in items) + "\n", encoding="utf-8")
            ma = tmp / f"ma_{slug}.wav"
            run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(ma_list), "-c", "copy", str(ma)], f"mod a {slug}")

            phase = items[0][3]
            src_song = SONG_SOLO_CLASSICAL if phase == 3 else SONG_BENI
            s_off = (s_idx * 14.0) % max(1.0, get_dur(src_song) - mdur - 1.0)
            ms = tmp / f"ms_{slug}.wav"
            fo_m = max(0.5, mdur - 0.8)
            run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-ss",
                    f"{s_off:.2f}",
                    "-t",
                    f"{mdur:.3f}",
                    "-i",
                    str(src_song),
                    "-af",
                    f"loudnorm=I=-14.5:TP=-1.2:LRA=9,afade=t=in:st=0:d=0.35,afade=t=out:st={fo_m:.2f}:d=0.75",
                    "-ar",
                    str(SR),
                    "-ac",
                    "2",
                    "-c:a",
                    "pcm_s16le",
                    str(ms),
                ],
                f"mod song {slug}",
            )

            mmix = tmp / f"mmix_{slug}.wav"
            run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-i",
                    str(ms),
                    "-i",
                    str(ma),
                    "-filter_complex",
                    "[0:a]volume=0.92[a];[1:a]volume=0.34[b];[a][b]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14.0:TP=-1.0:LRA=9[o]",
                    "-map",
                    "[o]",
                    "-ar",
                    str(SR),
                    "-ac",
                    "2",
                    "-c:a",
                    "pcm_s16le",
                    str(mmix),
                ],
                f"mod mix {slug}",
            )

            mux_video_audio(mv, ma, MOD_DIR / f"{slug}_AMBIENTE.mp4", mdur, fade_vid=False)
            mux_video_audio(mv, ms, MOD_DIR / f"{slug}_BANDA_SONORA.mp4", mdur, fade_vid=False)
            mux_video_audio(mv, mmix, MOD_DIR / f"{slug}_MIX_CINE.mp4", mdur, fade_vid=False)
            mod_count += 3
            print(f"  [OK] {slug} ({mdur:.1f}s) -> AMBIENTE + BANDA_SONORA + MIX_CINE")

        # Extraer 3 fotogramas de verificación del maestro
        t_mid = max(5.0, p3_start * 0.55)
        t_end = max(10.0, total_dur - 5.0)
        for lbl, ts in [("01_grupo", 3.0), ("02_duo", t_mid), ("03_solo", t_end)]:
            run(
                ["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(m1), "-frames:v", "1", "-q:v", "2", f"/tmp/verify_cab_{lbl}.jpg"],
                f"thumb {lbl}",
            )

    print(f"\n=== ¡COMPLETADO! 3 maestras + {mod_count} clips modulares en {OUT_DIR} ===")


if __name__ == "__main__":
    main()
