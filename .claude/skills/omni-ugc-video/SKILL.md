---
name: omni-ugc-video
description: Generate a fanout.sh vertical UGC talking-head A-roll from one presenter photo and a script with Gemini Omni 1.2 through OpenRouter, clip by clip (max 8 s), with word, gap, mic, hand and caption checks, then stitch. Trigger - a presenter frame + a script + "break into clips / max 8 sec clips / stitch later". Everything needed to reproduce the sets in videos/ from a fresh session.
---

# Omni UGC video

Inputs: one 9:16 photo of the presenter holding a mic, a script, the standing brief (fast and crisp; energetic opening; never pass the mic hand to hand; no finger counting unless a number is spoken; handheld, candid, soft window light).

Keys: `OPENROUTER_API_KEY` (workspace guardrail must allow `google/gemini-omni-1.2-flash`), optional `ELEVENLABS_API_KEY` with the Speech to Speech scope. `ffmpeg` on PATH or `FFMPEG=/path`. Python 3 with `requests`, `Pillow`.

## Procedure

1. **Split the script** into clips of at most 8 s (about 4 words per second plus a half-second of silence each end), one or two sentences each. Numbers and acronyms get pronunciation notes in the line: `"M-C-P"`, `"LoRA" (pronounced LOR-ah, two syllables)`.
2. **Write the spec** (copy the nearest `videos/*/specs/*_spec.json`). Per clip: `name`, `line` (the exact words in quotes, plus parenthetical notes), `dur`, `direction`. The `direction` for every clip is, in this order:
   - `NO CAPTIONS. NO SUBTITLES. NO WORDS ON SCREEN. Plain footage only…` as the FIRST sentence.
   - Delivery: `HOOK` wording for the first two or three clips, `FAST` wording for the rest (see any spec).
   - The gesture cue for that line: hand shapes only, never an object to draw; end numeric cues with `No finger counting.`; closers end with the free hand settling to the lap, never near the mic.
   - The rules block: HAND MAP (which hand holds the mic in the first frame, it never lets go, the other hand never touches it), no-counting rule, no-text rule, THE MIC OBJECT (physical description of the prop), and for a handle mic the HANDLE GEOMETRY plus the pen-thin wording. Copy these verbatim from the matching presenter's spec.
   The `common` prompt holds the presenter description, room, light, camera, lip-sync and audio notes; `{LINE}` and `{DIRECTION}` are substituted.
3. **Submit**: `python3 tools/omni_batch.py spec.json [clip_01,clip_02]`. Jobs go to `POST https://openrouter.ai/api/v1/videos`, 1080p, 9:16, `generate_audio` true, the photo as `first_frame` (base64 data URL). Job ids land in `<outdir>/jobs.json`; the exact prompt in `<outdir>/<clip>_prompt.txt`.
4. **Poll**: `python3 tools/omni_poll.py <outdir> [jobs_subset.json]`. "Video generation failed" is an OpenRouter-side failure; resubmit, it is not charged.
5. **Check every clip**: `python3 tools/check.py clip_01 …` prints the Gemini 2.5 Flash transcript and head/tail gaps and writes `contact_<clip>.jpg`. Then build frame strips (2 fps, full frame and a mic crop) and read them for: mic in one hand throughout, mic shape unchanged, no second hand on it, no finger counting, no burned-in text or drawn graphics. For a doubtful single word, send the first two seconds to Gemini 2.5 Pro.
6. **Retake** failures with the failing thing pinned (see LESSONS.md), two takes when it is a coin flip. Keep rejected takes in `rejected takes/` named by reason.
7. **Stitch**: `python3 tools/stitch.py <folder> clip_01,…,clip_NN out.mp4` (0.12 s pad in, 0.22 s out, uniform re-encode, concat). `START_OVERRIDE="clip_01=0"` when a clip speaks from frame zero. Transcribe the stitched file once more and scan it at 3 fps for mic and text. Write `script_map.txt` with lines, lengths, take history and cut points.
8. **Voice swap** (optional): `python3 tools/el_swap.py in.mp4 <voice_id> out.mp4`; output length must match within 50 ms. Sarah is `EXAVITQu4vr4xnSDxMaL`.

## What to expect

About one take in six fails a check on first pass. Omni's pace tops out at medium; whispering becomes a hushed manner. Cost about $0.10 per second of 1080p video; a 50 s set runs $5-10 with retakes. Read LESSONS.md before writing a new spec.

## Added after sets 14-29

- Check the accent on the first batch (`python3 tools/tailcheck.py clip.mp3 "Name the accent."`). Omni can ignore an American-accent instruction for some faces.
- When the free hand starts near the lens or the mic, or the line contains "one" or a list, use the "drops out of the bottom of the frame" wording from `videos/25*/specs/cm_spec.json`.
- For a photo with hard sun, run `tools/relight_frame.py` and then `tools/detail_transplant.py` before generating.
- `END_OVERRIDE="clip_06=2.9"` sets a clip's end by hand when background sound fools the trimmer.
