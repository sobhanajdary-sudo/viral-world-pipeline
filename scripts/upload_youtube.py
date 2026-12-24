#!/usr/bin/env python3
"""Upload only after explicit workflow opt-in and successful QC."""
import os,json,sys,pathlib
if os.getenv("ALLOW_PUBLIC_UPLOAD")!="true": sys.exit("Upload blocked: explicit publish input is required.")
qc=json.loads(pathlib.Path("qc.json").read_text())
if qc.get("passed") is not True: sys.exit("Upload blocked: QC did not pass.")
story=json.loads(pathlib.Path(os.environ["STORY_JSON"]).read_text())
if not isinstance(story.get("made_for_kids"),bool): sys.exit("Upload blocked: Made for Kids status is unknown.")
for k in ("YOUTUBE_CLIENT_ID","YOUTUBE_CLIENT_SECRET","YOUTUBE_REFRESH_TOKEN"):
 if not os.getenv(k): sys.exit(f"Upload blocked: missing secret {k}.")
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
creds=Credentials(token=None,refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],token_uri="https://oauth2.googleapis.com/token",client_id=os.environ["YOUTUBE_CLIENT_ID"],client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],scopes=["https://www.googleapis.com/auth/youtube.upload"])
yt=build("youtube","v3",credentials=creds)
credits=[]
for asset in story.get("media",[]):
 if not all(asset.get(k) for k in ("creator","source_url","license","license_url")):
  sys.exit("Upload blocked: incomplete media attribution.")
 credits.append(" | ".join(asset[k] for k in ("creator","source_url","license","license_url")))
description=story["description"]+"\n\nVisual credits:\n"+"\n".join(credits)
if len(description)>5000: sys.exit("Upload blocked: attribution exceeds description limit.")
body={"snippet":{"title":story["title"][:100],"description":description,"tags":story.get("tags",[])[:500],"categoryId":story.get("category_id","27"),"defaultLanguage":"en"},"status":{"privacyStatus":"public","selfDeclaredMadeForKids":story["made_for_kids"]}}
media=MediaFileUpload(os.environ["VIDEO_FILE"],mimetype="video/mp4",resumable=True)
res=yt.videos().insert(part="snippet,status",body=body,media_body=media).execute()
print("Uploaded video ID:",res.get("id"))
