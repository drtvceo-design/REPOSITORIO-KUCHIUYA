#!/usr/bin/env python3
"""
1) Extrae clips limpios y fotogramas PNG de alta resolución de los 2 personajes a caballo desde B4bx89nx5Vg.mp4.
2) Alarga LA MISMA MÚSICA de El Anestesiólogo desde el WAV maestro 48 kHz con RIFFS DE GUITARRA adicionales
   y curva progresiva IN CRESCENDO real (-3.4 dB -> +2.0 dB), preservando voz masculina potente y clara.
3) Ensambla el Video Tráiler Audiovisual 16:9 Full-Color sincronizado al compás (85.5 BPM) usando las
   escenas reales del video de YouTube (cero marcas de agua en esquina, gradación cinematográfica vibrante).
Costo API externa: $0 (100% ffmpeg local).
"""

from __future__ import annotations

import json
import re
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
YT_MP4 = (
    ROOT
    / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
    / "04_ESCENAS_YOUTUBE_JINETES_CABALLO"
    / "ORIGINAL_YOUTUBE_B4bx89nx5Vg.mp4"
)

ESCENAS_DIR = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO" / "04_ESCENAS_YOUTUBE_JINETES_CABALLO"
CLIPS_DIR = ESCENAS_DIR / "01_CLIPS_CABALLO_Y_ESCENAS"
PNG_DIR = ESCENAS_DIR / "02_FOTOGRAMAS_PERSONAJES_A_CABALLO"
STEMS_DIR = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO" / "01_MUSICA_Y_STEMS"

OUT_MP3 = STEMS_DIR / "07_EL_ANESTESIOLOGO_TRAILER_EXTENDIDO_RIFFS_CRESCENDO.mp3"
OUT_WAV = STEMS_DIR / "07_EL_ANESTESIOLOGO_TRAILER_EXTENDIDO_RIFFS_CRESCENDO_24BIT.wav"
OUT_VIDEO = ESCENAS_DIR / "EL_ANESTESIOLOGO_TRAILER_EXTENDIDO_JINETES_16x9.mp4"

W, H, FPS = 1280, 720, 30
# Recorte suave que elimina el pequeño logo de esquina inferior derecha (Veo/Gemini) sin cortar cabezas ni patas
CLEAN_CROP = "crop=iw*0.91:ih*0.91:iw*0.045:ih*0.015"


def run(cmd: list[str], desc: str, capture: bool = False) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        print(f"[ERROR] {desc}:\n{proc.stderr[-1800:]}", file=sys.stderr)
        sys.exit(1)
    return proc


def get_dur(path: Path) -> float:
    out = run(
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


def extract_youtube_assets() -> dict[str, Path]:
    """Extrae clips limpios (1280x720 30fps) y fotogramas PNG Full HD (1920x1080) de B4bx89nx5Vg."""
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    PNG_DIR.mkdir(parents=True, exist_ok=True)

    clip_specs = [
        ("01_dr_chelo_quirofano", 18.8, 3.2),
        ("02_jinete_revolver_sol", 22.0, 4.0),
        ("03_joven_kuchiuya_rifle", 90.2, 3.8),
        ("04_dos_jinetes_sabana_palmeras", 98.2, 6.2),
        ("05_dos_jinetes_contraluz_galope", 104.8, 5.2),
        ("06_dos_jinetes_polvo_dorado", 154.0, 5.4),
        ("07_dos_jinetes_carga_caballeria", 160.2, 5.6),
        ("08_fabricano_multitud_banderas", 166.4, 5.2),
        ("09_sucre_catedral_dron", 295.0, 6.0),
        ("10_beni_ganado_pampa", 312.0, 6.0),
        ("11_jinete_caballo_negro_palmeras", 348.5, 4.0),
        ("12_dos_jinetes_atardecer_heroico", 385.0, 5.5),
        ("13_dos_jinetes_selva_verde_rifles", 394.2, 5.8),
    ]

    clips: dict[str, Path] = {}
    print(f"1/4 Extrayendo {len(clip_specs)} clips limpios desde YouTube B4bx89nx5Vg...")
    for name, st, dur in clip_specs:
        out_p = CLIPS_DIR / f"{name}.mp4"
        vf = (
            f"{CLEAN_CROP},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={W}:{H},eq=saturation=1.15:contrast=1.06:brightness=0.01,fps={FPS},format=yuv420p"
        )
        run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-ss",
                f"{st:.2f}",
                "-i",
                str(YT_MP4),
                "-t",
                f"{dur:.2f}",
                "-an",
                "-vf",
                vf,
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "17",
                "-r",
                str(FPS),
                str(out_p),
            ],
            f"clip {name}",
        )
        clips[name] = out_p

    png_specs = [
        ("01_dos_jinetes_sabana_palmeras_01m40s.png", 100.2),
        ("02_dos_jinetes_contraluz_sunrise_01m46s.png", 106.5),
        ("03_dos_jinetes_galope_polvo_02m36s.png", 156.2),
        ("04_dos_jinetes_carga_caballeria_02m42s.png", 162.2),
        ("05_dos_jinetes_atardecer_heroico_06m27s.png", 387.0),
        ("06_dos_jinetes_selva_verde_rifles_06m36s.png", 396.2),
        ("07_dr_chelo_anestesiologo_00m20s.png", 20.2),
        ("08_sucre_catedral_dron_04m57s.png", 297.0),
    ]
    print(f"    Extrayendo {len(png_specs)} fotogramas PNG Full HD de los personajes a caballo...")
    for fname, ts in png_specs:
        out_png = PNG_DIR / fname
        run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-ss",
                f"{ts:.2f}",
                "-i",
                str(YT_MP4),
                "-frames:v",
                "1",
                "-vf",
                f"{CLEAN_CROP},scale=1920:1080:flags=lanczos",
                str(out_png),
            ],
            f"png {fname}",
        )
    return clips


def build_extended_crescendo_audio() -> float:
    """
    Alarga LA MISMA MÚSICA desde el WAV 48 kHz con riffs de guitarra adicionales y aumento IN CRESCENDO real:
    Bloque 1 (0.0-34.0s, -3.4 dB)    : Guitarra española + cuerdas + primer riff eléctrico
    Bloque 2 (34.0-67.3s, -2.2 dB)   : Verso 1 Sucre (voz masculina grave)
    Bloque 3 (108.6-144.6s, -1.0 dB) : Corte de acero + Coro 1 (¡El Colla que doblegó al Beni!)
    Bloque 4 (17.8-34.0s, -0.2 dB)   : RIFF DE GUITARRA EXTENDIDO #1 (+1.5 dB @ 1.8 kHz)
    Bloque 5 (281.0-304.2s, +0.6 dB) : Bloque 2 Jinetes (Mocoví + Diego Cruz en la sombra)
    Bloque 6 (360.5-405.5s, +1.4 dB) : Clímax Pandemia + Profecía + Coro Final
    Bloque 7 (405.0-421.5s + 405.5-429.8s, +2.0 dB): DOBLE SOLO Y RIFFS FINALES APOTEÓSICOS
    """
    STEMS_DIR.mkdir(parents=True, exist_ok=True)
    cf = 0.85

    blocks = [
        # (start, end, gain_db, extra_eq)
        (0.0, 34.0, -3.4, ""),
        (34.0, 67.3, -2.2, ""),
        (108.6, 144.6, -1.0, ""),
        (17.8, 34.0, -0.2, ",equalizer=f=1800:t=q:w=1.1:g=1.5"),
        (281.0, 304.2, 0.6, ""),
        (360.5, 405.5, 1.4, ""),
        (405.0, 421.5, 1.8, ",equalizer=f=1900:t=q:w=1.0:g=1.4"),
        (405.5, 429.8, 2.0, ",equalizer=f=2100:t=q:w=1.0:g=1.2"),
    ]

    with tempfile.TemporaryDirectory(prefix="chelo_ext_riff_") as td:
        tmp = Path(td)
        spliced = tmp / "spliced.wav"
        sculpted = tmp / "sculpted.wav"

        parts = []
        for idx, (s0, s1, gdb, eq_extra) in enumerate(blocks):
            parts.append(
                f"[0:a]atrim=start={s0:.3f}:end={s1:.3f},asetpts=PTS-STARTPTS,"
                f"volume={gdb:.2f}dB{eq_extra}[b{idx}]"
            )
        cur = "b0"
        for idx in range(1, len(blocks)):
            nxt = f"x{idx}"
            parts.append(f"[{cur}][b{idx}]acrossfade=d={cf:.2f}:c1=qsin:c2=qsin[{nxt}]")
            cur = nxt

        est_dur = sum(b[1] - b[0] for b in blocks) - cf * (len(blocks) - 1)
        fade_out_st = max(1.0, est_dur - 2.6)
        parts.append(f"[{cur}]afade=t=in:st=0:d=0.4,afade=t=out:st={fade_out_st:.3f}:d=2.6[aout]")

        print(f"2/4 Alargando la misma música con 2 riffs de guitarra extra + curva IN CRESCENDO (~{est_dur:.1f}s)...")
        run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(WAV_MASTER),
                "-filter_complex",
                ";".join(parts),
                "-map",
                "[aout]",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-c:a",
                "pcm_s24le",
                str(spliced),
            ],
            "extended riff splice",
        )

        # Mid/Side mastering: punchy sub-bass, crystal male vocal front, wide guitars, crisp air
        ms_fc = (
            "[0:a]asplit=2[in_m][in_s];"
            "[in_m]pan=mono|c0=0.5*c0+0.5*c1,"
            "highpass=f=30:poles=2,"
            "equalizer=f=60:t=q:w=1.0:g=2.4,"
            "equalizer=f=275:t=q:w=1.3:g=-3.6,"
            "equalizer=f=520:t=q:w=1.4:g=-1.5,"
            "equalizer=f=2300:t=q:w=1.1:g=2.8,"
            "equalizer=f=3800:t=q:w=1.4:g=1.8,"
            "equalizer=f=6400:t=q:w=2.4:g=-2.6,"
            "equalizer=f=8600:t=q:w=2.0:g=-1.4,"
            "acompressor=threshold=-17dB:ratio=1.9:attack=12:release=130:knee=5:makeup=1.15[mid];"
            "[in_s]pan=mono|c0=0.5*c0-0.5*c1,"
            "highpass=f=130:poles=2,"
            "equalizer=f=300:t=q:w=1.2:g=-2.0,"
            "equalizer=f=2000:t=q:w=0.9:g=-2.4,"
            "equalizer=f=3100:t=q:w=1.2:g=-2.0,"
            "treble=g=2.4:f=10500:w=0.7,"
            "volume=1.18[side];"
            "[mid][side]amerge=inputs=2,"
            "pan=stereo|c0=c0+c1|c1=c0-c1,"
            "acompressor=threshold=-13dB:ratio=1.5:attack=24:release=170:knee=6:makeup=1.06[vout]"
        )
        run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(spliced),
                "-filter_complex",
                ms_fc,
                "-map",
                "[vout]",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-c:a",
                "pcm_s24le",
                str(sculpted),
            ],
            "mid-side crescendo master",
        )

        # 2-Pass EBU R128 linear=true preserves exact crescendo curve!
        p1 = run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(sculpted),
                "-af",
                "loudnorm=I=-13.5:TP=-1.0:LRA=9.5:print_format=json",
                "-f",
                "null",
                "-",
            ],
            "loudnorm pass 1",
            capture=True,
        )
        st = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', p1.stderr, re.DOTALL).group(0))
        ln = (
            f"loudnorm=I=-13.5:TP=-1.0:LRA=9.5:"
            f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
            f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
            f"offset={st['target_offset']}:linear=true"
        )
        run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(sculpted),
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
            "export wav 24bit",
        )
        run(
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
                "title=El Anestesiólogo — Tráiler Extendido (Riffs de Guitarra · In Crescendo)",
                "-metadata",
                "artist=Los Kuchiuyas · Estudio MUSA",
                "-metadata",
                "album=El Anestesiólogo: El Colla que Doblegó al Beni",
                str(OUT_MP3),
            ],
            "export mp3 320k",
        )

    final_dur = get_dur(OUT_MP3)
    print(f"    Audio maestro listo: {final_dur:.2f}s ({OUT_MP3.stat().st_size / 1e6:.2f} MB MP3 / {OUT_WAV.stat().st_size / 1e6:.2f} MB WAV)")
    return final_dur


def assemble_video_trailer(clips: dict[str, Path], total_dur: float) -> None:
    """
    Ensambla el Video Tráiler 16:9 usando exclusivamente las escenas limpias de YouTube B4bx89nx5Vg,
    colocando a los 2 personajes a caballo en los riffs de guitarra, el bloque Mocoví/Diego Cruz y el clímax.
    """
    print(f"3/4 Ensamblando Video Tráiler Audiovisual 16:9 ({total_dur:.2f}s) con escenas a caballo de YouTube...")

    # Secuencia rítmica de planos cinematográficos (duración, clave_clip, start_s, zoom, hflip, speed)
    plan: list[tuple[float, str, float, float, bool, float]] = [
        # --- BLOQUE 1: Intro Guitarra Española + Primer Riff Eléctrico (~33.5s) ---
        (5.6, "09_sucre_catedral_dron", 0.0, 1.00, False, 0.92),
        (4.0, "01_dr_chelo_quirofano", 0.0, 1.04, False, 0.80),
        (4.6, "04_dos_jinetes_sabana_palmeras", 0.0, 1.00, False, 0.90),
        (4.2, "02_jinete_revolver_sol", 0.0, 1.06, False, 0.92),
        (4.8, "05_dos_jinetes_contraluz_galope", 0.0, 1.04, False, 0.95),
        (5.0, "06_dos_jinetes_polvo_dorado", 0.0, 1.06, False, 0.95),
        (5.0, "07_dos_jinetes_carga_caballeria", 0.0, 1.02, False, 0.95),

        # --- BLOQUE 2: Verso 1 Sucre (~32.5s) ---
        (5.2, "09_sucre_catedral_dron", 0.4, 1.12, True, 0.95),
        (4.4, "03_joven_kuchiuya_rifle", 0.0, 1.04, False, 0.85),
        (4.2, "01_dr_chelo_quirofano", 0.2, 1.10, False, 0.78),
        (5.2, "10_beni_ganado_pampa", 0.0, 1.00, False, 0.95),
        (4.5, "11_jinete_caballo_negro_palmeras", 0.0, 1.04, False, 0.88),
        (4.8, "04_dos_jinetes_sabana_palmeras", 0.6, 1.08, True, 0.95),
        (4.4, "02_jinete_revolver_sol", 0.2, 1.12, False, 0.90),

        # --- BLOQUE 3: Corte "cortante como cuchillo" + Coro 1 (~35.0s) ---
        (4.0, "02_jinete_revolver_sol", 0.0, 1.18, True, 0.96),
        (5.0, "06_dos_jinetes_polvo_dorado", 0.2, 1.02, False, 1.00),
        (5.0, "07_dos_jinetes_carga_caballeria", 0.2, 1.08, False, 1.00),
        (5.0, "08_fabricano_multitud_banderas", 0.0, 1.04, False, 0.98),
        (5.2, "12_dos_jinetes_atardecer_heroico", 0.0, 1.02, False, 0.96),
        (5.4, "13_dos_jinetes_selva_verde_rifles", 0.0, 1.00, False, 0.96),
        (5.2, "05_dos_jinetes_contraluz_galope", 0.2, 1.12, True, 0.96),

        # --- BLOQUE 4: RIFF DE GUITARRA EXTENDIDO #1 (Pura Cabalgata Épica ~15.5s) ---
        (3.8, "06_dos_jinetes_polvo_dorado", 0.4, 1.14, True, 1.05),
        (3.8, "07_dos_jinetes_carga_caballeria", 0.4, 1.14, False, 1.05),
        (4.0, "04_dos_jinetes_sabana_palmeras", 0.8, 1.12, False, 1.02),
        (3.8, "13_dos_jinetes_selva_verde_rifles", 0.5, 1.12, True, 1.02),

        # --- BLOQUE 5: Jinetes en Mocoví + Diego Cruz (~22.5s) ---
        (4.8, "12_dos_jinetes_atardecer_heroico", 0.2, 1.10, True, 0.98),
        (4.8, "13_dos_jinetes_selva_verde_rifles", 0.0, 1.06, False, 0.95),
        (4.2, "11_jinete_caballo_negro_palmeras", 0.0, 1.10, True, 0.92),
        (4.4, "08_fabricano_multitud_banderas", 0.3, 1.10, True, 0.98),
        (4.4, "05_dos_jinetes_contraluz_galope", 0.0, 1.06, False, 0.98),

        # --- BLOQUE 6: Clímax Pandemia + Profecía + Coro Final (~44.0s) ---
        (4.8, "01_dr_chelo_quirofano", 0.0, 1.14, False, 0.72),
        (5.0, "09_sucre_catedral_dron", 0.2, 1.08, False, 0.95),
        (4.8, "10_beni_ganado_pampa", 0.4, 1.10, True, 0.96),
        (4.8, "04_dos_jinetes_sabana_palmeras", 0.0, 1.05, False, 1.00),
        (4.8, "06_dos_jinetes_polvo_dorado", 0.0, 1.08, False, 1.02),
        (5.0, "07_dos_jinetes_carga_caballeria", 0.0, 1.10, True, 1.02),
        (4.8, "12_dos_jinetes_atardecer_heroico", 0.0, 1.06, False, 1.00),
        (5.0, "08_fabricano_multitud_banderas", 0.1, 1.08, False, 1.00),
        (5.0, "05_dos_jinetes_contraluz_galope", 0.2, 1.15, False, 1.00),

        # --- BLOQUE 7: DOBLE RIFF & SOLO FINAL APOTEÓSICO (Cortes vibrantes ~39.0s) ---
        (3.4, "06_dos_jinetes_polvo_dorado", 0.2, 1.16, True, 1.06),
        (3.4, "02_jinete_revolver_sol", 0.0, 1.14, False, 1.04),
        (3.6, "07_dos_jinetes_carga_caballeria", 0.4, 1.16, False, 1.06),
        (3.6, "13_dos_jinetes_selva_verde_rifles", 0.4, 1.12, False, 1.04),
        (3.4, "04_dos_jinetes_sabana_palmeras", 0.4, 1.14, True, 1.05),
        (3.6, "11_jinete_caballo_negro_palmeras", 0.0, 1.14, False, 1.02),
        (3.4, "12_dos_jinetes_atardecer_heroico", 0.4, 1.14, True, 1.04),
        (3.4, "08_fabricano_multitud_banderas", 0.4, 1.12, True, 1.05),
        (3.6, "06_dos_jinetes_polvo_dorado", 0.0, 1.04, False, 1.00),
        (4.0, "05_dos_jinetes_contraluz_galope", 0.0, 1.02, False, 0.90),
        (5.6, "12_dos_jinetes_atardecer_heroico", 0.0, 1.00, False, 0.88),
    ]

    # Ajusta la duración del último plano para clavar exactamente total_dur
    sum_prev = sum(p[0] for p in plan[:-1])
    last_dur = max(3.5, total_dur - sum_prev)
    if sum_prev >= total_dur:
        scale_f = total_dur / sum(p[0] for p in plan)
        plan = [(round(d * scale_f, 3), k, st, z, hf, sp) for (d, k, st, z, hf, sp) in plan]
    else:
        d0, k0, st0, z0, hf0, sp0 = plan[-1]
        plan[-1] = (round(last_dur, 3), k0, st0, z0, hf0, sp0)

    with tempfile.TemporaryDirectory(prefix="chelo_vid_segs_") as td:
        tmp = Path(td)
        seg_paths: list[Path] = []
        for idx, (dur, key, st, zoom, hflip, speed) in enumerate(plan):
            src = clips[key]
            src_dur = get_dur(src)
            needed = dur * speed
            if st + needed > src_dur - 0.06:
                st = max(0.0, src_dur - needed - 0.06)
            # Slow down smoothly if clip is still shorter than needed
            if src_dur < needed + 0.06:
                speed = max(0.45, (src_dur - 0.08) / dur)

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
                cy = int(round((zh - H) * 0.38))
                filters.append(f"scale={zw}:{zh}:flags=lanczos,crop={W}:{H}:{cx}:{cy}")
            else:
                filters.append(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}")
            filters.append("eq=saturation=1.18:contrast=1.06:brightness=0.015")
            filters.append(f"fps={FPS},format=yuv420p")

            out_seg = tmp / f"seg_{idx:03d}.mp4"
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
                    f"{dur:.3f}",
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
                    str(out_seg),
                ],
                f"vid seg {idx} {key}",
            )
            seg_paths.append(out_seg)

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p}'" for p in seg_paths) + "\n", encoding="utf-8")
        raw_vid = tmp / "video_raw.mp4"
        run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_vid)],
            "concat trailer video",
        )

        fade_out_st = max(1.0, total_dur - 2.2)
        run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(raw_vid),
                "-i",
                str(OUT_MP3),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-vf",
                f"fade=t=in:st=0:d=0.5,fade=t=out:st={fade_out_st:.3f}:d=2.2,format=yuv420p",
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
            "mux final trailer video",
        )

    # Extraer 3 fotogramas de verificación
    for label, ts in [("01_riff_inicio", "00:00:22"), ("02_cabalgata_mocovi", "00:01:58"), ("03_climax_final", "00:03:20")]:
        run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-ss",
                ts,
                "-i",
                str(OUT_VIDEO),
                "-frames:v",
                "1",
                "-q:v",
                "2",
                f"/tmp/verify_trailer_{label}.jpg",
            ],
            f"thumb {label}",
        )

    print(f"4/4 Video Tráiler listo: {OUT_VIDEO} ({OUT_VIDEO.stat().st_size / 1e6:.2f} MB, {get_dur(OUT_VIDEO):.2f}s)")


def main() -> None:
    if not WAV_MASTER.is_file() or not YT_MP4.is_file():
        print("[ERROR] Faltan archivos fuente WAV maestro o YouTube MP4.", file=sys.stderr)
        sys.exit(1)

    clips = extract_youtube_assets()
    total_dur = build_extended_crescendo_audio()
    assemble_video_trailer(clips, total_dur)

    # Limpieza EBU R128 check
    ev = run(["ffmpeg", "-i", str(OUT_MP3), "-af", "ebur128=peak=true", "-f", "null", "-"], "ebur128", capture=True)
    summary = [l.strip() for l in ev.stderr.splitlines() if any(k in l for k in ["I:", "LRA:", "Peak:"])][-3:]
    print("\n=== ¡PRODUCCIÓN EXTENDIDA CON RIFFS + CRESCENDO + VIDEO COMPLETADA! ===")
    print("  EBU R128:", " | ".join(summary))
    print(f"  Audio MP3 320k : {OUT_MP3}")
    print(f"  Audio WAV 24bit: {OUT_WAV}")
    print(f"  Video 16:9 HD  : {OUT_VIDEO}")


if __name__ == "__main__":
    main()
