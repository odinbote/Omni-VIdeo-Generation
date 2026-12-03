# Omni UGC video generation

Script-to-talking-head pipeline for fanout.sh vertical reels, built in Claude Code between 12 November and 3 December 2026. One still photo of a presenter plus a script goes in; a stitched 9:16 A-roll comes out, generated clip by clip on Google's **Gemini Omni 1.2 Flash** through OpenRouter's video endpoint, with every clip checked for words, silence gaps, mic handling and on-screen text before it is accepted.

29 sets, every take kept (including the rejected ones) so the failure modes are visible. Set 28 is unfinished: most of its lines have the wrong accent.

## What is in here

```
tools/            the scripts that do the work
videos/<set>/     one folder per finished video
  first_frame.*   the single photo every clip of that set starts from
  specs/          the exact JSON specs that were submitted (lines, durations, gesture cues, rules)
  prompts/        the exact prompt text sent per clip, plus OpenRouter job ids
  clip_NN.mp4     the accepted take for each clip
  takes/          every other take that was generated
  rejected takes/ takes that failed a check, named by the reason
  *_stitched.mp4  the final A-roll
  script_map.txt  clip list, cut points, take history, lessons for that set
singles/          hook tests on four presenters, two b-roll clips, ElevenLabs voice-swap variants
reference frames/ every source photo used in the session, plus b-roll references
SCRIPTS.md        every script verbatim and the standing brief
LESSONS.md        what Omni gets wrong and the prompt wording that fixes it
```

## The pipeline

1. **Split** the script into clips of at most 8 s, one or two sentences each, and write a spec (`specs/*_spec.json`): per clip a `line`, a `dur`, and a `direction` paragraph (delivery + hand cues) that is appended to a shared `common` prompt holding the presenter description and the rules.
2. **Submit** every clip as its own image-to-video job with the same first frame: `python3 tools/omni_batch.py spec.json [clip_a,clip_b]`. Model `google/gemini-omni-1.2-flash`, 1080p, 9:16, audio on.
3. **Poll and download**: `python3 tools/omni_poll.py <outdir> [jobs.json]`.
4. **Check** each clip: `python3 tools/check.py clip_01 clip_02 …` transcribes the audio with Gemini 2.5 Flash, measures the silent head/tail gap, and writes a frame strip. Frame strips are read by eye for: mic in one hand only, mic shape unchanged, no finger counting, no burned-in captions.
5. **Retake** anything that fails, with the failing thing pinned in the prompt (see LESSONS.md), until every clip passes.
6. **Stitch**: `python3 tools/stitch.py <folder> clip_01,…,clip_NN out.mp4` trims each clip to speech (0.12 s pad in, 0.22 s out), re-encodes uniformly and concatenates. The stitched file is transcribed once more and scanned at 3 fps.
7. **Optional first-frame fix**, before step 2: `tools/relight_frame.py` softens hard sunlight and `tools/detail_transplant.py` restores the photo's fine texture. `tools/tailcheck.py` asks Gemini 2.5 Pro about a doubtful word or accent.
8. **Optional voice swap**: `python3 tools/el_swap.py in.mp4 <voice_id> out.mp4` runs ElevenLabs speech-to-speech on the stitched audio and muxes it back; the output length is checked against the input.

Requirements: Python 3 with `requests` and `Pillow`, `ffmpeg` on PATH (or `FFMPEG=/path`), `curl`, and the keys in `.env.example`. The OpenRouter workspace must allow Gemini Omni in its guardrails; it was switched off twice during this work.

## Costs seen

Omni 1.2 at 1080p with audio billed about $0.10 per second of video. A finished 50 s set cost $5-10 including retakes; the worst set (Design Instagram, three rebuilds over mic consistency) cost about $25 in total. Failed jobs are not charged. Transcription checks were a few cents per set.

## Presenters

The four presenters in sets 01-13 are AI-generated from one still each (see `reference frames/`); no real person is depicted in those sets. Sets 14-29 start from stills supplied by the editor, kept in each set's folder.
