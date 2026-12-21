#!/usr/bin/env python3
"""
Montaje Conectado Cronológico con Transiciones Sutiles en Sombra (1953–2020)
Película / Serie: «El Anestesiólogo: El Colla que Doblegó al Beni»

- Une los clips disponibles en orden cronológico (Sucre 1953 -> Claustro 1968 ->
  La Paz/Yungas/Chapare 1970-1981 -> Trinidad/Alba/Hospital 1980-1982 ->
  Pampa/Mocoví/Guayaramerín/Estancia/8 Hijos/Dr. Elmer 1981-1996 -> Pandemia 2020).
- Conexiones tenues y sutiles en fotografía y oscuridad:
    * `fadeblack` suave (0.9 s) entre cambios de era/espacio
    * `dissolve` tenue (0.65 s) dentro de una misma era
    * Gradación cálida unificada 35mm + viñeta sutil (`vignette=PI/5.2`) + grano leve
- Continuidad sonora sutil (J-cut / L-cut):
    * Fundidos cruzados sinusoidales (`acrossfade=d=2.6:c1=qsin:c2=qsin`) entre
      Acto 1 -> Elegía Clásica -> Acto 2 -> Acto 3 -> Acto 4
    * Audio ambiente nativo de Flow mezclado suavemente por debajo (-20 dB) respirando
      a través de cada sombra.
- Exporta:
    1) Master HD (CRF 18):
       08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/10_MONTAJE_CONECTADO_SOMBRAS_SUTILES/EL_ANESTESIOLOGO_CRONICA_CONECTADA_SOMBRAS_16x9.mp4
    2) Streams web ligeros (+faststart) en public/media/videos/ + posters JPG:
       - el-anestesiologo-cronica-sombras-16x9.mp4
       - el-anestesiologo-trailer-corto-anfitrion-16x9.mp4
       - el-anestesiologo-cap1-mi-roca-pradel-16x9.mp4
       - el-anestesiologo-grupo-achicandose-16x9.mp4
Costo API: $0 (100% ffmpeg local).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path("/Users/kuchimac/Desktop/kuchiuyas.com")
PELI = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
FLOW_DIR = PELI / "05_EXTERIORES_FLOW_ULTRA_CAP1"
YT_DIR = PELI / "04_ESCENAS_YOUTUBE_JINETES_CABALLO" / "01_CLIPS_CABALLO_Y_ESCENAS"
STEMS = PELI / "01_MUSICA_Y_STEMS"
SPLIT = STEMS / "08_CANCION_DIVIDIDA_POR_ACTOS"
OUT_DIR = PELI / "10_MONTAJE_CONECTADO_SOMBRAS_SUTILES"
PUB_VID = ROOT / "public" / "media" / "videos"

MASTER_OUT = OUT_DIR / "EL_ANESTESIOLOGO_CRONICA_CONECTADA_SOMBRAS_16x9.mp4"
WEB_CRONICA = PUB_VID / "el-anestesiologo-cronica-sombras-16x9.mp4"
WEB_CRONICA_POSTER = PUB_VID / "el-anestesiologo-cronica-sombras-poster.jpg"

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


def loudnorm_two_pass(in_wav: Path, out_wav: Path, target_i: float = -14.0) -> None:
    p1 = run(
        ["ffmpeg", "-y", "-i", str(in_wav), "-af", f"loudnorm=I={target_i}:TP=-1.0:LRA=9:print_format=json", "-f", "null", "-"],
        "ln1",
        capture=True,
    )
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', p1.stderr, re.DOTALL)
    if not m:
        run(["ffmpeg", "-y", "-v", "error", "-i", str(in_wav), "-af", f"loudnorm=I={target_i}:TP=-1.0:LRA=9", str(out_wav)], "ln fallback")
        return
    st = json.loads(m.group(0))
    ln = (
        f"loudnorm=I={target_i}:TP=-1.0:LRA=9:"
        f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
        f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
        f"offset={st['target_offset']}:linear=true"
    )
    run(["ffmpeg", "-y", "-v", "error", "-i", str(in_wav), "-af", ln, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)], "ln2")


def encode_web_copy(src: Path, dst: Path, poster: Path, poster_t: float, max_w: int = 960, crf: int = 26) -> None:
    if not src.is_file():
        print(f"  [SKIP] No existe {src.name}")
        return
    run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(src),
            "-vf", f"scale={max_w}:-2:flags=lanczos,format=yuv420p",
            "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-movflags", "+faststart",
            str(dst),
        ],
        f"web encode {dst.name}",
    )
    run(
        ["ffmpeg", "-y", "-v", "error", "-ss", f"{min(poster_t, max(0.5, get_dur(src) - 0.5)):.2f}", "-i", str(src), "-frames:v", "1", "-vf", "scale=960:-2", "-q:v", "3", str(poster)],
        f"poster {poster.name}",
    )
    print(f"  [WEB OK] {dst.name} ({dst.stat().st_size / 1e6:.2f} MB) + {poster.name}", flush=True)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PUB_VID.mkdir(parents=True, exist_ok=True)

    # (ruta, dur_s, start_s, max_end_s, era_transition_after)
    # era_transition_after: "shadow" = fadeblack 0.85s (salto temporal), "soft" = dissolve 0.65s (misma era)
    candidates = [
        # 1953 · Sucre & Hacienda Mi Roca Pradel
        (FLOW_DIR / "01_dron_mi_roca_pradel_1953.mp4", 6.0, 0.0, None, "soft"),
        (FLOW_DIR / "05_relleno_L1_corredor_campanario_1953.mp4", 5.2, 0.0, None, "soft"),
        (FLOW_DIR / "02_campesinos_pututus_hacienda_1953.mp4", 5.6, 0.0, None, "soft"),
        (FLOW_DIR / "03_ventana_balcon_padre_chelo_1953.mp4", 6.2, 0.0, None, "shadow"),
        # 1968–1970 · Ciudad Blanca & Claustro
        (FLOW_DIR / "14_suc_ciudad_blanca_dron.mp4", 5.0, 0.0, None, "soft"),
        (FLOW_DIR / "15_suc_claustro_universidad_1968.mp4", 5.4, 0.0, None, "soft"),
        (FLOW_DIR / "16_suc_calle_empedrada_faroles.mp4", 5.0, 0.0, None, "shadow"),
        # 1970–1981 · La Paz, Yungas & Chapare
        (FLOW_DIR / "11_lpz_illimani_amanecer.mp4", 5.0, 0.0, None, "soft"),
        (FLOW_DIR / "12_lpz_plaza_murillo_1980.mp4", 4.8, 0.0, None, "soft"),
        (FLOW_DIR / "13_lpz_yungas_descenso_beni.mp4", 5.2, 0.0, None, "soft"),
        (FLOW_DIR / "24_ext_cha_chapare_lluvia_1981.mp4", 5.2, 0.0, None, "shadow"),
        # 1980–1982 · Trinidad, Calle 9 de Abril, Alba en Sombras & Hospital
        (FLOW_DIR / "04_dron_trinidad_calle_9_de_abril.mp4", 5.0, 0.0, None, "soft"),
        (FLOW_DIR / "06_relleno_L2A_alba_sombras_mosquitero.mp4", 5.0, 0.0, None, "soft"),
        (FLOW_DIR / "46_alba_01_siluetas_mosquitero_ventilador.mp4", 5.4, 0.0, None, "soft"),
        (FLOW_DIR / "47_alba_02_manos_perfil_trasluz_tul.mp4", 5.2, 0.0, None, "soft"),
        (FLOW_DIR / "48_alba_03_sombras_pared_cal_amanecer.mp4", 5.2, 0.0, None, "soft"),
        (FLOW_DIR / "49_alba_04_amanecer_sereno_reposo_mosquitero.mp4", 5.0, 0.0, None, "soft"),
        (FLOW_DIR / "07_relleno_L2B_lluvia_galeria_trinidad.mp4", 4.8, 0.0, None, "soft"),
        (FLOW_DIR / "20_ext_hmi_hospital_materno_trinidad.mp4", 5.4, 0.0, None, "soft"),
        (FLOW_DIR / "09_relleno_L4_quirofano_anestesia.mp4", 5.0, 0.0, None, "shadow"),
        # 1981–1996 · Pampa, Mocoví, Guayaramerín, Estancia, 8 Hijos & Dr. Elmer
        (FLOW_DIR / "26_cab_01_tropa_7_jinetes.mp4", 5.6, 0.0, None, "soft"),
        (FLOW_DIR / "27_cab_02_tropa_5_cruce_rio.mp4", 5.2, 0.0, None, "soft"),
        (YT_DIR / "06_dos_jinetes_polvo_dorado.mp4", 4.8, 0.0, None, "soft"),
        (FLOW_DIR / "17_ben_tormenta_pampa_inundada.mp4", 4.8, 0.0, None, "soft"),
        (FLOW_DIR / "18_ben_estancia_teniente_caballos.mp4", 5.0, 0.0, None, "soft"),
        (FLOW_DIR / "21_ext_moc_puesto_mocovi_crepusculo.mp4", 4.8, 0.0, None, "soft"),
        (FLOW_DIR / "22_ext_gua_guayaramerin_mamore_noche.mp4", 4.8, 0.0, None, "shadow"),
        (FLOW_DIR / "19_ben_pista_avioneta_1996.mp4", 5.0, 0.0, None, "soft"),
        (FLOW_DIR / "23_ext_pro_ocho_herederos_beni_1996.mp4", 5.4, 0.0, None, "soft"),
        (FLOW_DIR / "25_ext_elm_dr_elmer_quirofano_1996.mp4", 5.2, 0.0, None, "shadow"),
        # Cierre · Soledad & Pandemia 2020 (Chelo cabello negro / silueta oscura, NO 11_jinete_caballo_negro que es Diego)
        (FLOW_DIR / "33_cab_08_solo_chelo_ocaso.mp4", 5.0, 0.0, None, "shadow"),
        (YT_DIR / "02_jinete_revolver_sol.mp4", 3.6, 0.0, None, "shadow"),
        (YT_DIR / "01_dr_chelo_quirofano.mp4", 3.0, 0.0, None, "shadow"),
        (FLOW_DIR / "10_relleno_L5_pandemia_anfitrion_noir.mp4", 6.5, 0.0, None, "shadow"),
    ]

    clips = [(p, d, st, me, tr) for p, d, st, me, tr in candidates if p.is_file() and p.stat().st_size > 80_000]
    print(f"=== Ensamblando Crónica Conectada en Sombras Sutiles ({len(clips)} planos en disco) ===", flush=True)

    with tempfile.TemporaryDirectory(prefix="cronica_sombras_") as td:
        tmp = Path(td)
        segs: list[Path] = []
        amb_segs: list[Path] = []
        seg_durs: list[float] = []
        seg_trans: list[str] = []

        # Unificación fotográfica cálida 35mm + viñeta tenue de oscuridad perimetral + grano sutil
        grade = (
            f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
            "eq=saturation=1.10:contrast=1.06:brightness=0.008,"
            "colorbalance=rs=0.022:gs=0.006:bs=-0.020,"
            "vignette=angle=PI/5.2,"
            "noise=alls=3:allf=t,"
            f"fps={FPS},format=yuv420p"
        )

        for idx, (src, dur, st, max_end, tr_after) in enumerate(clips):
            sdur = get_dur(src)
            if max_end is not None:
                sdur = min(sdur, max_end)
            use_dur = min(dur, max(1.8, sdur - st - 0.05))
            ov = tmp / f"v_{idx:02d}.mp4"
            oa = tmp / f"a_{idx:02d}.wav"

            run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{st:.3f}", "-i", str(src), "-t", f"{use_dur:.3f}", "-an",
                    "-vf", f"{grade},tpad=stop_mode=clone:stop_duration=0.2,trim=0:{use_dur:.3f},setpts=PTS-STARTPTS",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-r", str(FPS), "-pix_fmt", "yuv420p",
                    str(ov),
                ],
                f"seg v {src.name}",
            )
            real_d = get_dur(ov)

            if has_audio(src):
                fo = max(0.3, real_d - 0.45)
                run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-ss", f"{st:.3f}", "-i", str(src), "-t", f"{real_d:.3f}",
                        "-af", f"aresample={SR},apad=whole_dur={real_d:.3f},atrim=0:{real_d:.3f},"
                               f"lowpass=f=4500,volume=-18dB,afade=t=in:st=0:d=0.45,afade=t=out:st={fo:.2f}:d=0.45",
                        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(oa),
                    ],
                    f"seg a {src.name}",
                )
            else:
                run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo", "-t", f"{real_d:.3f}",
                        "-c:a", "pcm_s16le", str(oa),
                    ],
                    f"seg silence {src.name}",
                )

            segs.append(ov)
            amb_segs.append(oa)
            seg_durs.append(real_d)
            seg_trans.append(tr_after)
            print(f"  [OK] {idx + 1:02d}/{len(clips)} · {src.name} ({real_d:.2f}s → {tr_after})", flush=True)

        # Encadenar con xfade sutil en sombras (fadeblack suave 0.85s o dissolve 0.65s)
        # Lo procesamos en pares/árbol por tandas de 6 para mantener memoria y velocidad óptimas
        cur_v = segs[0]
        cur_d = seg_durs[0]
        cur_a = amb_segs[0]

        for idx in range(1, len(segs)):
            mode = seg_trans[idx - 1]
            tdur = 0.85 if mode == "shadow" else 0.65
            tname = "fadeblack" if mode == "shadow" else "dissolve"
            tdur = min(tdur, cur_d * 0.35, seg_durs[idx] * 0.35)
            offset = max(0.2, cur_d - tdur)

            nxt_v = tmp / f"chain_v_{idx:02d}.mp4"
            nxt_a = tmp / f"chain_a_{idx:02d}.wav"

            run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", str(cur_v), "-i", str(segs[idx]),
                    "-filter_complex", f"[0:v][1:v]xfade=transition={tname}:duration={tdur:.3f}:offset={offset:.3f},format=yuv420p[vo]",
                    "-map", "[vo]",
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "16", "-r", str(FPS), "-pix_fmt", "yuv420p",
                    str(nxt_v),
                ],
                f"xfade {idx:02d}",
            )
            run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", str(cur_a), "-i", str(amb_segs[idx]),
                    "-filter_complex", f"[0:a][1:a]acrossfade=d={tdur:.3f}:c1=qsin:c2=qsin[ao]",
                    "-map", "[ao]", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
                    str(nxt_a),
                ],
                f"afade {idx:02d}",
            )
            cur_v = nxt_v
            cur_a = nxt_a
            cur_d = offset + seg_durs[idx]

        total_dur = get_dur(cur_v)
        print(f"\nDuración conectada final: {total_dur:.2f} s ({total_dur / 60:.2f} min)", flush=True)

        # Banda sonora continua en arco cronológico con crossfade suave de 2.6 s
        tracks = [
            (SPLIT / "01_PARTE_1_INTRO_Y_VERSO_SUCRE_1m07.mp3", 0.0, 34.0),
            (STEMS / "05_EL_ANESTESIOLOGO_VERSION_INSTRUMENTAL_CLASICA_ORQUESTAL.mp3", 0.0, 32.0),
            (SPLIT / "02_PARTE_2_CORO_BENI_Y_ARIPLANTEATER_1m44.mp3", 0.0, 38.0),
            (SPLIT / "03_PARTE_3_DIEGO_CRUZ_MOCOVI_Y_SUCRE_1m20.mp3", 0.0, 34.0),
            (SPLIT / "04_PARTE_4_PANDEMIA_PROFECIA_Y_SOLO_FINAL_1m09.mp3", 0.0, 36.0),
        ]
        m_parts: list[Path] = []
        for k, (tp, s0, slen) in enumerate(tracks):
            mp = tmp / f"mp_{k}.wav"
            run(
                [
                    "ffmpeg", "-y", "-v", "error", "-ss", f"{s0:.2f}", "-t", f"{slen:.2f}", "-i", str(tp),
                    "-af", f"aresample={SR},aformat=channel_layouts=stereo", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(mp),
                ],
                f"music part {k}",
            )
            m_parts.append(mp)

        cur_m = m_parts[0]
        for k in range(1, len(m_parts)):
            nm = tmp / f"mchain_{k}.wav"
            run(
                [
                    "ffmpeg", "-y", "-v", "error", "-i", str(cur_m), "-i", str(m_parts[k]),
                    "-filter_complex", "[0:a][1:a]acrossfade=d=2.6:c1=qsin:c2=qsin[mo]",
                    "-map", "[mo]", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(nm),
                ],
                f"music xfade {k}",
            )
            cur_m = nm

        # Mezcla final: música continua + susurro ambiente nativo a través de las sombras
        fo_end = max(1.0, total_dur - 2.6)
        mixed_raw = tmp / "mixed_raw.wav"
        run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(cur_m), "-i", str(cur_a),
                "-filter_complex",
                f"[0:a]apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},volume=0.92[ms];"
                f"[1:a]apad=whole_dur={total_dur:.3f},atrim=0:{total_dur:.3f},volume=0.72[ma];"
                f"[ms][ma]amix=inputs=2:duration=first:normalize=0,afade=t=in:st=0:d=0.8,afade=t=out:st={fo_end:.2f}:d=2.6[out]",
                "-map", "[out]", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(mixed_raw),
            ],
            "mix master",
        )
        mixed_norm = tmp / "mixed_norm.wav"
        loudnorm_two_pass(mixed_raw, mixed_norm, target_i=-14.0)

        # Master HD (CRF 18) con entrada y salida muy sutil desde/hacia la oscuridad
        run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(cur_v), "-i", str(mixed_norm),
                "-map", "0:v:0", "-map", "1:a:0",
                "-vf", f"fade=t=in:st=0:d=1.2,fade=t=out:st={fo_end:.2f}:d=2.6,format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-movflags", "+faststart", "-shortest",
                str(MASTER_OUT),
            ],
            "export master cronica",
        )
        print(f"  [MASTER OK] {MASTER_OUT.name} ({get_dur(MASTER_OUT):.2f}s, {MASTER_OUT.stat().st_size / 1e6:.2f} MB)", flush=True)

        # Extraer fotogramas y audio de auditoría
        run(["ffmpeg", "-y", "-v", "error", "-ss", "3.0", "-i", str(MASTER_OUT), "-frames:v", "1", "-q:v", "2", "/tmp/audit_cronica_01.jpg"], "audit1")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{total_dur * 0.45:.1f}", "-i", str(MASTER_OUT), "-frames:v", "1", "-q:v", "2", "/tmp/audit_cronica_02.jpg"], "audit2")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(1.0, total_dur - 4.0):.1f}", "-i", str(MASTER_OUT), "-frames:v", "1", "-q:v", "2", "/tmp/audit_cronica_03.jpg"], "audit3")
        run(["ffmpeg", "-y", "-v", "error", "-ss", "28", "-t", "20", "-i", str(MASTER_OUT), "-vn", "-c:a", "libmp3lame", "-b:a", "160k", "/tmp/audit_cronica_xfade.mp3"], "audit_audio")

    # Exportar los 4 videos web compactos (+faststart) en public/media/videos/
    print("\n=== Exportando videos optimizados para https://kuchiuyas.com/pelicula ===", flush=True)
    encode_web_copy(MASTER_OUT, WEB_CRONICA, WEB_CRONICA_POSTER, poster_t=18.0, max_w=960, crf=27)
    encode_web_copy(
        PELI / "04_ESCENAS_YOUTUBE_JINETES_CABALLO" / "EL_ANESTESIOLOGO_TRAILER_CORTO_ANFITRION_BENI_16x9.mp4",
        PUB_VID / "el-anestesiologo-trailer-corto-anfitrion-16x9.mp4",
        PUB_VID / "el-anestesiologo-trailer-corto-anfitrion-poster.jpg",
        poster_t=56.0, max_w=960, crf=26,
    )
    encode_web_copy(
        FLOW_DIR / "CAP1_APERTURA_MI_ROCA_PRADEL_1953_16x9.mp4",
        PUB_VID / "el-anestesiologo-cap1-mi-roca-pradel-16x9.mp4",
        PUB_VID / "el-anestesiologo-cap1-mi-roca-pradel-poster.jpg",
        poster_t=25.0, max_w=960, crf=26,
    )
    encode_web_copy(
        PELI / "07_SECUENCIAS_CABALGATA_GRUPO_ACHICANDOSE" / "01_SECUENCIA_GRUPO_ACHICANDOSE_AMBIENTE_Y_BANDA_SONORA.mp4",
        PUB_VID / "el-anestesiologo-grupo-achicandose-16x9.mp4",
        PUB_VID / "el-anestesiologo-grupo-achicandose-poster.jpg",
        poster_t=3.5, max_w=960, crf=26,
    )
    print("\n=== ¡CRÓNICA CONECTADA + 4 VIDEOS WEB LISTOS! ===")


if __name__ == "__main__":
    main()
