#!/usr/bin/env python3
"""Fail-closed technical quality control; verifies the video stream, not just container duration."""
import argparse, json, pathlib, subprocess, sys

parser = argparse.ArgumentParser()
parser.add_argument("--video", required=True)
parser.add_argument("--story", required=True)
args = parser.parse_args()
video_path = pathlib.Path(args.video)
story = json.loads(pathlib.Path(args.story).read_text(encoding="utf-8"))
checks, details = {}, {}

try:
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video_path)
    ], text=True))
    streams = probe.get("streams", [])
    video = next((x for x in streams if x.get("codec_type") == "video"), {})
    audio = next((x for x in streams if x.get("codec_type") == "audio"), {})
    format_duration = float(probe.get("format", {}).get("duration", 0))
    video_duration = float(video.get("duration", 0))
    frame_count = int(video.get("nb_frames") or 0)
    audio_duration = float(audio.get("duration") or 0)
    decode = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(video_path), "-f", "null", "-"], capture_output=True, text=True)
    size = video_path.stat().st_size if video_path.exists() else 0
    checks = {
        "probe_success": bool(video and audio),
        "duration_45_to_60": 45 <= format_duration <= 60,
        "video_stream_duration_45_to_60": 45 <= video_duration <= 60,
        "video_has_sufficient_frames": frame_count >= 1000,
        "vertical_1080x1920": video.get("width") == 1080 and video.get("height") == 1920,
        "audio_present": bool(audio),
        "audio_duration_matches_video": abs(audio_duration - video_duration) <= 0.5,
        "full_decode_success": decode.returncode == 0,
        "file_nonempty": size > 100000,
        "metadata_explicit_made_for_kids": isinstance(story.get("made_for_kids"), bool),
        "english_metadata": story.get("language") == "en",
    }
    details = {
        "container_duration_seconds": round(format_duration, 2),
        "video_duration_seconds": round(video_duration, 2),
        "audio_duration_seconds": round(audio_duration, 2),
        "decode_error": decode.stderr[:1000],
        "video_frame_count": frame_count,
        "width": video.get("width"),
        "height": video.get("height"),
        "file_size_bytes": size,
        "video_codec": video.get("codec_name"),
        "audio_codec": audio.get("codec_name"),
    }
except Exception as exc:
    checks["probe_success"] = False
    details["error"] = str(exc)

passed = bool(checks) and all(checks.values())
report = {"passed": passed, "checks": checks, "details": details}
pathlib.Path("qc.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
sys.exit(0 if passed else 1)
