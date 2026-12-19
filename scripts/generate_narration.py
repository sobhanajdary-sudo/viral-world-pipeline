#!/usr/bin/env python3
"""Generate English narration locally with the free Piper TTS engine."""
import argparse, json, pathlib, shutil, subprocess, sys, urllib.request
p=argparse.ArgumentParser(); p.add_argument("--input",required=True); p.add_argument("--model",default="en_US-lessac-medium.onnx"); a=p.parse_args()
root=pathlib.Path(a.input); story=json.loads((root/"story.json").read_text(encoding="utf-8")); script=str(story.get("script","")).strip()
if not script or "replace with" in script.lower(): sys.exit("Narration blocked: story script is empty or placeholder.")
piper=shutil.which("piper")
if not piper: sys.exit("Piper executable not found. Install requirements.txt.")
model_dir=pathlib.Path("models"); model_dir.mkdir(exist_ok=True); model=model_dir/a.model; config=pathlib.Path(str(model)+".json")
base="https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/"
for path,url in ((model,base+a.model),(config,base+a.model+".json")):
    if not path.exists():
        req=urllib.request.Request(url,headers={"User-Agent":"VIRAL-WORLD/1.0"})
        with urllib.request.urlopen(req,timeout=120) as response, path.open("wb") as out: out.write(response.read())
root.mkdir(parents=True,exist_ok=True); output=root/"narration.wav"
subprocess.run([piper,"--model",str(model),"--config",str(config),"--output_file",str(output)],input=script,text=True,check=True)
print(f"Narration generated: {output}")
