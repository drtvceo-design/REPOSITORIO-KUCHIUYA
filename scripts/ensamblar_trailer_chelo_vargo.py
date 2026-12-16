#!/usr/bin/env python3
"""Beat-synced trailer audio medley & 35mm cinema assembler for Chelo Vargo ($0 API)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMELINE_PATH = ROOT / "07_KITS_CRECIMIENTO" / "timeline_trailer_chelo_vargo.json"
OUT_BASE = ROOT / "output" / "trailer_chelo_vargo"
CLIPS_DIR = OUT_BASE / "clips"
MEDLEY_AUDIO = OUT_BASE / "audio_trailer_medley_2m51.mp3"


def pick_font() -> str:
    """Return an existing macOS font path for ffmpeg drawtext."""
    candidates = [
        "/System/Library/Fonts/Supplemental/Georgia.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for c in candidates:
        if Path(c).is_file():
            return c
    return ""


def escape_drawtext(text: str) -> str:
    """Escape characters safely for ffmpeg drawtext filter."""
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
    )


def ffprobe_duration(path: Path) -> float:
    """Read exact media duration in seconds via ffprobe."""
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def build_medley_audio(timeline: dict, master_audio: Path, out_mp3: Path) -> float:
    """Slice 5 musical blocks from master MP3 with 0.6s crossfades + loudnorm."""
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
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
        f"[{cur}]afade=t=in:st=0:d=0.4,afade=t=out:st={fade_start:.3f}:d=2.0,loudnorm=I=-14:TP=-1.5:LRA=9[aout]"
    )

    fc = ";".join(filter_parts)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(master_audio),
        "-filter_complex", fc,
        "-map", "[aout]",
        "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100",
        str(out_mp3),
    ]
    subprocess.run(cmd, check=True)
    return ffprobe_duration(out_mp3)


def apply_title_and_letterbox(
    vf_base: str,
    title_card: str,
    duration: float,
    width: int,
    height: int,
    font_path: str,
) -> str:
    """Append 2.39:1 cinema letterbox bars and optional gold title card overlay."""
    filters = [vf_base]
    if width > height:
        bar_h = int(round(height * 0.10))
        filters.append(f"drawbox=x=0:y=0:w={width}:h={bar_h}:color=black:t=fill")
        filters.append(f"drawbox=x=0:y={height - bar_h}:w={width}:h={bar_h}:color=black:t=fill")

    if title_card and font_path:
        safe_txt = escape_drawtext(title_card)
        t_in = min(0.7, duration * 0.15)
        t_out = max(t_in + 0.5, duration - 0.7)
        font_sz = 36 if width >= 1920 else 28
        filters.append(
            f"drawtext=fontfile={font_path}:text='{safe_txt}':"
            f"fontcolor=#F5D076:fontsize={font_sz}:"
            f"x=(w-text_w)/2:y=h-text_h-130:"
            f"box=1:boxcolor=black@0.72:boxborderw=18:"
            f"enable='between(t,{t_in:.2f},{t_out:.2f})'"
        )
    elif title_card and not font_path:
        pass

    filters.append("format=yuv420p")
    return ",".join(filters)


def build_animatic_shot(
    img_path: Path,
    duration: float,
    out_mp4: Path,
    width: int,
    height: int,
    fps: int,
    zoom_in: bool,
    title_card: str,
    font_path: str,
) -> None:
    """Render a 35mm Ken Burns cinema preview shot from a portrait WebP/PNG."""
    frames = max(24, int(round(duration * fps)))
    if zoom_in:
        z_expr = "min(zoom+0.0008,1.24)"
    else:
        z_expr = "if(lte(on,1),1.22,max(zoom-0.0007,1.00))"

    vf_base = (
        f"scale={width * 2}:{height * 2}:force_original_aspect_ratio=increase,"
        f"crop={width * 2}:{height * 2},"
        f"zoompan=z='{z_expr}':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)*1.05':s={width}x{height}:fps={fps}"
    )
    vf = apply_title_and_letterbox(vf_base, title_card, duration, width, height, font_path)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{duration:.3f}", "-i", str(img_path),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def normalize_flow_shot(
    src_mp4: Path,
    duration: float,
    out_mp4: Path,
    width: int,
    height: int,
    fps: int,
    title_card: str,
    font_path: str,
) -> None:
    """Scale, trim/time-fit, letterbox, and title-overlay a real Google Flow clip."""
    src_dur = max(0.5, ffprobe_duration(src_mp4))
    extra_input = []
    if src_dur >= duration:
        setpts = "setpts=PTS-STARTPTS"
    else:
        factor = duration / src_dur
        if factor <= 1.8:
            setpts = f"setpts={factor:.4f}*PTS"
        else:
            setpts = "setpts=PTS-STARTPTS"
            extra_input = ["-stream_loop", "-1"]

    vf_base = (
        f"{setpts},"
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},fps={fps}"
    )
    vf = apply_title_and_letterbox(vf_base, title_card, duration, width, height, font_path)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        *extra_input, "-i", str(src_mp4),
        "-t", f"{duration:.3f}",
        "-an", "-vf", vf,
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def dry_run(timeline: dict, master_audio: Path) -> int:
    """Validate all reference images, audio, medley segments, and Flow clip slots."""
    shots = timeline["shots"]
    segs = timeline["audio_medley_segments"]
    cf = float(timeline["meta"].get("crossfade_sec", 0.6))
    medley_dur = sum(float(s["raw_duration_sec"]) for s in segs) - cf * (len(segs) - 1)
    shot_dur = sum(float(s["duration_sec"]) for s in shots)

    missing_imgs = []
    flow_count = 0
    for idx, sh in enumerate(shots):
        img = Path(sh["ref_image_abs"])
        if not img.is_file():
            missing_imgs.append((sh["id"], str(img)))
        clip = CLIPS_DIR / f"{sh['id']}.mp4"
        has_clip = clip.is_file()
        if has_clip:
            flow_count += 1
        tag = "FLOW_MP4" if has_clip else "ANIMATIC_IMG"
        print(
            f"  [{sh['id']}] {sh['start_sec']:5.1f}s -> {sh['end_sec']:5.1f}s "
            f"({sh['duration_sec']:4.1f}s) | {tag:12s} | {sh['nft_id']} | {sh['character_name']}"
        )
        if idx > 0:
            prev_end = float(shots[idx - 1]["end_sec"])
            if abs(prev_end - float(sh["start_sec"])) > 0.05:
                print(f"ERROR: Timeline gap/overlap at {sh['id']}", file=sys.stderr)
                return 1

    print("\n--- SUMMARY ---")
    print(f"Master audio : {master_audio} (exists={master_audio.is_file()})")
    print(f"Medley audio : {MEDLEY_AUDIO} (exists={MEDLEY_AUDIO.is_file()})")
    print(f"Medley sum   : {medley_dur:.2f}s across {len(segs)} segments")
    print(f"Shots sum    : {shot_dur:.2f}s across {len(shots)} shots")
    print(f"Images valid : {len(shots) - len(missing_imgs)}/{len(shots)}")
    print(f"Flow clips   : {flow_count}/{len(shots)} in {CLIPS_DIR}")

    if not master_audio.is_file():
        print("ERROR: Missing master audio.", file=sys.stderr)
        return 1
    if missing_imgs:
        print(f"ERROR: Missing reference images: {missing_imgs}", file=sys.stderr)
        return 1
    if abs(medley_dur - shot_dur) > 0.2:
        print("ERROR: Medley duration and shots sum mismatch.", file=sys.stderr)
        return 1
    return 0


def render_video(timeline: dict, master_audio: Path, aspect: str, mode: str) -> int:
    """Render full 16:9 or 9:16 trailer MP4 from Flow clips + animatic fallbacks."""
    OUT_BASE.mkdir(parents=True, exist_ok=True)
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    if not MEDLEY_AUDIO.is_file():
        print("Building trailer medley audio first...")
        build_medley_audio(timeline, master_audio, MEDLEY_AUDIO)

    audio_to_mux = MEDLEY_AUDIO if mode == "trailer" else master_audio
    width, height = (1920, 1080) if aspect == "16:9" else (1080, 1920)
    fps = int(timeline["meta"].get("fps", 24))
    font_path = pick_font()

    shots = timeline["shots"]
    flow_count = sum(1 for sh in shots if (CLIPS_DIR / f"{sh['id']}.mp4").is_file())
    tag = "MASTER" if flow_count == len(shots) else "ANIMATIC"
    suffix = "16x9" if aspect == "16:9" else "9x16"
    mode_tag = "TRAILER" if mode == "trailer" else "HIMNO_COMPLETO"
    out_mp4 = OUT_BASE / f"{mode_tag}_CHELO_VARGO_{tag}_{suffix}.mp4"

    with tempfile.TemporaryDirectory(prefix="chelo_trailer_") as tmp:
        tmp_dir = Path(tmp)
        part_files = []
        repeat_count = 1 if mode == "trailer" else 3
        all_shots = (shots * repeat_count) if repeat_count > 1 else shots
        target_dur = ffprobe_duration(audio_to_mux)
        acc = 0.0

        for idx, sh in enumerate(all_shots):
            dur = float(sh["duration_sec"])
            if mode == "full" and acc + dur > target_dur:
                dur = max(0.5, target_dur - acc)
            if dur <= 0.1:
                break
            part = tmp_dir / f"part_{idx:03d}_{sh['id']}.mp4"
            flow_src = CLIPS_DIR / f"{sh['id']}.mp4"
            title_card = sh.get("title_card", "")
            if flow_src.is_file():
                normalize_flow_shot(flow_src, dur, part, width, height, fps, title_card, font_path)
            else:
                build_animatic_shot(
                    Path(sh["ref_image_abs"]),
                    dur,
                    part,
                    width,
                    height,
                    fps,
                    zoom_in=(idx % 2 == 0),
                    title_card=title_card,
                    font_path=font_path,
                )
            part_files.append(part)
            acc += dur
            if mode == "full" and acc >= target_dur - 0.05:
                break

        concat_txt = tmp_dir / "concat.txt"
        lines = []
        for pf in part_files:
            lines.append(f"file '{pf}'")
        concat_txt.write_text("\n".join(lines), encoding="utf-8")

        video_only = tmp_dir / "video_only.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-c", "copy", str(video_only),
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(video_only),
                "-i", str(audio_to_mux),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart",
                str(out_mp4),
            ],
            check=True,
        )
    print(f"Rendered OK: {out_mp4} ({ffprobe_duration(out_mp4):.2f}s)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Beat-synced trailer assembler for Chelo Vargo")
    parser.add_argument("--dry-run", action="store_true", help="Validate assets, medley, and 22 shot slots")
    parser.add_argument("--build-audio", action="store_true", help="Render 2:48 medley MP3 audio")
    parser.add_argument("--build-animatic", "--render", dest="render", action="store_true", help="Render MP4 video")
    parser.add_argument("--aspect", choices=["16:9", "9:16"], default="16:9", help="Video aspect ratio")
    parser.add_argument("--mode", choices=["trailer", "full"], default="trailer", help="Trailer medley or full 07:09 song")
    args = parser.parse_args()

    if not TIMELINE_PATH.is_file():
        print(f"ERROR: Timeline not found: {TIMELINE_PATH}", file=sys.stderr)
        return 1

    timeline = json.loads(TIMELINE_PATH.read_text(encoding="utf-8"))
    master_audio = (TIMELINE_PATH.parent / timeline["meta"]["master_audio_rel"]).resolve()

    if args.dry_run:
        rc = dry_run(timeline, master_audio)
        if rc != 0:
            return rc

    if args.build_audio:
        dur = build_medley_audio(timeline, master_audio, MEDLEY_AUDIO)
        print(f"Audio medley built OK: {MEDLEY_AUDIO} ({dur:.2f}s)")

    if args.render:
        return render_video(timeline, master_audio, args.aspect, args.mode)

    if not (args.dry_run or args.build_audio or args.render):
        return dry_run(timeline, master_audio)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
