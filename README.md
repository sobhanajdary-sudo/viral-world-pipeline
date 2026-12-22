# VIRAL WORLD — Free-first Shorts pipeline

A quality-gated workflow for 45–60 second English YouTube Shorts (1080×1920).

## Implemented
- GitHub Actions manual workflow; publishing defaults to **off**.
- Editorial validation fails closed on placeholder scripts, missing sources, unknown Made for Kids status, missing media files, unsupported licenses, or unchecked review gates.
- English narration generation using the open-source Piper TTS engine and a downloadable US English voice.
- Wikimedia Commons media retrieval restricted to Public Domain, CC0, CC BY 4.0, and CC BY-SA 4.0. Source, creator, license, and license URL are recorded.
- FFmpeg-based vertical video assembly.
- Technical QC for runtime, dimensions, audio, file integrity, language, and explicit Made for Kids metadata.
- YouTube upload only after manual workflow opt-in, successful QC, complete editorial checks, and OAuth secrets.

## Not yet autonomous
- Episode scripts and factual claims still require research and human verification.
- Editorial review flags must only be set after the corresponding review is actually completed.
- Episode-001 is now a researched Moon laser-ranging draft with NASA sources; it remains blocked until media and rights review are completed.
- OAuth authorization and GitHub Actions secrets are not confirmed.
- Scheduled twice-daily production and publishing are not enabled until research, editorial review, OAuth, and a successful end-to-end test are complete.

## Prepare an episode
Copy config/story.example.json into content/<episode>/story.json, then replace every placeholder:
1. Write an accurate English script (roughly 100–135 words).
2. Add each factual claim with credible source title, publisher, HTTPS URL, and checked date.
3. Add specific media_queries for the visuals required.
4. Decide made_for_kids explicitly based on intended audience and content.
5. Complete editorial review only after checking facts, rights, privacy, misleading claims, and script.
6. Run the workflow with publish=false first. Review the generated artifact and QC report.

## GitHub Actions secrets
For future upload, add:
- YOUTUBE_CLIENT_ID
- YOUTUBE_CLIENT_SECRET
- YOUTUBE_REFRESH_TOKEN

Never commit credentials or send them in chat. YouTube upload requires OAuth 2.0 with youtube.upload scope; an API key alone cannot upload.

## Free-use and licensing
The workflow uses the standard Ubuntu GitHub-hosted runner and open-source tools. External services, bandwidth, and account quotas may still have limits. Wikimedia Commons search results are filtered by declared license metadata, but the editor must verify the original file page and license terms before approving publication. Piper voice-model terms must also be reviewed before commercial use.

## Safety
No scheduled or automatic public upload is enabled. Do not enable public publishing until a full test passes and the channel owner has completed OAuth authorization. Keep tokens out of source control and logs.

## Added on 2026-12-22
- Added three researched English Shorts drafts: `content/episode-001/story.json` (Moon recession measured by laser ranging), `content/episode-002/story.json` (NASA IMAP / heliosphere), and `content/episode-003/story.json` (humpback whale heat exchange).
- Source, script, privacy, and misleading-content checks have been recorded for all three drafts. Rights approval remains false, no media assets are selected, and `made_for_kids` is explicitly false. They are **not cleared for rendering or release**.
- Added `scripts/preflight.py` and `.github/workflows/viral-world-preflight.yml`. This free workflow checks episode metadata and records blocked reasons as an artifact. It does not render video, verify source claims independently, upload, or publish.
- The free preflight workflow completed successfully on its initial run and produced a report artifact. Its latest run after the three story updates is being checked; earlier rapid pushes caused superseded runs to be cancelled by the workflow concurrency rule.
- No OAuth secrets were created, no paid services or credits were used, and no YouTube upload/schedule was attempted.
