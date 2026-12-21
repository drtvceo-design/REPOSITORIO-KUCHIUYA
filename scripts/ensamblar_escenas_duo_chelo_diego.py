#!/usr/bin/env python3
"""
Ensamblador del Reel Especial «Dúo Chelo Vargo & Diego Cruz Cabalgando»
Película / Serie: «El Anestesiólogo: El Colla que Doblegó al Beni» (1953–2020)

- Auto-actualizable: para cada plano prioriza los clips nativos de Google Flow ULTRA
  (34_duo_01..39_duo_06 y 29_cab_04..31_cab_06) dentro de 05_EXTERIORES_FLOW_ULTRA_CAP1/
  conservando su audio ambiente real; si aún no están en disco, usa limpiamente nuestros
  6 clips HD verificados de dos jinetes en 04_ESCENAS_YOUTUBE_JINETES_CABALLO/01_CLIPS_CABALLO_Y_ESCENAS/
  con encuadres variados (abierto, perfil cerrado, contraluz, color tormenta/noche/dorado).
- Banda sonora: 03_PARTE_3_DIEGO_CRUZ_MOCOVI_Y_SUCRE_1m20.mp3 (eje Chelo + Diego Cruz).
- Ambiente de respaldo: brisa estéreo suave y aterciopelada de sabana (cero clics/ruido áspero).
- Exporta:
    1) 3 maestras en 08_ESCENAS_DUO_CHELO_Y_DIEGO_CABALGANDO/:
       - 01_DUO_CHELO_Y_DIEGO_CABALGANDO_MIX_CINE.mp4
       - 02_DUO_CHELO_Y_DIEGO_SOLO_AMBIENTE.mp4
       - 03_DUO_CHELO_Y_DIEGO_SOLO_BANDA_SONORA.mp4
    2) 6 escenas individuales × 2 modos (MIX_CINE + SOLO_AMBIENTE = 12 MP4s) en 01_ESCENAS_INDIVIDUALES/
Costo API: $0 (100% ffmpeg + Python stdlib local).
"""

from __future__ import annotations

import json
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
OUT_DIR = PELI / "08_ESCENAS_DUO_CHELO_Y_DIEGO_CABALGANDO"
IND_DIR = OUT_DIR / "01_ESCENAS_INDIVIDUALES"

SONG_DUO = (
    PELI
    / "01_MUSICA_Y_STEMS"
    / "08_CANCION_DIVIDIDA_POR_ACTOS"
    / "03_PARTE_3_DIEGO_CRUZ_MOCOVI_Y_SUCRE_1m20.mp3"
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


def pick_source(candidates: list[str], fallback_path: Path) -> tuple[Path, bool]:
    for fname in candidates:
        fp = FLOW_DIR / fname
        if fp.is_file() and fp.stat().st_size > 100_000:
            return fp, True
    return fallback_path, False


def synth_velvet_breeze(out_wav: Path, duration: float, intensity: float = 0.34, seed: int = 1982) -> None:
    """Brisa estéreo suave y orgánica de sabana (2 polos LP + leve oleaje estéreo, cero clics)."""
    rng = random.Random(seed)
    n_samples = int(round(duration * SR))
    buf_l = [0.0] * n_samples
    buf_r = [0.0] * n_samples
    lp_l1 = lp_l2 = lp_l3 = 0.0
    lp_r1 = lp_r2 = lp_r3 = 0.0
    wa, aa = 0.010, 0.042
    for i in range(n_samples):
        t = i / SR
        sl = 0.62 + 0.38 * math.sin(2.0 * math.pi * 0.12 * t + seed)
        sr = 0.62 + 0.38 * math.sin(2.0 * math.pi * 0.10 * t + seed + 1.5)
        nl, nr = rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)
        lp_l1 += wa * (nl - lp_l1)
        lp_l2 += wa * (lp_l1 - lp_l2)
        lp_l3 += aa * (nl - lp_l3)
        lp_r1 += wa * (nr - lp_r1)
        lp_r2 += wa * (lp_r1 - lp_r2)
        lp_r3 += aa * (nr - lp_r3)
        buf_l[i] = (lp_l2 * 1.15 + (lp_l3 - lp_l2) * 0.08) * intensity * sl
        buf_r[i] = (lp_r2 * 1.15 + (lp_r3 - lp_r2) * 0.08) * intensity * sr

    fade_n = min(int(0.30 * SR), n_samples // 4)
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
            struct.pack_into(
                "<hh",
                frames,
                i * 4,
                max(-32767, min(32767, int(buf_l[i] * 32767.0))),
                max(-32767, min(32767, int(buf_r[i] * 32767.0))),
            )
        wf.writeframes(frames)


def render_seg(
    src: Path,
    out_v: Path,
    dur: float,
    start: float,
    zoom: float,
    hflip: bool,
    cy_bias: float,
    grade: str,
) -> float:
    sdur = get_dur(src)
    avail = max(0.5, sdur - start - 0.06)
    speed = 1.0
    in_dur = dur
    if avail < dur:
        speed = max(0.65, avail / dur)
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

    grades = {
        "golden": "eq=saturation=1.16:contrast=1.06:brightness=0.015,colorbalance=rs=0.03:gs=0.01:bs=-0.03",
        "emerald": "eq=saturation=1.18:contrast=1.07:brightness=0.008,colorbalance=rs=-0.01:gs=0.03:bs=0.01",
        "storm": "eq=saturation=0.98:contrast=1.12:brightness=-0.015,colorbalance=rs=-0.025:gs=0.0:bs=0.045",
        "moonlight": "eq=saturation=0.82:contrast=1.10:brightness=-0.04,colorbalance=rs=-0.04:gs=-0.005:bs=0.065",
        "sunset": "eq=saturation=1.22:contrast=1.08:brightness=0.01,colorbalance=rs=0.045:gs=0.012:bs=-0.035",
        "twilight": "eq=saturation=1.10:contrast=1.08:brightness=-0.01,colorbalance=rs=0.02:gs=0.0:bs=0.035",
    }
    vf.append(grades.get(grade, grades["golden"]))
    vf.append(f"fps={FPS},tpad=stop_mode=clone:stop_duration=0.4,trim=0:{dur:.3f},setpts=PTS-STARTPTS,format=yuv420p")

    run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{start:.3f}", "-i", str(src), "-t", f"{in_dur + 0.15:.3f}", "-an",
            "-vf", ",".join(vf),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-r", str(FPS), "-pix_fmt", "yuv420p", str(out_v),
        ],
        f"render {out_v.name}",
    )
    return get_dur(out_v)


def build_ambient(src: Path, out_wav: Path, dur: float, start: float, intensity: float, seed: int) -> str:
    if has_audio(src):
        fo = max(0.35, dur - 0.5)
        run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-ss", f"{start:.3f}", "-i", str(src), "-t", f"{dur:.3f}",
                "-af", f"aresample={SR},apad=whole_dur={dur:.3f},atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,"
                       f"loudnorm=I=-18:TP=-1.5:LRA=9,afade=t=in:st=0:d=0.25,afade=t=out:st={fo:.2f}:d=0.45",
                "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav),
            ],
            f"native amb {src.name}",
        )
        return "Flow nativo"
    synth_velvet_breeze(out_wav, dur, intensity=intensity, seed=seed)
    return "Brisa sabana"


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


def mux_mp4(v_in: Path, a_in: Path, out_mp4: Path, dur: float, fade: bool = True) -> None:
    fo = max(0.8, dur - 1.8)
    args = ["ffmpeg", "-y", "-v", "error", "-i", str(v_in), "-i", str(a_in), "-map", "0:v:0", "-map", "1:a:0"]
    if fade:
        args += ["-vf", f"fade=t=in:st=0:d=0.6,fade=t=out:st={fo:.2f}:d=1.8,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p"]
    else:
        args += ["-c:v", "copy"]
    args += ["-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-movflags", "+faststart", "-shortest", str(out_mp4)]
    run(args, f"mux {out_mp4.name}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    IND_DIR.mkdir(parents=True, exist_ok=True)

    # 6 escenas temáticas distintas del dúo Chelo Vargo & Diego Cruz (auto-upgradables con Flow DUO_01..06 / CAB_04..06)
    scenes = [
        ("01_CRUCE_RIO_ATARDECER", ["34_duo_01_cruce_rio_atardecer.mp4"], YT_DIR / "04_dos_jinetes_sabana_palmeras.mp4", 6.0, 0.0, 1.00, False, 0.45, "sunset", 0.36, "Cruce de río / Sabana dorada"),
        ("02_SELVA_RAYOS_SOL", ["35_duo_02_selva_rayos_sol.mp4"], YT_DIR / "13_dos_jinetes_selva_verde_rifles.mp4", 5.6, 0.0, 1.04, False, 0.42, "emerald", 0.30, "Selva tropical con rayos de sol"),
        ("03_GALOPE_TORMENTA", ["36_duo_03_galope_tormenta_relampagos.mp4", "29_cab_04_duo_dron_alto.mp4"], YT_DIR / "07_dos_jinetes_carga_caballeria.mp4", 5.4, 0.0, 1.05, False, 0.44, "storm", 0.44, "Galope frontal bajo tormenta"),
        ("04_NOCHE_LUNA_LLENA", ["37_duo_04_noche_luna_llena.mp4", "31_cab_06_duo_trasero_sol.mp4"], YT_DIR / "05_dos_jinetes_contraluz_galope.mp4", 5.0, 0.0, 1.02, True, 0.46, "moonlight", 0.26, "Cabalgata nocturna a la luna"),
        ("05_PRIMER_PLANO_COMPLICIDAD", ["38_duo_05_primer_plano_complicidad.mp4", "30_cab_05_duo_perfil_lateral.mp4"], YT_DIR / "06_dos_jinetes_polvo_dorado.mp4", 5.4, 0.0, 1.16, False, 0.30, "golden", 0.34, "Primer plano de complicidad"),
        ("06_LLEGADA_ESTANCIA_TRANQUERA", ["39_duo_06_llegada_estancia_tranquera.mp4"], YT_DIR / "12_dos_jinetes_atardecer_heroico.mp4", 3.8, 0.0, 1.02, False, 0.40, "twilight", 0.28, "Llegada a la estancia al ocaso"),
    ]

    # También sumamos un segundo bloque de dinamismo con planos inversos / cerrados para un Reel de ~56 s
    extra_cuts = [
        ("04_dos_jinetes_sabana_palmeras.mp4", 0.8, 1.18, True, 0.34, "golden", 0.36, ["30_cab_05_duo_perfil_lateral.mp4"]),
        ("06_dos_jinetes_polvo_dorado.mp4", 0.6, 1.10, True, 0.42, "sunset", 0.40, ["29_cab_04_duo_dron_alto.mp4"]),
        ("13_dos_jinetes_selva_verde_rifles.mp4", 0.6, 1.16, True, 0.38, "emerald", 0.32, ["31_cab_06_duo_trasero_sol.mp4"]),
        ("12_dos_jinetes_atardecer_heroico.mp4", 0.2, 1.14, True, 0.32, "sunset", 0.30, ["34_duo_01_cruce_rio_atardecer.mp4"]),
    ]

    print("=== Montando Reel Especial Dúo Chelo Vargo & Diego Cruz ===", flush=True)
    flow_count = 0

    with tempfile.TemporaryDirectory(prefix="duo_reel_") as td:
        tmp = Path(td)
        master_vs: list[Path] = []
        master_as: list[Path] = []
        total_dur = 0.0

        # 6 escenas principales -> también exportadas como individuales (MIX_CINE + SOLO_AMBIENTE)
        for idx, (slug, flow_cands, fb, dur, st, z, hf, cy, grade, inten, label) in enumerate(scenes):
            src, is_flow = pick_source(flow_cands, fb)
            if is_flow:
                flow_count += 1
            ov = tmp / f"v_{idx:02d}.mp4"
            oa = tmp / f"a_{idx:02d}.wav"
            rd = render_seg(src, ov, dur, st, z, hf, cy, grade)
            amode = build_ambient(src, oa, rd, st, inten, seed=2100 + idx * 13)
            master_vs.append(ov)
            master_as.append(oa)
            total_dur += rd

            # Exportar escena individual (Mix Cine + Solo Ambiente)
            s_off = (idx * 11.0) % max(1.0, get_dur(SONG_DUO) - rd - 1.0)
            os_wav = tmp / f"ms_{idx:02d}.wav"
            fo_s = max(0.4, rd - 0.7)
            run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{s_off:.2f}", "-t", f"{rd:.3f}", "-i", str(SONG_DUO),
                    "-af", f"loudnorm=I=-14.5:TP=-1.2:LRA=9,afade=t=in:st=0:d=0.35,afade=t=out:st={fo_s:.2f}:d=0.65",
                    "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(os_wav),
                ],
                f"ind song {slug}",
            )
            omix_wav = tmp / f"mmix_{idx:02d}.wav"
            run(
                [
                    "ffmpeg", "-y", "-v", "error", "-i", str(os_wav), "-i", str(oa),
                    "-filter_complex", "[0:a]volume=0.92[s];[1:a]volume=0.34[a];[s][a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14.0:TP=-1.0:LRA=9[o]",
                    "-map", "[o]", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(omix_wav),
                ],
                f"ind mix {slug}",
            )
            mux_mp4(ov, omix_wav, IND_DIR / f"{slug}_MIX_CINE.mp4", rd, fade=False)
            mux_mp4(ov, oa, IND_DIR / f"{slug}_SOLO_AMBIENTE.mp4", rd, fade=False)
            tag = "FLOW ULTRA" if is_flow else "Local HD"
            print(f"  [OK] {slug} ({tag} · {rd:.2f}s · {amode}) -> individual MIX + AMBIENTE", flush=True)

        # 4 cortes extra para dinamismo en el Reel Maestro
        for j, (fb_name, st, z, hf, cy, grade, inten, flow_cands) in enumerate(extra_cuts):
            src, is_flow = pick_source(flow_cands, YT_DIR / fb_name)
            if is_flow:
                flow_count += 1
            ov = tmp / f"vx_{j:02d}.mp4"
            oa = tmp / f"ax_{j:02d}.wav"
            rd = render_seg(src, ov, 4.4 if j < 3 else 3.6, st, z, hf, cy, grade)
            build_ambient(src, oa, rd, st, inten, seed=2500 + j * 19)
            master_vs.append(ov)
            master_as.append(oa)
            total_dur += rd

        vlist = tmp / "vlist.txt"
        vlist.write_text("\n".join(f"file '{p}'" for p in master_vs) + "\n", encoding="utf-8")
        mv = tmp / "mv.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(vlist), "-c", "copy", str(mv)], "concat v")

        alist = tmp / "alist.txt"
        alist.write_text("\n".join(f"file '{p}'" for p in master_as) + "\n", encoding="utf-8")
        ma_raw = tmp / "ma_raw.wav"
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(alist), "-c", "copy", str(ma_raw)], "concat a")
        ma = tmp / "ma.wav"
        loudnorm_two_pass(ma_raw, ma, target_i=-17.5)

        fo_t = max(1.0, total_dur - 2.2)
        ms_raw = tmp / "ms_raw.wav"
        run(
            [
                "ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(SONG_DUO),
                "-af", f"atrim=0:{total_dur:.3f},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.5,afade=t=out:st={fo_t:.2f}:d=2.2",
                "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(ms_raw),
            ],
            "duo song track",
        )
        ms = tmp / "ms.wav"
        loudnorm_two_pass(ms_raw, ms, target_i=-14.5)

        mmix_raw = tmp / "mmix_raw.wav"
        run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(ms), "-i", str(ma),
                "-filter_complex", f"[0:a]volume=0.92[s];[1:a]volume=0.34[a];[s][a]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={fo_t:.2f}:d=2.2[o]",
                "-map", "[o]", "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(mmix_raw),
            ],
            "duo mix",
        )
        mmix = tmp / "mmix.wav"
        loudnorm_two_pass(mmix_raw, mmix, target_i=-14.0)

        m1 = OUT_DIR / "01_DUO_CHELO_Y_DIEGO_CABALGANDO_MIX_CINE.mp4"
        m2 = OUT_DIR / "02_DUO_CHELO_Y_DIEGO_SOLO_AMBIENTE.mp4"
        m3 = OUT_DIR / "03_DUO_CHELO_Y_DIEGO_SOLO_BANDA_SONORA.mp4"
        mux_mp4(mv, mmix, m1, total_dur, fade=True)
        mux_mp4(mv, ma, m2, total_dur, fade=True)
        mux_mp4(mv, ms, m3, total_dur, fade=True)

        # Miniaturas de verificación
        for lbl, ts in [("01_dorado", 3.0), ("02_nocturno_storm", 19.0)]:
            run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(m1), "-frames:v", "1", "-q:v", "2", f"/tmp/verify_duo_{lbl}.jpg"], f"thumb {lbl}")

        print(f"\n=== 3 Maestras Exportadas ({total_dur:.2f} s | Clips Flow en disco: {flow_count}/10) ===")
        for mp in (m1, m2, m3):
            print(f"  [OK] {mp.name} ({mp.stat().st_size / 1e6:.2f} MB)")
        print(f"=== 12 Clips Individuales en {IND_DIR} ===")


if __name__ == "__main__":
    main()
