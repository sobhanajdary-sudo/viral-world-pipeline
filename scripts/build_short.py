#!/usr/bin/env python3
"""Create an animated 9:16 Short from licensed stills and English narration."""
import argparse,pathlib,subprocess,json,sys,tempfile
p=argparse.ArgumentParser();p.add_argument("--input",required=True);p.add_argument("--output",required=True);a=p.parse_args()
root=pathlib.Path(a.input);out=pathlib.Path(a.output);story=json.loads((root/"story.json").read_text(encoding="utf-8"))
audio=root/"narration.wav";scenes=sorted(x for x in (root/"scenes").glob("*") if x.suffix.lower() in {".jpg",".jpeg",".png",".webp"})
if not audio.is_file() or not scenes:sys.exit("Need narration.wav and at least one approved scene image.")
out.parent.mkdir(parents=True,exist_ok=True)
target=float(story.get("target_duration_seconds",52))
if not 45<=target<=60:sys.exit("Target duration must be 45–60 seconds.")
# Slow narration modestly to a natural documentary pace, then pad only tiny rounding differences.
with tempfile.TemporaryDirectory() as td:
 concat=pathlib.Path(td)/"slides.txt"
 duration=target/len(scenes)
 lines=[]
 for s in scenes:lines += [f"file '{s.resolve().as_posix()}'",f"duration {duration:.3f}"]
 lines.append(f"file '{scenes[-1].resolve().as_posix()}'")
 concat.write_text("\n".join(lines),encoding="utf-8")
 vf="scale=1200:2134:force_original_aspect_ratio=increase,crop=1200:2134,zoompan=z='min(zoom+0.00025,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,format=yuv420p"
 cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i",str(concat),"-i",str(audio),"-vf",vf,"-af","atempo=0.74,apad","-t",f"{target:.2f}","-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","medium","-crf","20","-c:a","aac","-b:a","160k","-movflags","+faststart",str(out)]
 subprocess.run(cmd,check=True)
print("Built",out)
