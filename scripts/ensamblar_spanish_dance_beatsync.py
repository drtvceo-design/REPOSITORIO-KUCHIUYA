#!/usr/bin/env python3
"""Assemble a beat-locked hyper-realistic music video for spanish-dance-kuchiuya.mp3 ($0 API)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMELINE_PATH = ROOT / "07_KITS_CRECIMIENTO" / "timeline_spanish_dance_kuchiuya.json"
CLIPS_DIR = ROOT / "07_KITS_CRECIMIENTO" / "clips_spanish_dance"
OUT_DIR = ROOT / "07_KITS_CRECIMIENTO"


def build_animatic_clip(
    png_path: Path,
    duration: float,
    out_mp4: Path,
    width: int,
    height: int,
    fps: int,
    zoom_in: bool = True,
) -> None:
    """Create a smooth beat-paced zoom clip from a high-res PNG portrait."""
    frames = max(24, int(round(duration * fps)))
    if zoom_in:
        zoom_expr = "min(zoom+0.0009,1.28)"
    else:
        zoom_expr = "if(lte(on,1),1.24,max(zoom-0.0008,1.00))"

    vf = (
        f"scale={width * 2}:{height * 2}:force_original_aspect_ratio=increase,"
        f"crop={width * 2}:{height * 2},"
        f"zoompan=z='{zoom_expr}':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)*1.08':s={width}x{height}:fps={fps},"
        "format=yuv420p"
    )
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{duration:.3f}", "-i", str(png_path),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def normalize_flow_clip(
    src_mp4: Path,
    duration: float,
    out_mp4: Path,
    width: int,
    height: int,
    fps: int,
) -> None:
    """Fit a downloaded Google Flow clip cleanly to exact beat duration without audio."""
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(src_mp4),
    ], text=True).strip()
    src_dur = max(0.5, float(probe))

    if src_dur >= duration:
        setpts = "setpts=PTS-STARTPTS"
        extra_input = []
    else:
        speed_factor = duration / src_dur
        if speed_factor <= 1.8:
            setpts = f"setpts={speed_factor:.4f}*PTS"
            extra_input = []
        else:
            setpts = "setpts=PTS-STARTPTS"
            extra_input = ["-stream_loop", "-1"]

    vf = (
        f"{setpts},"
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},fps={fps},format=yuv420p"
    )
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        *extra_input, "-i", str(src_mp4),
        "-t", f"{duration:.3f}",
        "-an", "-vf", vf,
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Beat-sync video assembler for spanish-dance-kuchiuya.mp3")
    parser.add_argument("--format", choices=["16:9", "9:16"], default="16:9", help="Output aspect ratio")
    parser.add_argument("--scenes", default="", help="Optional comma-separated scene IDs, e.g. S01,S02,S11")
    parser.add_argument("--fps", type=int, default=24, help="Output framerate")
    parser.add_argument("--dry-run", action="store_true", help="Validate timeline, assets and durations only")
    args = parser.parse_args()

    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    audio_path = Path(timeline["audio_file"])
    if not audio_path.is_file():
        print(f"ERROR: Missing audio file: {audio_path}", file=sys.stderr)
        return 1

    width, height = (1920, 1080) if args.format == "16:9" else (1080, 1920)
    selected = {s.strip().upper() for s in args.scenes.split(",") if s.strip()}
    scenes = [sc for sc in timeline["scenes"] if not selected or sc["id"].upper() in selected]
    if not scenes:
        print("ERROR: No scenes matched --scenes filter.", file=sys.stderr)
        return 1

    missing_pngs = []
    flow_ready = 0
    total_dur = 0.0
    for sc in scenes:
        dur = round(float(sc["end_sec"]) - float(sc["start_sec"]), 3)
        total_dur += dur
        png_path = Path(sc["png_highres_path"])
        flow_mp4 = CLIPS_DIR / f"{sc['id']}.mp4"
        if not png_path.is_file():
            missing_pngs.append(str(png_path))
        if flow_mp4.is_file():
            flow_ready += 1
        mode = "FLOW_MP4" if flow_mp4.is_file() else "PNG_ZOOM_ANIMATIC"
        print(f"  {sc['id']} | {sc['timecode']} ({dur:6.2f}s) | {mode:18s} | {sc['vocalist_name']}")

    if missing_pngs:
        print("ERROR: Missing PNG assets:\n" + "\n".join(missing_pngs), file=sys.stderr)
        return 1

    print(f"Summary: scenes={len(scenes)}, total_dur={total_dur:.2f}s, flow_clips_ready={flow_ready}/{len(scenes)}, target={width}x{height}@{args.fps}fps")
    if args.dry_run:
        return 0

    tag = "16x9" if args.format == "16:9" else "9x16"
    out_path = OUT_DIR / f"VIDEOCLIP_SPANISH_DANCE_KUCHIUYA_{tag}.mp4"

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        part_files = []
        for idx, sc in enumerate(scenes):
            dur = round(float(sc["end_sec"]) - float(sc["start_sec"]), 3)
            part_mp4 = tmp_dir / f"part_{idx:02d}_{sc['id']}.mp4"
            flow_mp4 = CLIPS_DIR / f"{sc['id']}.mp4"
            if flow_mp4.is_file():
                normalize_flow_clip(flow_mp4, dur, part_mp4, width, height, args.fps)
            else:
                build_animatic_clip(
                    Path(sc["png_highres_path"]),
                    dur,
                    part_mp4,
                    width,
                    height,
                    args.fps,
                    zoom_in=(sc["id"] != "S16"),
                )
            part_files.append(part_mp4)

        concat_txt = tmp_dir / "concat.txt"
        concat_lines = [f"file '{p.as_posix()}'" for p in part_files]
        concat_txt.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

        audio_start = float(scenes[0]["start_sec"])
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-ss", f"{audio_start:.3f}", "-t", f"{total_dur:.3f}", "-i", str(audio_path),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(out_path),
        ]
        subprocess.run(cmd, check=True)

    print(f"Exported: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
