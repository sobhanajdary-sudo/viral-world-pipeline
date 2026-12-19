#!/usr/bin/env python3
"""Technical QC gate; emits qc.json."""
import argparse,json,pathlib,subprocess,sys
p=argparse.ArgumentParser(); p.add_argument("--video",required=True); p.add_argument("--story",required=True); a=p.parse_args()
v=pathlib.Path(a.video); story=json.loads(pathlib.Path(a.story).read_text())
checks={}
try:
 d=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(v)],text=True))
 streams=d.get("streams",[]); video=next(x for x in streams if x.get("codec_type")=="video")
 audio=any(x.get("codec_type")=="audio" for x in streams)
 duration=float(d["format"]["duration"]); checks["duration_45_to_60"]=45<=duration<=60
 checks["vertical_1080x1920"]=video.get("width")==1080 and video.get("height")==1920
 checks["audio_present"]=audio
 checks["file_nonempty"]=v.stat().st_size>100000
 checks["metadata_explicit_made_for_kids"]=isinstance(story.get("made_for_kids"),bool)
except Exception as e: checks["probe_success"]=False; print(e)
passed=all(checks.values())
pathlib.Path("qc.json").write_text(json.dumps({"passed":passed,"checks":checks},indent=2))
print(json.dumps({"passed":passed,"checks":checks},indent=2))
sys.exit(0 if passed else 1)
