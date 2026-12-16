#!/usr/bin/env python3
"""De-clutter and separate cinematic audio stems for Chelo Vargo ($0 API, ffmpeg only)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WAV_BOVEDA = Path(
    "/Users/kuchimac/.gemini/antigravity/scratch/"
    "00_BOVEDA_CENTRAL_SAGA_KUCHIUYA_ARIPLANTEATER/"
    "10_MUSICA_SUNO_CANCIONES_STEMS_Y_VOCES/"
    "38_Suno_Relato_Epico_Cinematico_Drive2026.wav"
)
MP3_FALLBACK = ROOT / "public" / "media" / "audio" / "el-anestesiologo-chelo-vargo.mp3"
TIMELINE_PATH = ROOT / "07_KITS_CRECIMIENTO" / "timeline_trailer_chelo_vargo.json"
OUT_DIR = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO" / "01_MUSICA_Y_STEMS"

OUT_REMASTER = OUT_DIR / "01_EL_ANESTESIOLOGO_REMASTER_CINEMATICO_LIMPIO.mp3"
OUT_MEDLEY = OUT_DIR / "02_EL_ANESTESIOLOGO_TRAILER_MEDLEY_CINEMATICO_LIMPIO_2m48.mp3"
OUT_BED = OUT_DIR / "03_EL_ANESTESIOLOGO_BED_INSTRUMENTAL_CINE.mp3"
OUT_VOCAL = OUT_DIR / "04_EL_ANESTESIOLOGO_GUIA_VOCAL_CENTER.mp3"


def ffprobe_info(path: Path) -> dict:
    """Return duration and size from ffprobe."""
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration,size,bit_rate",
            "-of", "json",
            str(path),
        ],
        text=True,
    )
    return json.loads(out)["format"]


def measure_loudness(path: Path) -> dict:
    """Measure integrated LUFS and LRA using ffmpeg ebur128."""
    proc = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=True,
    )
    summary = {}
    for line in proc.stderr.splitlines():
        st = line.strip()
        if st.startswith("I:") or st.startswith("LRA:"):
            parts = st.split(":", 1)
            if len(parts) == 2:
                summary[parts[0].strip()] = parts[1].strip()
    return summary


def build_remaster(src: Path, dst: Path) -> None:
    """De-clutter dense rock-opera mix for warm, open 35mm cinema headroom (-16 LUFS)."""
    af = (
        "highpass=f=32,"
        "equalizer=f=68:t=q:w=1.1:g=2.0,"
        "equalizer=f=310:t=q:w=1.2:g=-3.8,"
        "equalizer=f=3200:t=q:w=1.4:g=-2.8,"
        "equalizer=f=10500:t=q:w=0.9:g=1.8,"
        "stereotools=mlev=0.92:slev=1.18,"
        "loudnorm=I=-16:TP=-1.5:LRA=11"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src),
            "-af", af,
            "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100",
            str(dst),
        ],
        check=True,
    )


def build_clean_medley(remaster_mp3: Path, timeline: dict, dst: Path) -> None:
    """Slice 5 trailer segments from clean remaster with 0.6s triangular crossfades."""
    segs = timeline["audio_medley_segments"]
    cf = float(timeline["meta"].get("crossfade_sec", 0.6))

    filter_parts = []
    for idx, seg in enumerate(segs):
        s0 = float(seg["src_start_sec"])
        s1 = float(seg["src_end_sec"])
        filter_parts.append(
            f"[0:a]atrim=start={s0:.3f}:end={s1:.3f},asetpts=PTS-STARTPTS[a{idx}]"
        )

    cur = "a0"
    for idx in range(1, len(segs)):
        nxt = f"m{idx}"
        filter_parts.append(
            f"[{cur}][a{idx}]acrossfade=d={cf:.2f}:c1=tri:c2=tri[{nxt}]"
        )
        cur = nxt

    expected_dur = sum(float(s["raw_duration_sec"]) for s in segs) - cf * (len(segs) - 1)
    fade_start = max(1.0, expected_dur - 2.0)
    filter_parts.append(
        f"[{cur}]afade=t=in:st=0:d=0.4,afade=t=out:st={fade_start:.3f}:d=2.0,loudnorm=I=-16:TP=-1.5:LRA=10[aout]"
    )

    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(remaster_mp3),
            "-filter_complex", ";".join(filter_parts),
            "-map", "[aout]",
            "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100",
            str(dst),
        ],
        check=True,
    )


def build_instrumental_bed(src: Path, dst: Path) -> None:
    """Create Mid/Side vocal-attenuated cinema bed preserving mono sub-bass (<140 Hz)."""
    fc = (
        "[0:a]asplit=2[hi_in][sub_in];"
        "[hi_in]highpass=f=140,stereotools=mode=ms>lr:mlev=0.16:slev=1.28,"
        "equalizer=f=310:t=q:w=1.2:g=-3.0,equalizer=f=1800:t=q:w=1.0:g=-3.0[hi_bed];"
        "[sub_in]lowpass=f=140,pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1[sub_mono];"
        "[hi_bed][sub_mono]amix=inputs=2:duration=longest:normalize=0,"
        "loudnorm=I=-18:TP=-1.5:LRA=11[aout]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src),
            "-filter_complex", fc,
            "-map", "[aout]",
            "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100",
            str(dst),
        ],
        check=True,
    )


def build_vocal_guide(src: Path, dst: Path) -> None:
    """Extract center-channel mono vocal/melody guide for lip-sync timing."""
    af = (
        "pan=mono|c0=0.5*c0+0.5*c1,"
        "highpass=f=170,lowpass=f=5200,"
        "equalizer=f=2400:t=q:w=1.2:g=2.5,"
        "loudnorm=I=-16:TP=-1.5"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src),
            "-af", af,
            "-c:a", "libmp3lame", "-b:a", "160k", "-ar", "44100",
            str(dst),
        ],
        check=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Process clean cinema audio stems for Chelo Vargo")
    parser.add_argument("--dry-run", action="store_true", help="Verify source files only")
    args = parser.parse_args()

    src = WAV_BOVEDA if WAV_BOVEDA.is_file() else MP3_FALLBACK
    if not src.is_file():
        print(f"ERROR: No master audio found at {WAV_BOVEDA} or {MP3_FALLBACK}", file=sys.stderr)
        return 1
    if not TIMELINE_PATH.is_file():
        print(f"ERROR: Missing timeline JSON: {TIMELINE_PATH}", file=sys.stderr)
        return 1

    print(f"Master source: {src}")
    if args.dry_run:
        return 0

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))

    print("1/4 Building clean cinematic remaster (-16 LUFS)...")
    build_remaster(src, OUT_REMASTER)

    print("2/4 Building clean 02:48 trailer medley...")
    build_clean_medley(OUT_REMASTER, timeline, OUT_MEDLEY)

    print("3/4 Building instrumental cinema bed (-18 LUFS)...")
    build_instrumental_bed(src, OUT_BED)

    print("4/4 Building center vocal guide...")
    build_vocal_guide(src, OUT_VOCAL)

    print("\n=== VERIFICATION SUMMARY ===")
    for p in [OUT_REMASTER, OUT_MEDLEY, OUT_BED, OUT_VOCAL]:
        info = ffprobe_info(p)
        mb = int(info["size"]) / (1024 * 1024)
        dur = float(info["duration"])
        print(f"  {p.name}: {dur:.2f}s | {mb:.2f} MB | {info['bit_rate']} bps")

    loud = measure_loudness(OUT_REMASTER)
    print(f"Remaster loudness: {loud}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
