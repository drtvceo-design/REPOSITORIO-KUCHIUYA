#!/usr/bin/env python3
"""
Ensamblador cinematográfico Full-Color sincronizado al ritmo (134 BPM)
Proyecto: «El Escándalo — Ni con Viagra se le Levanta (La Secretaria Resuelve)»
Audio maestro: Flow Music (Lyria 4) · Video: Google Flow ULTRA + Clips Originales + Retratos PNG
Costo API externo: $0 (100% ffmpeg local)
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path("/Users/kuchimac/Desktop/kuchiuyas.com")
PROJ_DIR = BASE_DIR / "07_KITS_CRECIMIENTO" / "VIDEO_LA_SECRETARIA_DEL_CORRAL"
ORIG_DIR = (
    BASE_DIR
    / "06_FUENTE_ECOSISTEMA_KUCHIUYAS"
    / "00_ESTUDIO_CENTRAL_KUCHIUYAS_IMAGEN_Y_VIDEO"
    / "02_NFTS_SERIE_1_IMAGENES_Y_VIDEOS"
)
REF_DIR = PROJ_DIR / "01_REFERENCIAS"
FLOW_DIR = PROJ_DIR / "03_CLIPS_FLOW_ULTRA"
AUDIO_MASTER = PROJ_DIR / "02_AUDIO" / "el_escandalo_flow_music.mp3"
OUT_16x9 = PROJ_DIR / "EL_ESCANDALO_LA_SECRETARIA_FULL_COLOR_16x9.mp4"
OUT_9x16 = PROJ_DIR / "EL_ESCANDALO_LA_SECRETARIA_REEL_9x16.mp4"
PREV_DIR = PROJ_DIR / "04_PREVIEWS"

FPS = 30
W, H = 1280, 720
TOTAL_DUR = 218.5  # 3:38.5 (termina limpio tras el golpe final de bronces 3:37-3:38)


def run_ffmpeg(cmd: list[str], desc: str) -> None:
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print(f"[ERROR] {desc}:\n{res.stderr[-1800:]}", file=sys.stderr)
        sys.exit(1)


def get_duration(path: Path) -> float:
    res = subprocess.run(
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
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        return float(res.stdout.strip())
    except ValueError:
        return 8.0


def build_flow_segment(
    src: Path,
    out: Path,
    start: float,
    dur: float,
    zoom: float = 1.0,
    x_bias: float = 0.5,
    y_bias: float = 0.45,
    speed: float = 1.0,
    hflip: bool = False,
) -> None:
    """Extrae segmento de clip Flow ULTRA 16:9 full-color con grade cálido y punch opcional."""
    src_dur = get_duration(src)
    needed_src = dur * speed
    if start + needed_src > src_dur - 0.08:
        start = max(0.0, src_dur - needed_src - 0.08)

    filters = []
    if abs(speed - 1.0) > 0.005:
        filters.append(f"setpts=PTS/{speed:.4f}")
    if hflip:
        filters.append("hflip")
    if zoom > 1.01:
        zw = int(round(W * zoom))
        zh = int(round(H * zoom))
        # Ensure even
        zw += zw % 2
        zh += zh % 2
        cx = int(round((zw - W) * x_bias))
        cy = int(round((zh - H) * y_bias))
        filters.append(f"scale={zw}:{zh}:flags=lanczos")
        filters.append(f"crop={W}:{H}:{cx}:{cy}")
    else:
        filters.append(f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos")
        filters.append(f"crop={W}:{H}")

    filters.append("eq=saturation=1.18:contrast=1.05:brightness=0.015")
    filters.append(f"fps={FPS},format=yuv420p")

    cmd = [
        "ffmpeg",
        "-y",
        "-ss",
        f"{start:.3f}",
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
        str(out),
    ]
    run_ffmpeg(cmd, f"flow segment {out.name}")


def build_square_clip_segment(
    src: Path,
    out: Path,
    start: float,
    dur: float,
    crop_bottom_wm: bool = True,
    speed: float = 1.0,
    hflip: bool = False,
    full_bleed: bool = False,
) -> None:
    """
    Convierte los clips cuadrados originales del usuario (480x480 o 720x720) a 1280x720 Full Color:
    - Elimina 100% la marca de agua inferior recortando el 16% inferior (y preservando rostro/ojos/boca).
    - Compone el plano nítido sobre un fondo bokeh full-color animado del mismo clip (cero barras negras)
      o hace punch-in 16:9 dinámico cuando full_bleed=True.
    """
    src_dur = get_duration(src)
    needed_src = dur * speed
    if start + needed_src > src_dur - 0.08:
        start = max(0.0, src_dur - needed_src - 0.08)

    # Crop watermark from bottom while preserving upper face & expressive mouth
    crop_expr = "crop=iw:ih*0.80:0:ih*0.03" if crop_bottom_wm else "crop=iw:ih*0.92:0:ih*0.02"
    pre = [crop_expr]
    if abs(speed - 1.0) > 0.005:
        pre.append(f"setpts=PTS/{speed:.4f}")
    if hflip:
        pre.append("hflip")
    pre.append("eq=saturation=1.24:contrast=1.07:brightness=0.02")
    pre_chain = ",".join(pre)

    if full_bleed:
        vf = (
            f"{pre_chain},"
            f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.28,"
            f"unsharp=3:3:0.55:3:3:0.0,fps={FPS},format=yuv420p"
        )
        cmd = [
            "ffmpeg",
            "-y",
            "-ss",
            f"{start:.3f}",
            "-i",
            str(src),
            "-t",
            f"{dur:.3f}",
            "-an",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-r",
            str(FPS),
            str(out),
        ]
    else:
        # Sharp foreground centered (900x720) with subtle golden cinema edge over vivid blurred full-color wings
        fc = (
            f"[0:v]{pre_chain},split=2[bg0][fg0];"
            f"[bg0]scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,"
            f"crop={W}:{H},gblur=sigma=24,eq=brightness=-0.06:saturation=1.35[bg];"
            f"[fg0]scale=-2:{H}:flags=lanczos,unsharp=3:3:0.65:3:3:0.0,"
            f"pad=iw+6:{H}:3:0:color=#F2B84B@0.85[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2:shortest=1,fps={FPS},format=yuv420p[vout]"
        )
        cmd = [
            "ffmpeg",
            "-y",
            "-ss",
            f"{start:.3f}",
            "-i",
            str(src),
            "-t",
            f"{dur:.3f}",
            "-an",
            "-filter_complex",
            fc,
            "-map",
            "[vout]",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-r",
            str(FPS),
            str(out),
        ]
    run_ffmpeg(cmd, f"square clip {out.name}")


def build_portrait_kenburns(
    img: Path,
    out: Path,
    dur: float,
    zoom_start: float = 1.03,
    zoom_end: float = 1.15,
    pan_dir: str = "in",
) -> None:
    """Anima un retrato PNG de alta resolución en 1280x720 full-color con fondo bokeh cálido y zoom dinámico."""
    frames = max(1, int(round(dur * FPS)))
    z_step = (zoom_end - zoom_start) / max(1, frames - 1)
    if pan_dir == "out":
        z_expr = f"max({zoom_start:.4f},{zoom_end:.4f}-{z_step:.6f}*on)"
    else:
        z_expr = f"min({zoom_end:.4f},{zoom_start:.4f}+{z_step:.6f}*on)"

    # Render crisp foreground zoompan at 820x720 over vivid warm blurred 1280x720 backdrop
    fc = (
        f"[0:v]eq=saturation=1.18:contrast=1.06:brightness=0.015,split=2[bg0][fg0];"
        f"[bg0]scale={W}:{H}:force_original_aspect_ratio=increase:flags=bicubic,"
        f"crop={W}:{H},gblur=sigma=26,eq=brightness=-0.08:saturation=1.35[bg];"
        f"[fg0]scale=1600:-2:flags=lanczos,"
        f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih*0.36-(ih/zoom*0.36)':d={frames}:s=760x720:fps={FPS},"
        f"pad=iw+6:{H}:3:0:color=#F2B84B@0.90[fg];"
        f"[bg][fg]overlay=(W-w)/2:(H-h)/2,trim=duration={dur:.3f},fps={FPS},format=yuv420p[vout]"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-loop",
        "1",
        "-t",
        f"{dur + 0.1:.3f}",
        "-i",
        str(img),
        "-filter_complex",
        fc,
        "-map",
        "[vout]",
        "-t",
        f"{dur:.3f}",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-r",
        str(FPS),
        str(out),
    ]
    run_ffmpeg(cmd, f"portrait kenburns {out.name}")


def build_split_cast_shot(
    left_src: Path,
    right_src: Path,
    out: Path,
    dur: float,
    left_is_img: bool = False,
    right_is_img: bool = False,
    left_ss: float = 0.0,
    right_ss: float = 0.0,
) -> None:
    """Crea una pantalla dividida dinámica 2-way Full-Color (636px + barra oro 8px + 636px) para el puente épico."""
    cmd = ["ffmpeg", "-y"]
    if left_is_img:
        cmd += ["-loop", "1", "-t", f"{dur + 0.1:.3f}", "-i", str(left_src)]
    else:
        cmd += ["-ss", f"{left_ss:.3f}", "-i", str(left_src)]
    if right_is_img:
        cmd += ["-loop", "1", "-t", f"{dur + 0.1:.3f}", "-i", str(right_src)]
    else:
        cmd += ["-ss", f"{right_ss:.3f}", "-i", str(right_src)]

    fc = (
        f"[0:v]scale=636:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
        f"crop=636:{H}:(iw-636)/2:(ih-{H})*0.25,eq=saturation=1.20:contrast=1.06[l];"
        f"[1:v]scale=636:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
        f"crop=636:{H}:(iw-636)/2:(ih-{H})*0.25,eq=saturation=1.20:contrast=1.06[r];"
        f"color=c=#F2B84B:s=8x{H}:d={dur:.3f}[bar];"
        f"[l][bar][r]hstack=inputs=3,trim=duration={dur:.3f},fps={FPS},format=yuv420p[vout]"
    )
    cmd += [
        "-filter_complex",
        fc,
        "-map",
        "[vout]",
        "-t",
        f"{dur:.3f}",
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-r",
        str(FPS),
        str(out),
    ]
    run_ffmpeg(cmd, f"split cast {out.name}")


def main() -> None:
    if not AUDIO_MASTER.exists():
        print(f"[ERROR] No existe audio maestro: {AUDIO_MASTER}", file=sys.stderr)
        sys.exit(1)

    PREV_DIR.mkdir(parents=True, exist_ok=True)

    # Locate available Flow ULTRA clips
    p1b = FLOW_DIR / "plano1b_orquesta_secretaria.mp4"
    p2 = FLOW_DIR / "plano2_jefe_doctora.mp4"
    p3 = FLOW_DIR / "plano3_cura_policia.mp4"
    p4 = FLOW_DIR / "plano4_comandante_secretaria.mp4"

    has_p1b = p1b.exists() and p1b.stat().st_size > 200_000
    has_p2 = p2.exists() and p2.stat().st_size > 200_000
    has_p3 = p3.exists() and p3.stat().st_size > 200_000
    has_p4 = p4.exists() and p4.stat().st_size > 200_000

    print("=== ACTIVOS GOOGLE FLOW ULTRA DETECTADOS ===")
    print(f"  Plano 1B (Orquesta + Secretaria): {'OK' if has_p1b else 'NO (usará fallback dinámico)'}")
    print(f"  Plano 2  (Jefe + Doctora Viagra): {'OK' if has_p2 else 'NO (usará fallback dinámico)'}")
    print(f"  Plano 3  (Cura + Policía):        {'OK' if has_p3 else 'NO'}")
    print(f"  Plano 4  (Comandante + Secret.):  {'OK' if has_p4 else 'NO'}")

    # Original user MP4 clips
    orig_jefe_habla = ORIG_DIR / "20250307_2231_Blend Video_blend_01jnssf073fjxaymw6q6hd0p3a.mp4"
    orig_sec_1 = ORIG_DIR / "20250311_0305_Passionate Pig Speaks_storyboard_01jp20bykpfmpt27cnmy0q8qmc (1).mp4"
    orig_sec_2 = ORIG_DIR / "20250311_0324_Passionate Humanoid Pig Speech_remix_01jp21dz66e9b8cxyvfdpdawrk.mp4"
    orig_sec_3 = ORIG_DIR / "20250311_0324_Passionate Humanoid Pig Speech_remix_01jp21dz5weq8stkr0mgpbvwmn (1).mp4"
    orig_jefe_morph = ORIG_DIR / "20250307_2110_Blend Video_blend_01jnsmtganf1wtc2ngs3qhnzhm.mp4"

    # Reference PNG portraits
    img_sec = REF_DIR / "01_secretaria_vocalista.png"
    img_jefe = REF_DIR / "02_jefe_bigote.png"
    img_pol = REF_DIR / "03_policia_kuchiuya.png"
    img_dra = REF_DIR / "04_doctora_kuchiuya.png"
    img_cura = REF_DIR / "05_jerarca_institucion.png"
    img_cmd = REF_DIR / "06_comandante_kuchiuya.png"

    # Helper selectors with graceful fallback
    f_orq = p1b if has_p1b else p4
    f_jd = p2 if has_p2 else p3

    # =========================================================================
    # TIMELINE EXACTA SINCRONIZADA A LA LETRA DE «EL ESCÁNDALO» (218.5s / 3:38.5)
    # Cada entrada: (duracion_s, tipo, args_dict)
    # =========================================================================
    shots: list[tuple[float, str, dict]] = [
        # --- 00:00.0 – 00:15.0 | FANFARRIA ÉPICA DE CINE + INTRO HABLADA ---
        (4.0, "flow", {"src": p4, "start": 0.0, "zoom": 1.0, "speed": 0.96}),
        (3.8, "flow", {"src": f_orq, "start": 0.0, "zoom": 1.04, "x_bias": 0.5, "speed": 0.96}),
        (3.6, "flow", {"src": p3, "start": 0.0, "zoom": 1.05, "x_bias": 0.5, "speed": 0.98}),
        (3.6, "square", {"src": orig_sec_1, "start": 0.5, "full_bleed": False}),

        # --- 00:15.0 – 00:28.0 | EXPLOSIÓN DE MERENGUE-SALSA (CORTES AL COMPÁS 134 BPM) ---
        (2.6, "flow", {"src": f_orq, "start": 2.5, "zoom": 1.12, "x_bias": 0.5, "speed": 1.05}),
        (2.6, "flow", {"src": f_jd, "start": 0.2, "zoom": 1.06, "speed": 1.05}),
        (2.6, "flow", {"src": p3, "start": 2.2, "zoom": 1.08, "speed": 1.05}),
        (2.6, "flow", {"src": p4, "start": 3.0, "zoom": 1.12, "x_bias": 0.65, "speed": 1.04}),
        (2.6, "square", {"src": orig_sec_2, "start": 1.0, "full_bleed": True}),

        # --- 00:28.0 – 00:42.0 | VERSO 1A: "El jefe viejo presume de gallo... ni su cochinada" ---
        (3.6, "square", {"src": orig_jefe_habla, "start": 0.4, "full_bleed": False}),
        (3.4, "portrait", {"img": img_jefe, "zoom_start": 1.04, "zoom_end": 1.18, "pan_dir": "in"}),
        (3.5, "square", {"src": orig_jefe_morph, "start": 0.2, "crop_bottom_wm": False, "full_bleed": False}),
        (3.5, "square", {"src": orig_sec_1, "start": 3.8, "full_bleed": False}),

        # --- 00:42.0 – 00:58.5 | VERSO 1B: "Corre la doctora... dosis de Viagra azul, ni con doble pasta levanta" ---
        (4.2, "flow" if has_p2 else "portrait",
         {"src": p2, "start": 0.0, "zoom": 1.02} if has_p2 else {"img": img_dra, "zoom_start": 1.04, "zoom_end": 1.18}),
        (3.5, "portrait", {"img": img_dra, "zoom_start": 1.05, "zoom_end": 1.18, "pan_dir": "in"}),
        (4.3, "flow" if has_p2 else "square",
         {"src": p2, "start": 3.2, "zoom": 1.16, "x_bias": 0.6} if has_p2 else {"src": orig_jefe_habla, "start": 4.2, "full_bleed": False}),
        (4.5, "square", {"src": orig_sec_3, "start": 0.8, "full_bleed": False}),

        # --- 00:58.5 – 01:12.5 | CORO 1A: "¡Ay, ni con Viagra se le levanta la cochinada! Pura fachada" ---
        (3.5, "flow", {"src": f_orq, "start": 1.0, "zoom": 1.06, "speed": 1.04}),
        (3.5, "flow" if has_p2 else "split",
         {"src": p2, "start": 1.5, "zoom": 1.10, "speed": 1.05}
         if has_p2 else {"left_src": img_jefe, "right_src": img_dra, "left_is_img": True, "right_is_img": True}),
        (3.5, "square", {"src": orig_sec_2, "start": 2.8, "full_bleed": True}),
        (3.5, "square", {"src": orig_jefe_habla, "start": 2.0, "full_bleed": False}),

        # --- 01:12.5 – 01:28.5 | CORO 1B: "El cura le entierra... policía silbato... general bandera... ¡LA SECRETARIA!" ---
        (3.6, "flow", {"src": p3, "start": 0.4, "zoom": 1.18, "x_bias": 0.25, "y_bias": 0.35}),  # Cura
        (3.4, "flow", {"src": p3, "start": 3.5, "zoom": 1.18, "x_bias": 0.78, "y_bias": 0.35}),  # Policía
        (4.0, "flow", {"src": p4, "start": 0.5, "zoom": 1.02, "speed": 1.0}),                     # General + Secretaria
        (5.0, "square", {"src": orig_sec_1, "start": 2.0, "full_bleed": True}),                   # ¡Es la secretaria!

        # --- 01:28.5 – 01:42.5 | VERSO 2A: "Llega el cura grave con cruz e incienso... enterramos esta huevada" ---
        (4.2, "flow", {"src": p3, "start": 0.0, "zoom": 1.05, "x_bias": 0.3, "speed": 0.96}),
        (3.6, "portrait", {"img": img_cura, "zoom_start": 1.04, "zoom_end": 1.18, "pan_dir": "in"}),
        (3.2, "flow", {"src": p3, "start": 4.0, "zoom": 1.22, "x_bias": 0.22, "y_bias": 0.38}),
        (3.0, "square", {"src": orig_sec_3, "start": 4.2, "full_bleed": False}),

        # --- 01:42.5 – 01:57.0 | VERSO 2B: "Afuera suena el silbato, el policía... comandante levanta bandera" ---
        (3.8, "flow", {"src": p3, "start": 2.2, "zoom": 1.20, "x_bias": 0.80, "y_bias": 0.35}),
        (3.2, "portrait", {"img": img_pol, "zoom_start": 1.04, "zoom_end": 1.18, "pan_dir": "in"}),
        (4.0, "flow", {"src": p4, "start": 1.2, "zoom": 1.15, "x_bias": 0.28, "y_bias": 0.35}),
        (3.5, "portrait", {"img": img_cmd, "zoom_start": 1.04, "zoom_end": 1.18, "pan_dir": "in"}),

        # --- 01:57.0 – 02:10.5 | PUENTE A: "La doctora receta / El cura bendice / El guardia silba / El general flamea" ---
        (3.4, "split", {"left_src": img_dra, "right_src": img_jefe, "left_is_img": True, "right_is_img": True}),
        (3.4, "split", {"left_src": img_cura, "right_src": img_pol, "left_is_img": True, "right_is_img": True}),
        (3.4, "split", {"left_src": img_cmd, "right_src": img_sec, "left_is_img": True, "right_is_img": True}),
        (3.3, "flow", {"src": p4, "start": 3.5, "zoom": 1.20, "x_bias": 0.72, "y_bias": 0.40}),

        # --- 02:10.5 – 02:25.0 | PUENTE B: "Todos hacen teatro bajo el sol del corral... ¿quién le tapa el bulto?" ---
        (3.6, "flow", {"src": f_orq, "start": 0.4, "zoom": 1.0, "speed": 1.02}),
        (3.6, "flow" if has_p2 else "flow", {"src": f_jd, "start": 2.0, "zoom": 1.08, "speed": 1.04}),
        (3.6, "flow", {"src": p3, "start": 1.0, "zoom": 1.0, "speed": 1.04}),
        (3.7, "square", {"src": orig_sec_2, "start": 0.4, "full_bleed": False}),

        # --- 02:25.0 – 03:07.5 | GRAN CORO FINAL EXPLOSIVO (42.5s FULL COLOR & VOCALIZACIÓN) ---
        (4.0, "flow", {"src": f_orq, "start": 2.0, "zoom": 1.08, "speed": 1.05}),
        (3.8, "flow" if has_p2 else "square",
         {"src": p2, "start": 0.5, "zoom": 1.06, "speed": 1.05}
         if has_p2 else {"src": orig_jefe_habla, "start": 1.0, "full_bleed": True}),
        (3.8, "square", {"src": orig_sec_1, "start": 1.2, "full_bleed": True}),
        (3.6, "flow", {"src": p3, "start": 0.8, "zoom": 1.08, "speed": 1.05}),
        (4.0, "flow", {"src": p4, "start": 0.0, "zoom": 1.05, "speed": 1.02}),
        (4.2, "square", {"src": orig_sec_3, "start": 2.0, "full_bleed": True}),
        (3.8, "flow", {"src": f_orq, "start": 0.0, "zoom": 1.15, "x_bias": 0.5, "speed": 1.04, "hflip": True}),
        (3.8, "flow", {"src": p4, "start": 2.5, "zoom": 1.20, "x_bias": 0.72, "y_bias": 0.38}),
        (3.8, "square", {"src": orig_sec_2, "start": 4.2, "full_bleed": False}),
        (3.8, "flow" if has_p2 else "portrait",
         {"src": p2, "start": 3.0, "zoom": 1.14, "speed": 1.04}
         if has_p2 else {"img": img_dra, "zoom_start": 1.05, "zoom_end": 1.16}),
        (3.9, "square", {"src": orig_sec_1, "start": 4.5, "full_bleed": True}),

        # --- 03:07.5 – 03:38.5 | MAMBO FINAL DE BRONCES + DESFILE DE ELENCO + CIERRE LIMPIO (31.0s) ---
        (3.4, "flow", {"src": f_orq, "start": 1.5, "zoom": 1.02, "speed": 1.06}),
        (3.2, "flow", {"src": p3, "start": 3.0, "zoom": 1.05, "speed": 1.06, "hflip": True}),
        (3.4, "flow", {"src": p4, "start": 1.0, "zoom": 1.04, "speed": 1.05}),
        (3.2, "flow" if has_p2 else "square",
         {"src": p2, "start": 1.2, "zoom": 1.05, "speed": 1.06, "hflip": True}
         if has_p2 else {"src": orig_jefe_morph, "start": 0.5, "crop_bottom_wm": False, "full_bleed": True}),
        (3.2, "square", {"src": orig_sec_2, "start": 2.0, "full_bleed": True, "hflip": True}),
        (3.2, "split", {"left_src": p3, "right_src": p4, "left_ss": 1.2, "right_ss": 2.0}),
        (3.4, "square", {"src": orig_sec_3, "start": 1.5, "full_bleed": False}),
        (3.8, "flow", {"src": f_orq, "start": 3.2, "zoom": 1.08, "speed": 1.0}),
        (4.2, "flow", {"src": p4, "start": 3.4, "zoom": 1.0, "speed": 0.96}),
    ]

    total_planned = sum(s[0] for s in shots)
    print(f"Total planos: {len(shots)} | Duración planificada: {total_planned:.2f}s (meta {TOTAL_DUR:.2f}s)")

    with tempfile.TemporaryDirectory(prefix="kuchi_escandalo_") as tmp:
        tmp_dir = Path(tmp)
        seg_files: list[Path] = []

        for idx, (dur, kind, kwargs) in enumerate(shots):
            seg_out = tmp_dir / f"seg_{idx:03d}.mp4"
            if kind == "flow":
                build_flow_segment(out=seg_out, dur=dur, **kwargs)
            elif kind == "square":
                build_square_clip_segment(out=seg_out, dur=dur, **kwargs)
            elif kind == "portrait":
                build_portrait_kenburns(out=seg_out, dur=dur, **kwargs)
            elif kind == "split":
                build_split_cast_shot(out=seg_out, dur=dur, **kwargs)
            else:
                raise ValueError(f"Unknown kind: {kind}")
            seg_files.append(seg_out)
            if (idx + 1) % 10 == 0 or idx == len(shots) - 1:
                print(f"  Renderizados {idx + 1}/{len(shots)} planos...")

        concat_list = tmp_dir / "concat.txt"
        with open(concat_list, "w", encoding="utf-8") as f:
            for sf in seg_files:
                f.write(f"file '{sf}'\n")

        raw_video = tmp_dir / "video_concat.mp4"
        run_ffmpeg(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_list),
                "-c",
                "copy",
                str(raw_video),
            ],
            "concat segments",
        )

        # Final 16:9 Master with loudnorm audio + crisp fade-in (0.4s) & fade-out (1.5s)
        vid_dur = min(get_duration(raw_video), TOTAL_DUR)
        fade_out_st = max(0.0, vid_dur - 1.5)
        af = (
            f"atrim=0:{vid_dur:.3f},asetpts=PTS-STARTPTS,"
            f"loudnorm=I=-14:TP=-1.5:LRA=9,"
            f"afade=t=in:st=0:d=0.3,afade=t=out:st={fade_out_st:.3f}:d=1.5"
        )
        vf = (
            f"trim=0:{vid_dur:.3f},setpts=PTS-STARTPTS,"
            f"fade=t=in:st=0:d=0.4,fade=t=out:st={fade_out_st:.3f}:d=1.5,"
            f"format=yuv420p"
        )
        print("Ensamblando MASTER 16:9 Full-Color con audio Flow Music normalizado (-14 LUFS)...")
        run_ffmpeg(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(raw_video),
                "-i",
                str(AUDIO_MASTER),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-vf",
                vf,
                "-af",
                af,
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
                "44100",
                "-movflags",
                "+faststart",
                "-shortest",
                str(OUT_16x9),
            ],
            "final 16:9 master",
        )

        # Vertical 9:16 Reel (48.5s continuous viral hook: 0:42.0 Doctora Viagra -> 1:30.5 Full Chorus 1 "¡Es la secretaria!")
        print("Generando REEL VERTICAL 9:16 (1080x1920, 48.5s continuo: Viagra + Coro Completo)...")
        reel_start = 42.0
        reel_dur = 48.5
        reel_fade_out = reel_dur - 1.2
        fc_reel = (
            f"[0:v]split=2[bg0][fg0];"
            f"[bg0]scale=1080:1920:force_original_aspect_ratio=increase:flags=bicubic,"
            f"crop=1080:1920,gblur=sigma=28,eq=brightness=-0.10:saturation=1.35[bg];"
            f"[fg0]scale=1080:-2:flags=lanczos,pad=1080:ih+10:0:5:color=#F2B84B@0.90[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,"
            f"fade=t=in:st=0:d=0.4,fade=t=out:st={reel_fade_out:.3f}:d=1.2,format=yuv420p[vout]"
        )
        af_reel = f"afade=t=in:st=0:d=0.3,afade=t=out:st={reel_fade_out:.3f}:d=1.2"
        run_ffmpeg(
            [
                "ffmpeg",
                "-y",
                "-ss",
                f"{reel_start:.3f}",
                "-t",
                f"{reel_dur:.3f}",
                "-i",
                str(OUT_16x9),
                "-filter_complex",
                fc_reel,
                "-map",
                "[vout]",
                "-map",
                "0:a:0",
                "-af",
                af_reel,
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "19",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-movflags",
                "+faststart",
                str(OUT_9x16),
            ],
            "final 9:16 reel",
        )

        # Extract 4 visual verification thumbnails
        for label, ts in [("01_intro_015", "00:00:15"), ("02_coro1_115", "00:01:15"),
                          ("03_puente_205", "00:02:05"), ("04_corofinal_255", "00:02:55")]:
            run_ffmpeg(
                [
                    "ffmpeg",
                    "-y",
                    "-ss",
                    ts,
                    "-i",
                    str(OUT_16x9),
                    "-frames:v",
                    "1",
                    "-q:v",
                    "2",
                    str(PREV_DIR / f"verify_{label}.jpg"),
                ],
                f"thumb {label}",
            )

    print("\n=== ¡PRODUCCIÓN COMPLETADA CON ÉXITO! ===")
    print(f"  Master 16:9: {OUT_16x9} ({OUT_16x9.stat().st_size / 1e6:.2f} MB, {get_duration(OUT_16x9):.2f}s)")
    print(f"  Reel   9:16: {OUT_9x16} ({OUT_9x16.stat().st_size / 1e6:.2f} MB, {get_duration(OUT_9x16):.2f}s)")


if __name__ == "__main__":
    main()
