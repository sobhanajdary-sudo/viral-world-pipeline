#!/usr/bin/env python3
"""Create a 9:16 narrated Short from still images and a narration WAV."""
import argparse, pathlib, subprocess, json, sys, tempfile
p=argparse.ArgumentParser(); p.add_argument("--input",required=True); p.add_argument("--output",required=True); a=p.parse_args()
root=pathlib.Path(a.input); out=pathlib.Path(a.output); story=json.loads((root/"story.json").read_text())
audio=root/"narration.wav"; scenes=sorted((root/"scenes").glob("*"))
scenes=[x for x in scenes if x.suffix.lower() in {".jpg",".jpeg",".png",".webp"}]
if not audio.is_file() or not scenes: sys.exit("Need narration.wav and at least one scene image.")
out.parent.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as td:
    concat=pathlib.Path(td)/"slides.txt"
    # Equal scene timing; final video is trimmed to narration duration.
    duration=max(1.0, float(story.get("target_duration_seconds",52))/len(scenes))
    lines=[]
    for s in scenes: lines += [f"file '{s.resolve().as_posix()}'",f"duration {duration:.3f}"]
    lines.append(f"file '{scenes[-1].resolve().as_posix()}'")
    concat.write_text("\n".join(lines),encoding="utf-8")
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i",str(concat),"-i",str(audio),"-vf","scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=yuv420p,fps=30","-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","medium","-crf","21","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",str(out)]
    subprocess.run(cmd,check=True)
print(f"Built {out}")
