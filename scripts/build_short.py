#!/usr/bin/env python3
"""Create a real-time 9:16 animated Short from licensed stills and narration."""
import argparse, json, pathlib, subprocess, sys, tempfile

p = argparse.ArgumentParser()
p.add_argument("--input", required=True)
p.add_argument("--output", required=True)
args = p.parse_args()

root = pathlib.Path(args.input)
out = pathlib.Path(args.output)
story = json.loads((root / "story.json").read_text(encoding="utf-8"))
audio = root / "narration.wav"
scenes = sorted(x for x in (root / "scenes").glob("*") if x.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
if not audio.is_file() or not scenes:
    sys.exit("Need narration.wav and at least one approved scene image.")

requested = float(story.get("target_duration_seconds", 52))
target = requested
if not 45 <= target <= 60:
    sys.exit("Target duration must be 45–60 seconds.")
# Fit narration to the target without appending silence.
probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
    "format=duration", "-of", "json", str(audio)], text=True))
audio_duration = float(probe["format"]["duration"])
target = min(60.0, max(45.0, audio_duration))
tempo = audio_duration / target
if not 0.80 <= tempo <= 1.25:
    sys.exit(f"Narration duration {audio_duration:.1f}s cannot fit {target:.1f}s without unnatural pacing.")
out.parent.mkdir(parents=True, exist_ok=True)

# Render each still as a genuine 30-fps video segment. The previous concat-image
# approach emitted only one frame per still while the audio lasted 52 seconds.
with tempfile.TemporaryDirectory() as td:
    temp = pathlib.Path(td)
    segment_duration = target / len(scenes)
    segment_files = []
    for index, scene in enumerate(scenes):
        segment = temp / f"scene-{index:03d}.mp4"
        vf = (
            "scale=1200:2134:force_original_aspect_ratio=increase,"
            "crop=1200:2134,"
            "zoompan=z='min(zoom+0.00025,1.08)':"
            "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            "d=1:s=1080x1920:fps=30,format=yuv420p"
        )
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-loop", "1", "-framerate", "30", "-t", f"{segment_duration:.4f}",
            "-i", str(scene), "-vf", vf, "-an", "-t", f"{segment_duration:.4f}",
            "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", str(segment),
        ]
        subprocess.run(cmd, check=True)
        segment_files.append(segment)

    concat = temp / "segments.txt"
    concat.write_text(
        "".join(f"file '{item.as_posix()}'\n" for item in segment_files),
        encoding="utf-8",
    )
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat), "-i", str(audio),
        "-map", "0:v:0", "-map", "1:a:0",
        "-af", f"atempo={tempo:.6f}", "-t", f"{target:.2f}",
        "-r", "30", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
        "-movflags", "+faststart", str(out),
    ]
    subprocess.run(cmd, check=True)

print("Built", out)
