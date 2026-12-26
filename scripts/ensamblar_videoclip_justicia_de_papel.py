#!/usr/bin/env python3
"""Ensamblador local ($0 API) del Videoclip Oficial 16:9 «Justicia de Papel · La Verdad Material».

- Une 36 planos cinematográficos 35mm en movimiento real (clips HD 1280x720 sin texto/marca +
  3 fotogramas alegóricos 16:9 dedicados + retratos 35mm en close-up) con etalonaje por acto
  (noir, amber, storm, dawn), Ken Burns sobresampleado 2x y disolvencias xfade=0.8 s.
- Multiplexa el master WAV 48 kHz / 24-bit (-14 LUFS) en AAC 256k + subtítulos suaves SRT en español.
- No usa drawtext ni subtitles (no requeridos por ffmpeg local).
- Cortafuegos Judicial: ACTIVE_ZERO_MIX.
"""
from __future__ import annotations

import concurrent.futures
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
MV_DIR = REPO_ROOT / "10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS"
SLUG = "justicia-de-papel-verdad-material"
BESPOKE_DIR = MV_DIR / "04_CLIPS_VIDEO_INTERPRETADOS_KUCHIUYAS" / SLUG
MASTERS_DIR = MV_DIR / "03_MASTERS_AUDIO_Y_CUES_FLOW" / SLUG
FINALS_DIR = MV_DIR / "05_VIDEOS_MUSICALES_FINALES"
OUT_MP4 = FINALS_DIR / f"{SLUG}_GOOGLE_FLOW_ULTRA_16x9.mp4"
MASTER_AUDIO = Path("/Users/kuchimac/Mi unidad/SUNO/Caja Nacional.mp4")
CLEAN_SRT = MASTERS_DIR / f"{SLUG}.srt"

BROLL = "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/06_BANCO_ESCENAS_RELLENO_BROLL_POR_LINEAS"
CAB = "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/07_SECUENCIAS_CABALGATA_GRUPO_ACHICANDOSE/01_ESCENAS_MODULARES_3_PISTAS"
DUO = "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/08_ESCENAS_DUO_CHELO_Y_DIEGO_CABALGANDO/01_ESCENAS_INDIVIDUALES"
RET = "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/11_RETRATOS_CLOSEUP_PERSONAJES_35MM"
BES = f"10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS/04_CLIPS_VIDEO_INTERPRETADOS_KUCHIUYAS/{SLUG}"

FPS = 24
XFADE_SEC = 0.8
TOTAL_TARGET_SEC = 384.41

GRADES: dict[str, str] = {
    "noir": "eq=contrast=1.10:brightness=-0.04:saturation=0.82,colorbalance=rs=-0.03:bs=0.05:rm=0.02:bm=0.02",
    "amber": "eq=contrast=1.08:brightness=-0.01:saturation=1.08,colorbalance=rs=0.04:gs=0.01:bs=-0.04:rh=0.05:gh=0.02",
    "storm": "eq=contrast=1.12:brightness=-0.03:saturation=0.90,colorbalance=rs=0.03:bs=0.04:rm=-0.02",
    "dawn": "eq=contrast=1.06:brightness=0.02:saturation=1.14,colorbalance=rs=0.05:gs=0.03:bs=-0.05:rh=0.07:gh=0.04",
}

# (kind, rel_path, t0, t1, grade, motion)
# kind: "video" | "video_sync" | "img_wide" | "img_portrait"
# "video_sync" plays STRICTLY FORWARD (no ping-pong/reverse) to preserve lip-sync, gestures, and actions.
# motion for images: (z0, z1, x0, x1, y0, y1)
SHOTS: list[tuple[str, str, float, float, str, tuple[float, float, float, float, float, float] | None]] = [
    # Intro & Verso 1A (00:00.00 – 01:02.00)
    ("video", f"{BROLL}/LINEA_05_PANDEMIA_2020_Y_ANFITRION_NOIR/01_SIN_SONIDO/01_lluvia_2020_anfitrion_penumbra_SIN_SONIDO.mp4", 0.00, 8.50, "noir", None),
    ("video", f"{BROLL}/LINEA_01_SUCRE_MI_ROCA_PRADEL_1953/01_SIN_SONIDO/09_suc_calle_empedrada_faroles_SIN_SONIDO.mp4", 8.50, 18.20, "amber", None),
    ("img_portrait", f"{RET}/08_anfitrion_misterioso_noir_closeup.jpg", 18.20, 27.90, "amber", (1.00, 1.12, 0.50, 0.50, 0.45, 0.40)),
    ("img_wide", f"{BES}/03_verso1_asedio_callejon.jpg", 27.90, 39.50, "noir", (1.00, 1.13, 0.50, 0.50, 0.48, 0.42)),
    ("video", f"{BROLL}/LINEA_02_TRINIDAD_BENI_1980_1982_Y_ALBA/01_SIN_SONIDO/03_lluvia_nocturna_galeria_trinidad_SIN_SONIDO.mp4", 39.50, 51.10, "noir", None),
    ("img_wide", f"{BES}/04_verso1_laberinto_sellos.jpg", 51.10, 62.00, "noir", (1.00, 1.12, 0.50, 0.50, 0.50, 0.44)),

    # Verso 1B & Verso 2 (01:02.00 – 02:00.72)
    ("video", f"{BROLL}/LINEA_06_LA_PAZ_ALTIPLANO_Y_YUNGAS_1970_1982/01_SIN_SONIDO/02_lpz_plaza_murillo_1980_SIN_SONIDO.mp4", 62.00, 76.20, "noir", None),
    ("img_wide", f"{BES}/05_verso2_pacto_sombras.jpg", 76.20, 87.20, "noir", (1.02, 1.13, 0.46, 0.54, 0.50, 0.48)),
    ("video", f"{DUO}/04_NOCHE_LUNA_LLENA_SOLO_AMBIENTE.mp4", 87.20, 98.30, "noir", None),
    ("video", f"{BROLL}/LINEA_01_SUCRE_MI_ROCA_PRADEL_1953/01_SIN_SONIDO/08_suc_claustro_universidad_1968_SIN_SONIDO.mp4", 98.30, 109.50, "noir", None),
    ("img_portrait", f"{RET}/03_don_maclovio_vargo_1953_closeup.jpg", 109.50, 120.72, "storm", (1.00, 1.12, 0.50, 0.50, 0.48, 0.40)),

    # Coro 1 (02:00.72 – 02:39.20 · SRT 17–22) con Flow 01 y Flow 02 (lip-sync)
    ("video_sync", f"{BES}/flow_01_coro1_vocalista_tormenta_papel.mp4", 120.72, 130.00, "amber", None),
    ("video", f"{DUO}/03_GALOPE_TORMENTA_SOLO_AMBIENTE.mp4", 130.00, 141.30, "amber", None),
    ("video_sync", f"{BES}/flow_02_coro1_rayo_verdad_estalla.mp4", 141.30, 150.70, "amber", None),
    ("video", f"{BROLL}/LINEA_03_PAMPA_BENI_CABALLOS_CHELO_DIEGO/01_SIN_SONIDO/05_dos_jinetes_contraluz_galope_SIN_SONIDO.mp4", 150.70, 159.20, "amber", None),

    # Verso 3, Verso 4 & Puente (02:39.20 – 04:41.12)
    ("video", f"{BROLL}/LINEA_06_LA_PAZ_ALTIPLANO_Y_YUNGAS_1970_1982/01_SIN_SONIDO/04_ext_cha_chapare_lluvia_1981_SIN_SONIDO.mp4", 159.20, 170.20, "noir", None),
    ("video", f"{CAB}/06_FASE3_SOLO_CHELO_CABALLO_NEGRO_AMBIENTE.mp4", 170.20, 181.30, "noir", None),
    ("video", f"{BROLL}/LINEA_05_PANDEMIA_2020_Y_ANFITRION_NOIR/01_SIN_SONIDO/01_lluvia_2020_anfitrion_penumbra_SIN_SONIDO.mp4", 181.30, 191.00, "noir", None),
    ("video", f"{BROLL}/LINEA_01_SUCRE_MI_ROCA_PRADEL_1953/01_SIN_SONIDO/02_corredor_campanario_el_romeral_SIN_SONIDO.mp4", 191.00, 200.70, "noir", None),
    ("video", f"{BROLL}/LINEA_02_TRINIDAD_BENI_1980_1982_Y_ALBA/01_SIN_SONIDO/03_lluvia_nocturna_galeria_trinidad_SIN_SONIDO.mp4", 200.70, 212.00, "storm", None),
    ("video", f"{BROLL}/LINEA_06_LA_PAZ_ALTIPLANO_Y_YUNGAS_1970_1982/01_SIN_SONIDO/03_lpz_yungas_descenso_beni_SIN_SONIDO.mp4", 212.00, 223.50, "storm", None),
    ("video", f"{BROLL}/LINEA_03_PAMPA_BENI_CABALLOS_CHELO_DIEGO/01_SIN_SONIDO/03_jinete_caballo_negro_palmeras_SIN_SONIDO.mp4", 223.50, 235.10, "storm", None),
    ("video", f"{DUO}/02_SELVA_RAYOS_SOL_SOLO_AMBIENTE.mp4", 235.10, 246.50, "dawn", None),
    ("video", f"{BROLL}/LINEA_01_SUCRE_MI_ROCA_PRADEL_1953/01_SIN_SONIDO/05_sucre_catedral_dron_yt_SIN_SONIDO.mp4", 246.50, 258.00, "dawn", None),
    ("video", f"{BROLL}/LINEA_01_SUCRE_MI_ROCA_PRADEL_1953/01_SIN_SONIDO/07_suc_ciudad_blanca_dron_SIN_SONIDO.mp4", 258.00, 269.50, "dawn", None),
    ("video", f"{DUO}/01_CRUCE_RIO_ATARDECER_SOLO_AMBIENTE.mp4", 269.50, 281.12, "dawn", None),

    # Solo de Guitarra (04:41.12 – 04:59.92) con Flow 03
    ("video_sync", f"{BES}/flow_03_solo_guitarra_cumbre_dorada.mp4", 281.12, 290.50, "amber", None),
    ("video", f"{BROLL}/LINEA_03_PAMPA_BENI_CABALLOS_CHELO_DIEGO/01_SIN_SONIDO/07_dos_jinetes_carga_caballeria_SIN_SONIDO.mp4", 290.50, 295.30, "amber", None),
    ("video", f"{BROLL}/LINEA_05_PANDEMIA_2020_Y_ANFITRION_NOIR/01_SIN_SONIDO/02_jinete_revolver_sol_final_SIN_SONIDO.mp4", 295.30, 299.92, "amber", None),

    # Coro Épico (04:59.92 – 05:34.63 · SRT 45–50) con Flow 01 y Flow 02 (lip-sync)
    ("video_sync", f"{BES}/flow_01_coro1_vocalista_tormenta_papel.mp4", 299.92, 309.20, "amber", None),
    ("video", f"{CAB}/04_FASE2_DUO_GALOPE_POLVO_DORADO_AMBIENTE.mp4", 309.20, 321.22, "amber", None),
    ("video_sync", f"{BES}/flow_02_coro1_rayo_verdad_estalla.mp4", 321.22, 330.60, "amber", None),
    ("video", f"{CAB}/05_FASE2_DUO_SELVA_Y_ATARDECER_AMBIENTE.mp4", 330.60, 334.63, "amber", None),

    # Coda & Outro (05:34.63 – 06:24.41 · SRT 51–60) con Flow 04 y Flow 05 (lip-sync)
    ("video_sync", f"{BES}/flow_04_coda_cadenas_rotas_chispas.mp4", 334.63, 344.00, "dawn", None),
    ("video", f"{BROLL}/LINEA_06_LA_PAZ_ALTIPLANO_Y_YUNGAS_1970_1982/01_SIN_SONIDO/01_lpz_illimani_amanecer_SIN_SONIDO.mp4", 344.00, 355.00, "dawn", None),
    ("img_portrait", f"{RET}/01_dr_chelo_vargo_1981_closeup.jpg", 355.00, 365.59, "dawn", (1.13, 1.00, 0.50, 0.50, 0.38, 0.48)),
    ("video_sync", f"{BES}/flow_05_outro_balanza_alba.mp4", 365.59, 375.00, "dawn", None),
    ("video", f"{BROLL}/LINEA_01_SUCRE_MI_ROCA_PRADEL_1953/01_SIN_SONIDO/07_suc_ciudad_blanca_dron_SIN_SONIDO.mp4", 375.00, TOTAL_TARGET_SEC, "dawn", None),
]


def probe_duration(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(json.loads(res.stdout)["format"]["duration"])


def render_shot(idx: int, spec: tuple, work_dir: Path) -> tuple[int, Path, float]:
    kind, rel_path, t0, t1, grade_name, motion = spec
    src = REPO_ROOT / rel_path
    if not src.exists():
        raise FileNotFoundError(f"No existe el archivo del plano {idx+1:02d}: {src}")

    is_first = idx == 0
    is_last = idx == len(SHOTS) - 1
    dur = (t1 - t0) + (0.0 if is_last else XFADE_SEC)
    n_frames = int(round(dur * FPS))
    exact_dur = n_frames / FPS
    out_clip = work_dir / f"shot_{idx:02d}.mp4"

    grade = GRADES[grade_name]
    fade_chain = ""
    if is_first:
        fade_chain = ",fade=t=in:st=0:d=1.5"
    if is_last:
        fade_out_st = max(0.0, exact_dur - 2.5)
        fade_chain += f",fade=t=out:st={fade_out_st:.3f}:d=2.5"

    if kind == "video_sync":
        src_dur = probe_duration(src)
        if exact_dur > src_dur * 1.35:
            raise ValueError(
                f"video_sync excede 1.35x en plano {idx+1:02d} ({src.name}): {exact_dur:.2f}s vs {src_dur:.2f}s"
            )
        scale_tail = (
            f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,"
            f"fps={FPS},{grade},vignette=PI/5{fade_chain},format=yuv420p"
        )
        if src_dur >= exact_dur:
            vf = scale_tail
        else:
            ratio = exact_dur / max(0.1, src_dur)
            vf = f"setpts={ratio:.6f}*PTS,{scale_tail}"
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src), "-an",
            "-vf", vf,
            "-frames:v", str(n_frames),
            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            str(out_clip),
        ]
    elif kind == "video":
        src_dur = probe_duration(src)
        scale_tail = (
            f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,"
            f"fps={FPS},{grade},vignette=PI/5{fade_chain},format=yuv420p"
        )
        if src_dur >= exact_dur:
            cmd = [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(src), "-an",
                "-vf", scale_tail,
                "-frames:v", str(n_frames),
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                str(out_clip),
            ]
        elif exact_dur <= src_dur * 1.45:
            ratio = exact_dur / max(0.1, src_dur)
            cmd = [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(src), "-an",
                "-vf", f"setpts={ratio:.6f}*PTS,{scale_tail}",
                "-frames:v", str(n_frames),
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                str(out_clip),
            ]
        else:
            # Smooth seamless ping-pong (forward + reversed) scaled gently to cover exact_dur
            cycle_dur = max(0.2, src_dur * 2.0 - 0.12)
            # If even 1 ping-pong isn't enough, repeat slowly; max 2 cycles keeps motion natural
            if exact_dur <= cycle_dur * 1.45:
                pts_factor = exact_dur / cycle_dur
                fc = (
                    f"[0:v]split=2[f][r];"
                    f"[r]reverse,trim=start=0.06,setpts=PTS-STARTPTS[rr];"
                    f"[f][rr]concat=n=2:v=1:a=0,setpts={pts_factor:.6f}*PTS,{scale_tail}[vout]"
                )
            else:
                pts_factor = exact_dur / (cycle_dur * 2.0)
                fc = (
                    f"[0:v]split=2[f][r];"
                    f"[r]reverse,trim=start=0.06,setpts=PTS-STARTPTS[rr];"
                    f"[f][rr]concat=n=2:v=1:a=0,split=2[c1][c2];"
                    f"[c1][c2]concat=n=2:v=1:a=0,setpts={pts_factor:.6f}*PTS,{scale_tail}[vout]"
                )
            cmd = [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(src), "-an",
                "-filter_complex", fc,
                "-map", "[vout]",
                "-frames:v", str(n_frames),
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                str(out_clip),
            ]
    else:
        assert motion is not None
        z0, z1, x0, x1, y0, y1 = motion
        denom = max(1, n_frames - 1)
        z_expr = f"{z0:.4f}+({z1 - z0:.4f})*on/{denom}"
        x_expr = f"(iw-iw/zoom)*({x0:.4f}+({x1 - x0:.4f})*on/{denom})"
        y_expr = f"(ih-ih/zoom)*({y0:.4f}+({y1 - y0:.4f})*on/{denom})"
        if kind == "img_portrait":
            prep = "scale=2880:-1,crop=2880:1620:0:(ih-1620)*0.22,setsar=1"
        else:
            prep = "scale=2880:1620:force_original_aspect_ratio=increase,crop=2880:1620,setsar=1"
        vf = (
            f"{prep},"
            f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={n_frames}:s=1920x1080:fps={FPS},"
            f"{grade},vignette=PI/5{fade_chain},format=yuv420p"
        )
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src),
            "-vf", vf,
            "-frames:v", str(n_frames),
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
            str(out_clip),
        ]

    subprocess.run(cmd, check=True)
    return idx, out_clip, probe_duration(out_clip)


def xfade_chain(clips: list[tuple[Path, float]], out_path: Path, crf: int = 17) -> float:
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for p, _ in clips:
        cmd += ["-i", str(p)]

    filters = []
    acc_dur = clips[0][1]
    prev_label = "0:v"
    for i in range(1, len(clips)):
        offset = max(0.0, acc_dur - XFADE_SEC)
        out_label = f"v{i}"
        filters.append(
            f"[{prev_label}][{i}:v]xfade=transition=fade:duration={XFADE_SEC:.3f}:offset={offset:.3f}[{out_label}]"
        )
        acc_dur = offset + clips[i][1]
        prev_label = out_label

    cmd += [
        "-filter_complex", ";".join(filters),
        "-map", f"[{prev_label}]",
        "-r", str(FPS),
        "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)
    return probe_duration(out_path)


def main() -> int:
    if not MASTER_AUDIO.exists():
        print(f"ERROR: Falta audio original de Suno: {MASTER_AUDIO}", file=sys.stderr)
        return 1
    if not CLEAN_SRT.exists():
        print(f"ERROR: Falta SRT limpio: {CLEAN_SRT}", file=sys.stderr)
        return 1

    audio_dur = probe_duration(MASTER_AUDIO)
    FINALS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[1/4] Audio original Suno (sin alterar, stream copy): {audio_dur:.2f} s | Planos: {len(SHOTS)} | xfade={XFADE_SEC}s")

    with tempfile.TemporaryDirectory(prefix="kuchi_mv_") as tmp:
        work_dir = Path(tmp)

        print(f"[2/4] Renderizando {len(SHOTS)} planos cinematográficos 35mm (4 en paralelo)...")
        rendered: dict[int, tuple[Path, float]] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            futs = [ex.submit(render_shot, i, spec, work_dir) for i, spec in enumerate(SHOTS)]
            for fut in concurrent.futures.as_completed(futs):
                idx, clip_path, dur = fut.result()
                rendered[idx] = (clip_path, dur)
                name = Path(SHOTS[idx][1]).name
                print(f"  ✓ Plano {idx+1:02d}/{len(SHOTS)} [{SHOTS[idx][0]}|{SHOTS[idx][4]}] {name}: {dur:.2f} s")

        ordered = [rendered[i] for i in range(len(SHOTS))]

        chunks = [ordered[i : i + 6] for i in range(0, len(ordered), 6)]
        print(f"[3/4] Uniendo en 2 etapas ({len(chunks)} grupos con xfade={XFADE_SEC} s)...")
        groups: list[tuple[Path, float]] = []
        for g, sub in enumerate(chunks):
            if len(sub) == 1:
                groups.append(sub[0])
                print(f"  ✓ Grupo {g+1}/{len(chunks)} (1 plano directo): {sub[0][1]:.2f} s")
            else:
                g_out = work_dir / f"group_{g}.mp4"
                g_dur = xfade_chain(sub, g_out, crf=17)
                groups.append((g_out, g_dur))
                print(f"  ✓ Grupo {g+1}/{len(chunks)} ({len(sub)} planos): {g_dur:.2f} s")

        silent_master = work_dir / "video_master_silent.mp4"
        v_dur = xfade_chain(groups, silent_master, crf=18)
        diff = abs(v_dur - audio_dur)
        print(f"  ✓ Video ensamblado: {v_dur:.2f} s (Δ vs audio = {diff:.3f} s)")
        if diff > 1.5:
            print(f"ERROR: Desfase excesivo ({diff:.3f} s > 1.5 s)", file=sys.stderr)
            return 2

        print("[4/4] Multiplexando audio original Suno (-c:a copy, cero filtros) + subtítulos SRT español...")
        cmd_mux = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(silent_master),
            "-i", str(MASTER_AUDIO),
            "-i", str(CLEAN_SRT),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-map", "2:0",
            "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "copy",
            "-c:s", "mov_text",
            "-metadata:s:s:0", "language=spa",
            "-metadata:s:s:0", "title=Español (Letra)",
            "-metadata", "title=Justicia de Papel · La Verdad Material (Google Flow ULTRA)",
            "-metadata", "artist=ELEUSIS RADIO (@drtapiavargas)",
            "-metadata", "comment=Ariplantéater / Los Kuchiuyas · Google Flow ULTRA 35mm · Suno ID ce3a3f3a-4a8d-4bc8-afd5-95100d7bd3ad",
            "-movflags", "+faststart",
            str(OUT_MP4),
        ]
        subprocess.run(cmd_mux, check=True)

    final_dur = probe_duration(OUT_MP4)
    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(json.dumps({
        "ok": True,
        "output_mp4": str(OUT_MP4),
        "duration_sec": round(final_dur, 2),
        "audio_duration_sec": round(audio_dur, 2),
        "delta_sec": round(abs(final_dur - audio_dur), 3),
        "size_mb": round(size_mb, 2),
        "cost_usd": 0.0,
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
