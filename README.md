# VIRAL WORLD — Shorts Production Pipeline

A free-first, quality-gated workflow for producing 45–60 second English YouTube Shorts in vertical 9:16 format.

## Current status
- Repository scaffold and validation tools.
- FFmpeg-based assembly from licensed scene images and a recorded/TTS narration WAV.
- Automated technical QC (duration, aspect ratio, audio stream, file integrity).
- Optional YouTube upload step, explicitly disabled by default and blocked unless QC and all required metadata/OAuth secrets are present.
- No paid APIs, credit-based generators, or paid runners are used by this workflow.

**Not yet automated:** research, fact verification, script writing, English TTS generation, licensed media acquisition, and the first OAuth authorization. The pipeline does not pretend these steps are complete.

## Input layout
For a video named `episode-001`:
```
content/episode-001/
  story.json
  narration.wav
  scenes/
    01.jpg
    02.jpg
    03.jpg
```
Every scene must be owned by you, public domain, or used under a license that permits this use. Record source and license information in `story.json`.

Copy `config/story.example.json` and replace all example values. Do not use placeholder sources in a real publication.

## Run locally
Requirements: Python 3.11+, FFmpeg, ffprobe.
```bash
python scripts/validate_story.py --story content/episode-001/story.json
python scripts/build_short.py --input content/episode-001 --output dist/episode-001.mp4
python scripts/qc.py --video dist/episode-001.mp4 --story content/episode-001/story.json
```

## GitHub Actions
Open **Actions → VIRAL WORLD pipeline → Run workflow**. Video building and publishing are separate opt-in inputs. Publishing is off by default.

For upload, configure these repository Actions secrets:
- `YOUTUBE_CLIENT_ID`
- `YOUTUBE_CLIENT_SECRET`
- `YOUTUBE_REFRESH_TOKEN`

The OAuth app must be authorized by the channel owner with the `youtube.upload` scope. Never commit credentials or send tokens in chat. YouTube upload requires OAuth 2.0; an API key alone cannot publish videos.

The upload script requires `qc.json` with `passed: true`, a fully validated story, and an explicit `made_for_kids` boolean. It uploads as **public** only when the workflow's publish input is deliberately enabled.

## Quality and safety gates
- Runtime must be 45–60 seconds.
- Output must be 1080×1920 with an audio stream.
- Story must include factual sources and media license/source records.
- Unknown Made for Kids status blocks upload.
- Upload is never triggered by a normal push.
- No credentials, private user data, or copyrighted music should be committed.

## Free-use note
This repository is public. GitHub documents standard GitHub-hosted runner usage in public repositories as free; larger runners and external services may still cost money. This workflow uses only the standard Ubuntu runner and does not call paid generation services.
